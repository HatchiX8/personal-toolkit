from pathlib import Path  #將路徑轉換成Path物件 path('路徑')

# 匯入掃描專案的函式，將掃描職責指定給scan_project
from project_analyzer.config import analyze_config
from project_analyzer.module_analyzer import analyze_modules
from project_analyzer.readme import analyze_readme
from project_analyzer.reporter import write_architecture_summary
from project_analyzer.scanner import scan_project 
from project_analyzer.stats import analyze_stats


def run(project_path: Path) -> None: # None代表沒有任何回傳值
    result = scan_project(project_path) # 呼叫核心掃描器
    readme_result = analyze_readme(project_path) # 呼叫 README 分析器
    config_result = analyze_config(project_path) # 呼叫 config 分析器
    stats_result = analyze_stats(project_path) # 呼叫 stats 分析器
    module_result = analyze_modules(project_path) # 呼叫 module_analyzer 分析器
    write_architecture_summary(
        project_path=project_path,
        scan_result=result,
        readme_result=readme_result,
        config_result=config_result,
        stats_result=stats_result,
        module_result=module_result,
    )
