#!/usr/bin/env python
"""
CLI 실행 스크립트
표준화된 프로젝트 구조에서 main.py 실행
"""

import sys
from pathlib import Path

# 프로젝트 루트를 Python path에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
# src/qa_engine도 추가하여 modules를 찾을 수 있게 함
sys.path.insert(0, str(project_root / "src" / "qa_engine"))

# main 실행
from src.qa_engine.main import main

if __name__ == "__main__":
    main()
