import subprocess
import sys
import os


def test_cli_help_runs():
    env = os.environ.copy()
    env["PYTHONPATH"] = "src"
    result = subprocess.run(
        [sys.executable, "-m", "us_match_leimu.cli", "--help"],
        check=False,
        capture_output=True,
        text=True,
        env=env,
    )

    assert result.returncode == 0
    assert "run" in result.stdout
    assert result.stderr == ""
