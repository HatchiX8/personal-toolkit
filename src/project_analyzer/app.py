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
    report_result = write_architecture_summary(
        project_path=project_path,
        scan_result=result,
        readme_result=readme_result,
        config_result=config_result,
        stats_result=stats_result,
        module_result=module_result,
    )
    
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

    ## config分析輸出
    print("Config Analysis:")
    print("  Config files:")

    # 開始瀝遍設定檔
    for config_file in config_result.config_files:
        # 確認檔案是否存在
        status = "found" if config_file.exists else "missing"
        print(f"    {config_file.name}: {status}")

    # 開始列出可能的技術棧
    print("  Possible technologies:")
    # 如果分析不出技術棧，印出(unknown)，但後續仍要輸出 stats 分析的結果
    if not config_result.technologies:
        print("    (unknown)")
    else:
        # 列出技術名稱
        for technology in config_result.technologies:
            print(f"    {technology}")

    ## stats分析輸出
    print("Stats Analysis:")
    print(f"  Skipped files: {stats_result.skipped_file_count}") # 有多少檔案被略過
    print("  Line counts:")
    
    # 如果沒有任何行數資料，印出(none)，但後續仍要輸出大型檔案的結果
    if not stats_result.line_counts:
        print("    (none)")
    else:
        # 瀝遍行數資料，並輸出每種類型的行數和檔案數量
        for line_count in stats_result.line_counts:
            print(
                f"    {line_count.file_type}: "
                f"{line_count.line_count} lines / {line_count.file_count} files"
            )

    # 列出大型檔案
    print("  Large files:")
    if not stats_result.large_files:
        print("    (none)")
    else:
        for large_file in stats_result.large_files:
            print(f"    {large_file.path}: {large_file.size_bytes} bytes")

    ## module_analyzer分析輸出
    print("Module Analysis:")
    print("  Module directories:")
    for module_directory in module_result.module_directories:
        status = "found" if module_directory.exists else "missing"
        if module_directory.path is None:
            print(f"    {module_directory.name}: {status}")
        else:
            print(f"    {module_directory.name}: {status} ({module_directory.path})")

    print("  Possible layers:")
    if not module_result.layers:
        print("    (unknown)")
    else:
        for layer in module_result.layers:
            print(f"    {layer}")

    print("  Possible entry files:")
    if not module_result.entry_files:
        print("    (none)")
    else:
        for entry_file in module_result.entry_files:
            print(f"    {entry_file.name}: {entry_file.path}")

    ## reporter輸出
    print("Report:")
    print(f"  architecture-summary.md: {report_result.path}")
