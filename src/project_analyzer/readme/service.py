from pathlib import Path

from project_analyzer.readme.detectors import detect_project_files, detect_technologies
from project_analyzer.readme.rules import README_FILE_NAME
from project_analyzer.readme.types import ReadmeAnalysisResult

## 負責串接整個 README 分析流程的功能流程，將偵測器的功能組合起來，提供一個簡單的接口給 app.py 呼叫。
# README 分析服務入口
def analyze_readme(project_path: Path) -> ReadmeAnalysisResult:
    root_path = project_path.expanduser().resolve()

    # 確認路徑是否存在
    if not root_path.exists():
        raise FileNotFoundError(f"Project path does not exist: {root_path}")
    # 確認這是不是資料夾
    if not root_path.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {root_path}")

    # 呼叫 detector，開始掃描特定檔案
    project_files = detect_project_files(root_path)
    # 確認 README.md 是否存在
    readme_exists = any(
        project_file.name == README_FILE_NAME and project_file.exists
        for project_file in project_files
    )
    
    #建立最終分析結果 
    return ReadmeAnalysisResult(
        root_path=str(root_path),
        readme_exists=readme_exists,
        project_files=project_files,
        technologies=detect_technologies(project_files),
    )
