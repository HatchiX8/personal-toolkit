from pathlib import Path

from project_analyzer.config.rules import CONFIG_FILE_NAMES, TECHNOLOGY_FILE_RULES
from project_analyzer.config.types import DetectedConfigFile


## 專案設定檔偵測器
def detect_config_files(root_path: Path) -> list[DetectedConfigFile]:
    detected_files: list[DetectedConfigFile] = []

    # 逐個檢查規則中的設定檔
    for file_name in CONFIG_FILE_NAMES:
        file_path = root_path / file_name
        exists = file_path.is_file()
        detected_files.append(
            DetectedConfigFile(
                name=file_name,
                exists=exists,
                path=str(file_path) if exists else None,
            )
        )

    return detected_files


# 技術推測器
def detect_technologies(config_files: list[DetectedConfigFile]) -> list[str]:
    existing_file_names = {config_file.name for config_file in config_files if config_file.exists}
    technologies: list[str] = []
    # 逐個檢查技術規則
    for technology, file_names in TECHNOLOGY_FILE_RULES.items():
        if any(file_name in existing_file_names for file_name in file_names):
            technologies.append(technology)

    return technologies
