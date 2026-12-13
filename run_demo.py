"""Peluncur cepat Web UI demo Mini Search Engine IHSG."""

import subprocess
import sys
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parent
    app_path = root / "app.py"
    if not app_path.exists():
        print(f"Error: {app_path} tidak ditemukan.")
        return 1

    # Gunakan Python dari .venv jika tersedia
    venv_candidates = [
        root / ".venv" / "Scripts" / "python.exe",
        root / ".venv" / "bin" / "python",
    ]
    python_exe = next((str(p) for p in venv_candidates if p.exists()), sys.executable)

    print(f"Menjalankan Web UI demo dengan: {python_exe}")
    cmd = [python_exe, "-m", "streamlit", "run", str(app_path)]
    return subprocess.call(cmd, cwd=str(root))


if __name__ == "__main__":
    raise SystemExit(main())
