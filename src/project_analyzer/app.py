from pathlib import Path  ##將路徑轉換成Path物件 path('路徑')

## 匯入掃描專案的函式，將掃描職責指定給scan_project
from project_analyzer.scanner import scan_project 


def run(project_path: Path) -> None: ## None代表沒有任何回傳值
    result = scan_project(project_path) ## 呼叫核心掃描器

    ## 輸出層，將結果以易讀的格式印出來
    print(f"Project path: {result.root_path}")
    print(f"Exclude source: {result.exclude_source}")
    print(f"Files: {result.file_count}")
    print(f"Directories: {result.directory_count}")
    print("Extensions:")

    ## 如果extension_counts是空的，印出(none)並結束函式
    ## result.extension_counts為字典
    if not result.extension_counts:
        print("  (none)")
        return

    ## 瀝遍 result.extension_counts字典，並輸出每個副檔名及其對應的數量
    for extension, count in result.extension_counts.items():
        print(f"  {extension}: {count}")
