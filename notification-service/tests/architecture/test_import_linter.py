from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

SERVICE_ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.skipif(shutil.which("lint-imports") is None, reason="import-linter no instalado")
def test_ddd_layers_are_respected() -> None:
    """Ejecuta los contratos de .importlinter: capas hacia adentro y dominio puro."""
    result = subprocess.run(
        ["lint-imports", str(SERVICE_ROOT / ".importlinter")],
        cwd=SERVICE_ROOT,
        env={**os.environ, "PYTHONPATH": str(SERVICE_ROOT / "src")},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
