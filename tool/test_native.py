#!/usr/bin/env python3
"""Compile/run native tests. Real-engine tests require explicit local assets."""
import argparse
import hashlib
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile


# SHA-256 of c-api.h from https://github.com/k2-fsa/sherpa-onnx/tree/v2.0.4/sherpa-onnx/c-api
CANDIDATE_HEADER_DIGESTS = {
    '2.0.4': '584fab7e0a2e5efc2655fcf181f5949bf2fb506fbec0994c042cdf57b3ed277b',
}


def run(command, timeout=120):
    print('$ ' + shlex.join(command), flush=True)
    result = subprocess.run(command, timeout=timeout)
    print('exit=' + str(result.returncode), flush=True)
    if result.returncode:
        raise SystemExit(result.returncode)


def run_tests(root, build, args, candidate_library=None):
    build.mkdir(parents=True, exist_ok=True)
    flags = ['-std=c++17', '-g', '-pthread', '-I'+str(root/'native/include'), '-I'+str(root/'native/src')]
    if args.sanitize: flags += ['-fsanitize=address,undefined']
    elif args.ubsan: flags += ['-fsanitize=undefined']
    ring = build / 'ring'
    run(['clang++', *flags, str(root/'native/tests/spsc_ring_test.cpp'), '-o', str(ring)])
    run([str(ring)], 20)
    print('PASS ring wrap/overflow/underflow/concurrency', flush=True)
    resampler = build / 'resampler'
    run(['clang++', *flags, str(root/'native/tests/resampler_test.cpp'), '-o',str(resampler)])
    run([str(resampler)],20)
    utf8 = build / 'utf8'
    run(['clang++', *flags, str(root/'native/tests/utf8_test.cpp'), '-o', str(utf8)])
    run([str(utf8)], 20)
    if args.runtime:
        runtime = str(Path(args.runtime).resolve())
        libraries = ['-L' + runtime, '-lsherpa-onnx-c-api']
        if candidate_library is not None:
            flags = [
                '-I' + str(build),
                f'-DFLVA_QUALIFICATION_SHERPA_VERSION="{args.candidate_version}"',
                *flags,
            ]
            libraries = [str(candidate_library)]
        for name in ['real_engine_smoke', 'real_engine_failures']:
            exe = build / name
            run(['clang++', *flags, str(root/'native/src/flva.cpp'), str(root/f'native/tests/{name}.cpp'),
                 *libraries, '-Wl,-rpath,' + runtime, '-o', str(exe)])
            run([str(exe), *args.assets], 180)
            print('PASS ' + name, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runtime', help='Local sherpa runtime lib directory')
    parser.add_argument('--assets', nargs=9, metavar='PATH', help='vad encoder decoder joiner asrTokens ttsModel ttsTokens ttsLexicon WAV')
    parser.add_argument('--candidate-version', choices=CANDIDATE_HEADER_DIGESTS,
                        help='Sherpa release to qualify with an explicit header, runtime and assets')
    parser.add_argument('--candidate-header', type=Path, help='Exact tagged c-api.h for the candidate release')
    parser.add_argument('--sanitize', action='store_true')
    parser.add_argument('--ubsan', action='store_true')
    args = parser.parse_args()

    if (args.candidate_version is None) != (args.candidate_header is None):
        parser.error('--candidate-version and --candidate-header must be supplied together')
    if args.candidate_version and not (args.runtime and args.assets):
        parser.error('candidate qualification requires --runtime and --assets')
    if (args.runtime is not None or args.assets is not None) and not (args.runtime and args.assets):
        parser.error('--runtime and --assets must be supplied together')

    root = Path(__file__).resolve().parent.parent
    if args.candidate_version is None:
        run_tests(root, root / 'build/native', args)
        return

    try:
        header_bytes = args.candidate_header.read_bytes()
    except OSError as error:
        parser.error(f'cannot read candidate header: {error}')
    actual_digest = hashlib.sha256(header_bytes).hexdigest()
    expected_digest = CANDIDATE_HEADER_DIGESTS[args.candidate_version]
    if actual_digest != expected_digest:
        parser.error(f'candidate header SHA-256 mismatch for Sherpa {args.candidate_version}: '
                     f'expected {expected_digest}, got {actual_digest}')

    extension = '.dylib' if sys.platform == 'darwin' else '.so'
    candidate_library = Path(args.runtime).resolve() / ('libsherpa-onnx-c-api' + extension)
    if not candidate_library.is_file():
        parser.error(f'candidate runtime library is missing: {candidate_library}')

    with tempfile.TemporaryDirectory(prefix='flva-native-candidate-') as directory:
        build = Path(directory)
        staged_header = build / 'c-api.h'
        staged_header.write_bytes(header_bytes)
        print(f'Verified candidate header SHA-256 {actual_digest} for Sherpa {args.candidate_version}', flush=True)
        run_tests(root, build, args, candidate_library=candidate_library)


if __name__ == '__main__':
    main()
