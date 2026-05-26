from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parent
SRC_PATH = PROJECT_ROOT / "src"

# 直接用 `python api_analyzer.py` 執行時，先把 src 加進 import 路徑，才能載入既有套件。
sys.path.insert(0, str(SRC_PATH))

from api_analyzer.cli import main


if __name__ == "__main__":
    main()
