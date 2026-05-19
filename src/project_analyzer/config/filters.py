from pathlib import Path

from project_analyzer.config.rules import (
    BINARY_EXTENSIONS,
    IMAGE_EXTENSIONS,
    LOCK_FILE_NAMES,
)

## 依照rules定義的規則，判斷是否應該略過某個檔案的功能模組。這些功能被 config 分析器呼叫，以確保在分析過程中不會處理不必要或不適合分析的檔案。
def should_skip_file(file_path: Path) -> bool:
    file_name = file_path.name # 取得檔案名稱
    suffix = file_path.suffix.lower() # 取得副檔名並轉成小寫，以便後續比對

    return (
        file_name in LOCK_FILE_NAMES # 如果檔案名稱在 LOCK_FILE_NAMES 中，則略過
        or suffix == ".lock" # 如果副檔名是 .lock，也略過
        or suffix in IMAGE_EXTENSIONS # 圖片檔直接跳過
        or suffix in BINARY_EXTENSIONS # 二進位檔直接跳過
    )


def is_binary_text(content: str) -> bool:
    return "\x00" in content
