"""Run the actual Windows entry point with a project-local interpreter only."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


@pytest.mark.skipif(os.name != "nt", reason="Windows batch entry point")
def test_launcher_uses_local_python_and_preserves_status(tmp_path):
    repo = Path(__file__).resolve().parents[1]
    launcher = tmp_path / "Start TRACE-Mem.cmd"
    shutil.copyfile(repo / launcher.name, launcher)
    subprocess.run([sys.executable, "-m", "venv", "--without-pip",
                    str(tmp_path / ".rc-env")], check=True)
    env = dict(os.environ, PATH=str(Path(os.environ["SystemRoot"]) / "System32"),
               PYTHONPATH=str(repo), PYTHONIOENCODING="utf-8")
    for argument, status, expected in [
        ("--help", 0, "--profile"),
        ("--invalid-launcher-option", 2, "unrecognized arguments"),
    ]:
        result = subprocess.run(
            f'cmd.exe /d /c call "Start TRACE-Mem.cmd" {argument}', executable=os.environ["ComSpec"],
            env=env, cwd=tmp_path, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30,
        )
        assert result.returncode == status, result.stdout
        assert expected.encode() in result.stdout
