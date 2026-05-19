from pathlib import Path

from project_analyzer.module_analyzer.detectors import (
    detect_entry_files,
    detect_layers,
    detect_module_directories,
)
from project_analyzer.module_analyzer.types import ModuleAnalysisResult


## 負責串接整個 module_analyzer 分析流程，提供模組資料夾、分層與入口檔案判斷。
def analyze_modules(project_path: Path) -> ModuleAnalysisResult:
    root_path = project_path.expanduser().resolve()

    # 確認路徑是否存在
    if not root_path.exists():
        raise FileNotFoundError(f"Project path does not exist: {root_path}")
    # 確認這是不是資料夾
    if not root_path.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {root_path}")

    module_directories = detect_module_directories(root_path)

    return ModuleAnalysisResult(
        root_path=str(root_path),
        module_directories=module_directories,
        layers=detect_layers(module_directories),
        entry_files=detect_entry_files(root_path),
    )
