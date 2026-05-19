from pathlib import Path

from project_analyzer.readme.detectors import detect_readme_path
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

    # 呼叫 detector，確認 README.md 是否存在
    readme_path = detect_readme_path(root_path)
    
    #建立最終分析結果 
    return ReadmeAnalysisResult(
        root_path=str(root_path),
        readme_exists=readme_path is not None,
        readme_path=str(readme_path) if readme_path is not None else None,
    )
