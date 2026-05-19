from pathlib import Path

from project_analyzer.readme.rules import README_FILE_NAME


## README 檔案偵測器
def detect_readme_path(root_path: Path) -> Path | None:
    readme_path = root_path / README_FILE_NAME
    if not readme_path.is_file():
        return None

    return readme_path
