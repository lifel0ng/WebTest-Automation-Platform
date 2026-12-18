"""启动 WebTest Automation Platform 的 Streamlit 管理界面。"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> int:
    """启动 Streamlit 服务，并将额外参数传给 streamlit run。"""
    project_root = Path(__file__).resolve().parent
    app_path = project_root / "dashboard" / "app.py"
    command = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(app_path),
        "--browser.gatherUsageStats=false",
        *sys.argv[1:],
    ]
    return subprocess.call(command, cwd=project_root)


if __name__ == "__main__":
    raise SystemExit(main())
