#!/usr/bin/env python
"""
Streamlit Web UI 실행 스크립트
표준화된 프로젝트 구조에서 app.py 실행
"""

import sys
import subprocess
import os
from pathlib import Path

# 프로젝트 루트
project_root = Path(__file__).parent
app_path = str(project_root / "src" / "qa_engine" / "app.py")

# PYTHONPATH 설정 (src/qa_engine을 추가하여 modules를 찾을 수 있게 함)
env = os.environ.copy()
pythonpath = str(project_root / "src" / "qa_engine")
env["PYTHONPATH"] = pythonpath + os.pathsep + env.get("PYTHONPATH", "")

# Streamlit 실행
if __name__ == "__main__":
    subprocess.run([sys.executable, "-m", "streamlit", "run", app_path], env=env)
