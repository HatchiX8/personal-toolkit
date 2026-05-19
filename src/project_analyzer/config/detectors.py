from pathlib import Path

from project_analyzer.config.filters import is_binary_text
from project_analyzer.config.rules import LARGE_FILE_SIZE_BYTES
from project_analyzer.config.types import LargeFile

## 讀取檔案內容，計算行數，並偵測大型檔案的功能模組。這些功能被 config 分析器呼叫，以提供更深入的專案分析結果。

# 行數計算器
def count_text_file_lines(file_path: Path) -> int | None:
    try:
        content = file_path.read_text(encoding="utf-8")
    # 如果 UTF-8 解析失敗，直接放棄分析，回傳 None，表示無法計算行數。    
    except UnicodeDecodeError:
        return None

    # 即使讀成功，也要檢查內容是否為二進位或非文本，如果是，則同樣回傳 None，表示無法計算行數。
    if is_binary_text(content):
        return None

    return len(content.splitlines())

# 大檔案偵測器
def detect_large_file(file_path: Path) -> LargeFile | None:
    # 取得檔案大小(byte)
    size_bytes = file_path.stat().st_size
    if size_bytes < LARGE_FILE_SIZE_BYTES:
        return None

    return LargeFile(path=str(file_path), size_bytes=size_bytes)
