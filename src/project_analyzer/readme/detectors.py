from pathlib import Path

# 規則放置在rules
from project_analyzer.readme.rules import PROJECT_FILE_NAMES, TECHNOLOGY_FILE_RULES
from project_analyzer.readme.types import DetectedProjectFile

## 專案特徵偵測器

# 掃描專案根目錄，檢查是否存在特定檔案，並根據這些檔案推測可能的技術棧。
def detect_project_files(root_path: Path) -> list[DetectedProjectFile]:
    detected_files: list[DetectedProjectFile] = []

    # 逐筆檢查 PROJECT_FILE_NAMES 中定義的檔案是否存在於專案根目錄，並將結果封裝成 DetectedProjectFile 物件加入 detected_files 列表。
    for file_name in PROJECT_FILE_NAMES:
        file_path = root_path / file_name
        exists = file_path.is_file()
        detected_files.append(
            DetectedProjectFile(
                name=file_name,
                exists=exists,
                path=str(file_path) if exists else None,
            )
        )

    return detected_files

# 技術推測器
def detect_technologies(project_files: list[DetectedProjectFile]) -> list[str]:
    
    # 將存在的檔案名稱收集到 existing_file_names 集合中，以便後續比對。
    existing_file_names = {project_file.name for project_file in project_files if project_file.exists}
    technologies: list[str] = []

    # 檢查 TECHNOLOGY_FILE_RULES 中定義的規則，若專案中存在對應的檔案，則將對應的技術名稱加入 technologies 列表。
    for technology, file_names in TECHNOLOGY_FILE_RULES.items():
        # 只要規則中的任一檔案存在，就判定該技術存在
        if any(file_name in existing_file_names for file_name in file_names):
            technologies.append(technology) #加入結果

    return technologies
