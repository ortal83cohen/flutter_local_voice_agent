"""Check that unsafe candidate selections fail before compilation."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


NATIVE_RUNNER = Path(__file__).with_name('test_native.py').resolve()
ENGINE_INPUTS = ['--runtime', 'runtime', '--assets', *(['asset'] * 9)]


class CandidateArgumentsTest(unittest.TestCase):
    def assert_rejected(self, arguments, diagnostic):
        result = subprocess.run(
            [sys.executable, str(NATIVE_RUNNER), *arguments],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual(result.stdout, '')  # The runner prints every compiler command.
        self.assertIn(diagnostic, result.stderr)

    def test_candidate_flags_must_be_paired(self):
        for arguments in (['--candidate-version', '2.0.4'], ['--candidate-header', 'c-api.h']):
            with self.subTest(arguments=arguments):
                self.assert_rejected(
                    arguments, '--candidate-version and --candidate-header must be supplied together',
                )

    def test_candidate_requires_runtime_and_nine_assets(self):
        selection = ['--candidate-version', '2.0.4', '--candidate-header', 'c-api.h']
        self.assert_rejected(selection, 'candidate qualification requires --runtime and --assets')
        self.assert_rejected([*selection, *ENGINE_INPUTS[:-1]], '--assets: expected 9 arguments')

    def test_unknown_release_rejected(self):
        self.assert_rejected(
            [*ENGINE_INPUTS, '--candidate-version', '2.0.5', '--candidate-header', 'c-api.h'],
            'invalid choice',
        )

    def test_missing_header_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            missing_header = Path(directory) / 'c-api.h'
            self.assert_rejected(
                [*ENGINE_INPUTS, '--candidate-version', '2.0.4', '--candidate-header', str(missing_header)],
                'cannot read candidate header',
            )

    def test_baseline_header_rejected_for_candidate(self):
        baseline_header = NATIVE_RUNNER.parent.parent / 'native/include/c-api.h'
        self.assert_rejected(
            [*ENGINE_INPUTS, '--candidate-version', '2.0.4', '--candidate-header', str(baseline_header)],
            'candidate header SHA-256 mismatch for Sherpa 2.0.4',
        )


if __name__ == '__main__':
    unittest.main()
