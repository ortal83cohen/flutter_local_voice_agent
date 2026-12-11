#!/usr/bin/env python3
"""Prepare a private Apple plugin dependency from explicit, local archives."""

import argparse
import ctypes
import errno
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tarfile
import tempfile
import textwrap

import provision_runtime as runtime

PACKAGE_NAME = 'flutter_local_voice_agent'
RECEIPT = '.flva-apple-preparation.json'
COMMON_FILES = (
    'LICENSE',
    'lib/flutter_local_voice_agent.dart',
    'native/include/c-api.h',
    'native/include/flva.h',
    'native/src/flva.cpp',
    'native/src/resampler.h',
    'native/src/spsc_ring.h',
    'native/src/utf8.h',
)


def _require_file(root, relative):
    file = root / relative
    parents = Path(relative).parents
    if (file.is_symlink() or not file.is_file() or file.stat().st_size == 0
            or any((root / parent).is_symlink() for parent in parents)):
        raise ValueError(f'Expected a nonempty file: {relative}')
    return file


def _pubspec_scalar(text, key):
    values = re.findall(rf"""^(?:{key}|'{key}'|"{key}"):[ \t]*([^\n#]*)""", text, re.MULTILINE)
    if len(values) != 1:
        raise ValueError(f'Invalid package pubspec: expected one {key} field')
    value = values[0].strip()
    if len(value) >= 2 and value[0] in ('"', "'") and value[0] == value[-1]:
        return value[1:-1]
    return value


def _pubspec_block(text, *keys):
    # Published plugin manifests use indentation-based mappings for registration.
    for key in keys:
        headings = list(re.finditer(
            rf"""^(?:{key}|'{key}'|"{key}"):[ \t]*(?:#[^\n]*)?\n""",
            text,
            re.MULTILINE,
        ))
        if len(headings) != 1:
            raise ValueError(f'Invalid package pubspec: expected {".".join(keys)} mapping')
        tail = text[headings[0].end():]
        sibling = re.search(r'^\S', tail, re.MULTILINE)
        text = textwrap.dedent(tail[:sibling.start()] if sibling else tail)
    return text


def _package_version(root, platforms):
    raw_pubspec = _require_file(root, 'pubspec.yaml').read_text(encoding='utf-8')
    pubspec = '\n'.join(
        line for line in raw_pubspec.splitlines() if not line.lstrip().startswith('#')
    ) + '\n'
    name = _pubspec_scalar(pubspec, 'name')
    version = _pubspec_scalar(pubspec, 'version')
    if name != PACKAGE_NAME or not re.fullmatch(
        r'[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?',
        version,
    ):
        raise ValueError(f'Invalid package identity: expected {PACKAGE_NAME} with a version')
    registrations = _pubspec_block(pubspec, 'flutter', 'plugin', 'platforms')
    for path in COMMON_FILES:
        _require_file(root, path)
    for platform in platforms:
        registration = _pubspec_block(registrations, platform)
        if _pubspec_scalar(registration, 'pluginClass') != 'FlutterLocalVoiceAgentPlugin':
            raise ValueError(f'Invalid package pubspec: unexpected {platform} pluginClass')
        for path in (
            f'{PACKAGE_NAME}.podspec',
            f'{PACKAGE_NAME}/Package.swift',
            'Classes/FlutterLocalVoiceAgentPlugin.h',
            'Classes/FlutterLocalVoiceAgentPlugin.mm',
            'Classes/NativeCore.mm',
        ):
            _require_file(root, f'{platform}/{path}')
    if 'macos' in platforms:
        _require_file(root, 'native/src/mic_permission.h')
    return version


def _require_link(root, relative, target):
    link = root / relative
    if not link.is_symlink() or link.readlink() != Path(target) or not link.is_file():
        raise ValueError(f'Expected library symlink: {relative} -> {target}')


def _check_runtime_files(root, platforms):
    if 'ios' in platforms:
        for name, slices, header in (
            ('sherpa-onnx', ('ios-arm64', 'ios-arm64_x86_64-simulator'),
             'sherpa-onnx/c-api/c-api.h'),
            ('onnxruntime', ('ios-arm64', 'ios-arm64_x86_64-simulator', 'macos-arm64_x86_64'),
             'onnxruntime_c_api.h'),
        ):
            framework = f'ios/Frameworks/{name}.xcframework'
            _require_file(root, f'{framework}/Info.plist')
            _require_file(root, f'{framework}/Headers/{header}')
            for architecture in slices:
                binary = f'{framework}/{architecture}/{name}.a'
                _require_file(root, binary)
                _require_link(root, f'{framework}/{architecture}/lib{name}.a', f'{name}.a')
    if 'macos' in platforms:
        for name in ('libsherpa-onnx-c-api.dylib', 'libonnxruntime.1.17.1.dylib'):
            _require_file(root, f'macos/libs/{name}')
        _require_link(root, 'macos/libs/libonnxruntime.dylib', 'libonnxruntime.1.17.1.dylib')


def _tree_digest(root):
    digest = hashlib.sha256()
    for path in sorted(root.rglob('*')):
        relative = path.relative_to(root).as_posix()
        if relative == RECEIPT:
            continue
        if path.is_symlink():
            entry = (relative, 'link', path.readlink().as_posix())
        elif path.is_file():
            entry = (relative, 'file', runtime.sha256_file(path))
        elif path.is_dir():
            entry = (relative, 'directory')
        else:
            raise ValueError(f'Unsupported entry in prepared package: {relative}')
        digest.update((json.dumps(entry, ensure_ascii=True) + '\n').encode('ascii'))
    return digest.hexdigest()


def _verify_source(archive, expected_digest):
    if not re.fullmatch('[a-fA-F0-9]{64}', expected_digest):
        raise ValueError('Package SHA-256 must contain exactly 64 hexadecimal digits')
    if runtime.sha256_file(archive) != expected_digest.lower():
        raise ValueError('Package archive SHA-256 mismatch')


def _reuse(destination, inputs, runtime_archives):
    invalid = f'Conflicting or incomplete destination: {destination}. Choose a new destination.'
    if destination.is_symlink() or not destination.is_dir():
        raise ValueError(invalid)
    try:
        receipt = json.loads(_require_file(destination, RECEIPT).read_text(encoding='utf-8'))
        version = _package_version(destination, runtime_archives)
        _check_runtime_files(destination, runtime_archives)
        if receipt != {**inputs, 'package_version': version,
                       'prepared_tree_sha256': _tree_digest(destination)}:
            raise ValueError('Preparation receipt or tree differs')
    except (OSError, ValueError) as error:
        raise ValueError(invalid) from error
    print(f'Reused Apple dependency at {destination}')


def _publish(source, destination):
    """Move a complete directory into place without replacing another entry."""
    if os.name == 'nt':
        os.rename(source, destination)
        return
    libc = ctypes.CDLL(None, use_errno=True)
    source_bytes, destination_bytes = map(os.fsencode, (source, destination))
    if sys.platform == 'darwin':
        rename = libc.renamex_np
        rename.argtypes = (ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint)
        result = rename(source_bytes, destination_bytes, 0x00000004)  # RENAME_EXCL
    elif sys.platform == 'linux' and hasattr(libc, 'renameat2'):
        rename = libc.renameat2
        rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int,
                           ctypes.c_char_p, ctypes.c_uint)
        at_fdcwd = -100
        result = rename(at_fdcwd, source_bytes, at_fdcwd, destination_bytes, 1)  # RENAME_NOREPLACE
    else:
        raise ValueError('This host does not support atomic no-replace directory publication')
    if result != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), destination)


def prepare(package_archive, package_sha256, destination, runtime_archives):
    if not runtime_archives or not runtime_archives.keys() <= {'ios', 'macos'}:
        raise ValueError('Supply at least one of --ios-archive or --macos-archive')
    _verify_source(package_archive, package_sha256)
    inputs = {
        'schema_version': 1,
        'package': PACKAGE_NAME,
        'package_sha256': package_sha256.lower(),
        'runtime_sha256': {platform: runtime.ASSETS[platform][1] for platform in runtime_archives},
    }
    # Keep the leaf unresolved so a dangling or existing symlink is a conflict.
    destination = destination.parent.resolve() / destination.name
    pub_caches = [Path.home() / '.pub-cache']
    if os.environ.get('PUB_CACHE'):
        pub_caches.append(Path(os.environ['PUB_CACHE']))
    if os.name == 'nt' and os.environ.get('LOCALAPPDATA'):
        pub_caches.append(Path(os.environ['LOCALAPPDATA']) / 'Pub' / 'Cache')
    if any(destination.is_relative_to(cache.resolve()) for cache in pub_caches):
        raise ValueError('Choose an app-owned destination outside the pub cache')
    if destination.exists() or destination.is_symlink():
        for platform, path in runtime_archives.items():
            if runtime.sha256_file(path) != inputs['runtime_sha256'][platform]:
                raise ValueError(f'{platform} runtime archive SHA-256 mismatch')
        _reuse(destination, inputs, runtime_archives)
        return

    with tempfile.TemporaryDirectory(prefix='.flva-apple-', dir=destination.parent) as temp:
        staging = Path(temp) / 'package'
        staging.mkdir()
        with tarfile.open(package_archive) as tar:
            tar.extractall(staging, filter='data')
        receipt_path = staging / RECEIPT
        if receipt_path.exists() or receipt_path.is_symlink():
            raise ValueError(f'Package archive contains a reserved path: {RECEIPT}')
        version = _package_version(staging, runtime_archives)
        for platform, path in runtime_archives.items():
            runtime.provision(platform, path, staging)
        _check_runtime_files(staging, runtime_archives)
        receipt = {**inputs, 'package_version': version, 'prepared_tree_sha256': _tree_digest(staging)}
        receipt_path.write_text(json.dumps(receipt, indent=2, sort_keys=True) + '\n', encoding='utf-8')
        try:
            _publish(staging, destination)
        except OSError as error:
            if error.errno not in (errno.EEXIST, errno.ENOTEMPTY):
                raise
            _reuse(destination, inputs, runtime_archives)
        else:
            print(f'Prepared Apple dependency at {destination}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package-archive', type=Path, required=True)
    parser.add_argument('--package-sha256', required=True)
    parser.add_argument('--destination', type=Path, required=True,
                        help='App-owned output directory with an existing parent')
    parser.add_argument('--ios-archive', type=Path)
    parser.add_argument('--macos-archive', type=Path)
    args = parser.parse_args()
    archives = {platform: path for platform, path in (
        ('ios', args.ios_archive), ('macos', args.macos_archive),
    ) if path is not None}
    try:
        prepare(args.package_archive, args.package_sha256, args.destination, archives)
    except (OSError, EOFError, tarfile.TarError, ValueError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
