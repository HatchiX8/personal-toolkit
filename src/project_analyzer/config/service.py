from pathlib import Path

from project_analyzer.config.detectors import detect_config_files, detect_technologies
from project_analyzer.config.types import ConfigAnalysisResult


## 負責串接整個 config 分析流程，提供設定檔偵測與技術棧推測結果。
def analyze_config(project_path: Path) -> ConfigAnalysisResult:
    root_path = project_path.expanduser().resolve()

    # 確認路徑是否存在
    if not root_path.exists():
        raise FileNotFoundError(f"Project path does not exist: {root_path}")
    # 確認這是不是資料夾
    if not root_path.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {root_path}")

    config_files = detect_config_files(root_path)

    return ConfigAnalysisResult(
        root_path=str(root_path),
        config_files=config_files,
        technologies=detect_technologies(config_files),
    )
