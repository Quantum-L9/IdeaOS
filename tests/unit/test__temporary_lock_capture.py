from __future__ import annotations

import base64
import gzip
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


def test_emit_regenerated_uv_lock_for_pr_bootstrap() -> None:
    """Temporary CI-only lock generator; removed immediately after capture."""

    root = Path(__file__).resolve().parents[2]
    uv = shutil.which("uv")
    if uv is None:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "uv==0.8.4"],
            check=True,
        )
        uv = shutil.which("uv") or str(Path.home() / ".local" / "bin" / "uv")

    subprocess.run([uv, "lock"], cwd=root, check=True)
    payload = base64.b64encode(gzip.compress((root / "uv.lock").read_bytes(), mtime=0)).decode()

    print("L9_LOCK_GZIP_BASE64_BEGIN")
    for offset in range(0, len(payload), 120):
        print(payload[offset : offset + 120])
    print("L9_LOCK_GZIP_BASE64_END")
    pytest.fail("temporary CI lock capture complete")
