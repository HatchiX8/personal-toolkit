from pathlib import Path  #將路徑轉換成Path物件 path('路徑')

# 匯入掃描專案的函式，將掃描職責指定給scan_project
from project_analyzer.config import analyze_config
from project_analyzer.readme import analyze_readme
from project_analyzer.scanner import scan_project 


def run(project_path: Path) -> None: # None代表沒有任何回傳值
    result = scan_project(project_path) # 呼叫核心掃描器
    readme_result = analyze_readme(project_path) # 呼叫 README 分析器
    config_result = analyze_config(project_path) # 呼叫 config 分析器
    
    ##檔案分析輸出
    # 輸出層，將結果以易讀的格式印出來
    print(f"Project path: {result.root_path}")
    print(f"Exclude source: {result.exclude_source}")
    print(f"Files: {result.file_count}")
    print(f"Directories: {result.directory_count}")
    print("Extensions:")

    # 如果extension_counts是空的，印出(none)，但後續 README 分析仍要輸出
    # result.extension_counts為字典
    if not result.extension_counts:
        print("  (none)")
    else:
        # 瀝遍 result.extension_counts字典，並輸出每個副檔名及其對應的數量
        for extension, count in result.extension_counts.items():
            print(f"  {extension}: {count}")

    ## README分析輸出
    # 輸出層
    print("README Analysis:")
    print(f"  README.md: {'found' if readme_result.readme_exists else 'missing'}")
    print("  Project files:")

    # 開始瀝遍檔案
    for project_file in readme_result.project_files:
        # 確認檔案是否存在
        status = "found" if project_file.exists else "missing"
        print(f"    {project_file.name}: {status}")

    # 開始列出可能的技術棧
    print("  Possible technologies:")
    # 如果分析不出技術棧，印出(unknown)，但後續仍要輸出 README 分析的結果
    if not readme_result.technologies:
        print("    (unknown)")
    else:
        # 列出技術名稱
        for technology in readme_result.technologies:
            print(f"    {technology}")

    ## config分析輸出
    print("Config Analysis:")
    print(f"  Skipped files: {config_result.skipped_file_count}") # 有多少檔案被略過
    print("  Line counts:")
    
    # 如果沒有任何行數資料，印出(none)，但後續仍要輸出大型檔案的結果
    if not config_result.line_counts:
        print("    (none)")
    else:
        # 瀝遍行數資料，並輸出每種類型的行數和檔案數量
        for line_count in config_result.line_counts:
            print(
                f"    {line_count.file_type}: "
                f"{line_count.line_count} lines / {line_count.file_count} files"
            )

    # 列出大型檔案
    print("  Large files:")
    if not config_result.large_files:
        print("    (none)")
    else:
        for large_file in config_result.large_files:
            print(f"    {large_file.path}: {large_file.size_bytes} bytes")
