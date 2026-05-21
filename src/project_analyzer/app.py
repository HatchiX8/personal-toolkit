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
    print(f"專案路徑：{result.root_path}")
    print(f"排除來源：{result.exclude_source}")
    print(f"檔案數：{result.file_count}")
    print(f"資料夾數：{result.directory_count}")
    print("副檔名統計：")

    # 如果extension_counts是空的，印出(none)，但後續 README 分析仍要輸出
    # result.extension_counts為字典
    if not result.extension_counts:
        print("  （無）")
    else:
        # 瀝遍 result.extension_counts字典，並輸出每個副檔名及其對應的數量
        for extension, count in result.extension_counts.items():
            print(f"  {extension}: {count}")

    ## README分析輸出
    # 輸出層
    print("README 分析：")
    print(f"  README.md：{'已找到' if readme_result.readme_exists else '缺少'}")

    ## config分析輸出
    print("設定檔分析：")
    print("  設定檔：")

    # 開始瀝遍設定檔
    for config_file in config_result.config_files:
        # 確認檔案是否存在
        status = "已找到" if config_file.exists else "缺少"
        print(f"    {config_file.name}：{status}")

    # 開始列出可能的技術棧
    print("  可能使用的技術：")
    # 如果分析不出技術棧，印出(unknown)，但後續仍要輸出 stats 分析的結果
    if not config_result.technologies:
        print("    （未知）")
    else:
        # 列出技術名稱
        for technology in config_result.technologies:
            print(f"    {technology}")

    ## stats分析輸出
    print("統計分析：")
    print(f"  略過檔案數：{stats_result.skipped_file_count}") # 有多少檔案被略過
    print("  行數統計：")
    
    # 如果沒有任何行數資料，印出(none)，但後續仍要輸出大型檔案的結果
    if not stats_result.line_counts:
        print("    （無）")
    else:
        # 瀝遍行數資料，並輸出每種類型的行數和檔案數量
        for line_count in stats_result.line_counts:
            print(
                f"    {line_count.file_type}："
                f"{line_count.line_count} 行 / {line_count.file_count} 個檔案"
            )

    # 列出大型檔案
    print("  大型檔案：")
    if not stats_result.large_files:
        print("    （無）")
    else:
        for large_file in stats_result.large_files:
            print(f"    {large_file.path}：{large_file.size_bytes} bytes")

    ## module_analyzer分析輸出
    print("模組分析：")
    print("  模組資料夾：")
    for module_directory in module_result.module_directories:
        status = "已找到" if module_directory.exists else "缺少"
        if module_directory.path is None:
            print(f"    {module_directory.name}：{status}")
        else:
            print(f"    {module_directory.name}：{status}（{module_directory.path}）")

    print("  可能的分層：")
    if not module_result.layers:
        print("    （未知）")
    else:
        for layer in module_result.layers:
            print(f"    {layer}")

    print("  可能的入口檔案：")
    if not module_result.entry_files:
        print("    （無）")
    else:
        for entry_file in module_result.entry_files:
            print(f"    {entry_file.name}：{entry_file.path}")

    ## reporter輸出
    print("報告：")
    print(f"  architecture-summary.md：{report_result.path}")
