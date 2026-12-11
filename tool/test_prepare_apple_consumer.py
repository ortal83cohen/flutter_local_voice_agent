#!/usr/bin/env python3
"""Exercise offline Apple staging with tiny local source and runtime archives."""

import concurrent.futures
import errno
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import threading
import unittest
from unittest import mock

import prepare_apple_consumer as apple
import provision_runtime as runtime
from test_provision_runtime import _write_fixture, _write_ios_fixture

COMMON_FILES = (
    'LICENSE',
    'lib/flutter_local_voice_agent.dart',
    'lib/src/additional_source.dart',
    'native/include/c-api.h',
    'native/include/flva.h',
    'native/src/flva.cpp',
    'native/src/mic_permission.h',
    'native/src/resampler.h',
    'native/src/spsc_ring.h',
    'native/src/utf8.h',
)
SOURCE_FILES = (
    'flutter_local_voice_agent.podspec',
    'flutter_local_voice_agent/Package.swift',
    'Classes/FlutterLocalVoiceAgentPlugin.h',
    'Classes/FlutterLocalVoiceAgentPlugin.mm',
    'Classes/NativeCore.mm',
)


def _write_package(path, *, name='flutter_local_voice_agent', version='0.1.7', omit=None,
                   plugin_platforms=('ios', 'macos')):
    files = {file: b'fixture\n' for file in COMMON_FILES}
    pubspec = f'name: {name}\nversion: {version}\n'
    if plugin_platforms:
        pubspec += 'flutter:\n  plugin:\n    platforms:\n'
        for platform in plugin_platforms:
            pubspec += f'      {platform}:\n        pluginClass: FlutterLocalVoiceAgentPlugin\n'
    files['pubspec.yaml'] = pubspec.encode('ascii')
    for platform in ('ios', 'macos'):
        files.update({f'{platform}/{file}': b'fixture\n' for file in SOURCE_FILES})
    if omit:
        del files[omit]
    with tarfile.open(path, 'w:gz') as archive:
        for file, payload in files.items():
            member = tarfile.TarInfo(file)
            member.size = len(payload)
            archive.addfile(member, io.BytesIO(payload))


class PrepareAppleConsumerTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory(prefix='flva-apple-test-')
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.package = self.root / 'package.tar.gz'
        self.ios = self.root / 'ios.tar.bz2'
        self.macos = self.root / 'macos.tar.bz2'
        self.destination = self.root / 'dependency'
        _write_package(self.package)
        _write_ios_fixture(self.ios)
        _write_fixture(self.macos, 'macos')
        patches = {
            platform: (runtime.ASSETS[platform][0], runtime.sha256_file(archive))
            for platform, archive in (('ios', self.ios), ('macos', self.macos))
        }
        assets = mock.patch.dict(runtime.ASSETS, patches)
        assets.start()
        self.addCleanup(assets.stop)

    def prepare(self, *, package=None, digest=None, archives=None):
        package = package or self.package
        digest = digest or runtime.sha256_file(package)
        archives = archives if archives is not None else {'ios': self.ios, 'macos': self.macos}
        apple.prepare(package, digest, self.destination, archives)

    def test_prepare_and_reuse_both_platforms(self):
        self.prepare()
        receipt = self.destination / apple.RECEIPT
        before = receipt.read_bytes()
        self.assertEqual(json.loads(before)['runtime_sha256'], {
            'ios': runtime.sha256_file(self.ios), 'macos': runtime.sha256_file(self.macos),
        })
        self.assertEqual(json.loads(before)['package_sha256'], runtime.sha256_file(self.package))
        self.assertEqual(json.loads(before)['package_version'], '0.1.7')
        inode = receipt.stat().st_ino
        self.prepare()
        self.assertEqual(receipt.read_bytes(), before)
        self.assertEqual(receipt.stat().st_ino, inode)
        self.assertFalse(list(self.root.glob('.flva-apple-*')))

    def test_platform_selection_and_conflicting_destination(self):
        self.prepare(archives={'macos': self.macos})
        receipt = self.destination / apple.RECEIPT
        before = receipt.read_bytes()
        self.assertEqual(set(json.loads(before)['runtime_sha256']), {'macos'})
        self.assertFalse((self.destination / 'ios/Frameworks').exists())
        with self.assertRaisesRegex(ValueError, 'Conflicting or incomplete destination'):
            self.prepare()
        self.assertEqual(receipt.read_bytes(), before)
        self.prepare(archives={'macos': self.macos})

    def test_digest_mismatches_preserve_existing_preparation(self):
        self.prepare()
        receipt = self.destination / apple.RECEIPT
        before = receipt.read_bytes()
        with self.assertRaisesRegex(ValueError, 'Package archive SHA-256 mismatch'):
            self.prepare(digest='0' * 64)
        truncated = self.root / 'truncated.tar.bz2'
        truncated.write_bytes(self.ios.read_bytes()[:20])
        with self.assertRaisesRegex(ValueError, 'ios runtime archive SHA-256 mismatch'):
            self.prepare(archives={'ios': truncated, 'macos': self.macos})
        self.assertEqual(receipt.read_bytes(), before)
        self.prepare()

    def test_malformed_and_wrong_identity_leave_no_destination(self):
        bad = self.root / 'bad.tar.gz'
        bad.write_bytes(self.package.read_bytes()[:20])
        with self.assertRaises((EOFError, tarfile.TarError)):
            self.prepare(package=bad)
        _write_package(bad, name='wrong_plugin')
        with self.assertRaisesRegex(ValueError, 'Invalid package identity'):
            self.prepare(package=bad)
        _write_package(bad, omit='macos/Classes/NativeCore.mm')
        with self.assertRaisesRegex(ValueError, 'macos/Classes/NativeCore.mm'):
            self.prepare(package=bad)
        self.assertFalse(self.destination.exists())
        self.assertFalse(list(self.root.glob('.flva-apple-*')))

    def test_incomplete_preparation_is_rejected_without_repair(self):
        self.prepare(archives={'ios': self.ios})
        removed = self.destination / 'lib/src/additional_source.dart'
        removed.unlink()
        with self.assertRaisesRegex(ValueError, 'Conflicting or incomplete destination'):
            self.prepare(archives={'ios': self.ios})
        self.assertFalse(removed.exists())

    def test_missing_native_headers_and_registration_leave_no_destination(self):
        incomplete = self.root / 'incomplete.tar.gz'
        for platform, path in (
            ('ios', 'native/src/spsc_ring.h'),
            ('ios', 'native/src/utf8.h'),
            ('macos', 'native/src/resampler.h'),
            ('macos', 'native/src/mic_permission.h'),
        ):
            with self.subTest(path=path):
                _write_package(incomplete, omit=path)
                archive = self.ios if platform == 'ios' else self.macos
                with self.assertRaisesRegex(ValueError, path):
                    self.prepare(package=incomplete, archives={platform: archive})
                self.assertFalse(self.destination.exists())

        for registrations, missing in (((), 'flutter.plugin.platforms'), (('ios',), 'macos')):
            with self.subTest(registrations=registrations):
                _write_package(incomplete, plugin_platforms=registrations)
                with self.assertRaisesRegex(ValueError, missing):
                    self.prepare(package=incomplete, archives={'macos': self.macos})
                self.assertFalse(self.destination.exists())

    def test_publication_does_not_replace_empty_directory(self):
        self.destination.mkdir()
        staging = self.root / 'staging'
        staging.mkdir()
        old_inode = self.destination.stat().st_ino
        with self.assertRaises(OSError) as raised:
            apple._publish(staging, self.destination)
        self.assertIn(raised.exception.errno, (errno.EEXIST, errno.ENOTEMPTY))
        self.assertEqual(self.destination.stat().st_ino, old_inode)
        self.assertTrue(staging.is_dir())

    def test_concurrent_matching_calls_share_one_preparation(self):
        ready = threading.Barrier(2)
        publish = apple._publish

        def start_together(source, destination):
            ready.wait(timeout=10)
            publish(source, destination)

        with mock.patch.object(apple, '_publish', side_effect=start_together):
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                results = [pool.submit(self.prepare, archives={'ios': self.ios}) for _ in range(2)]
                for result in results:
                    result.result(timeout=15)
        self.prepare(archives={'ios': self.ios})
        self.assertFalse(list(self.root.glob('.flva-apple-*')))

    def test_pub_cache_destination_is_refused(self):
        with mock.patch.dict(os.environ, {'PUB_CACHE': str(self.root)}):
            with self.assertRaisesRegex(ValueError, 'outside the pub cache'):
                self.prepare()
        self.assertFalse(self.destination.exists())

    def test_cli_rejects_missing_platform_archive(self):
        result = subprocess.run(
            [sys.executable, apple.__file__, '--package-archive', str(self.package),
             '--package-sha256', runtime.sha256_file(self.package), '--destination',
             str(self.destination)],
            text=True, capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn('Supply at least one', result.stderr)
        self.assertFalse(self.destination.exists())


if __name__ == '__main__':
    unittest.main(verbosity=2)
