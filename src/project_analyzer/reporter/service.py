from pathlib import Path

from project_analyzer.config.types import ConfigAnalysisResult
from project_analyzer.module_analyzer.types import (
    DetectedEntryFile,
    DetectedModuleDirectory,
    ModuleAnalysisResult,
)
from project_analyzer.readme.types import ReadmeAnalysisResult
from project_analyzer.reporter.types import ReportResult
from project_analyzer.scanner.types import ScanResult
from project_analyzer.stats.types import FileTypeLineCount, LargeFile, StatsAnalysisResult


REPORT_FILE_NAME = "architecture-summary.md"


# 這個函式負責把前面各分析模組產出的資料，整理成報告內容並寫入專案根目錄。
def write_architecture_summary(
    project_path: Path,
    scan_result: ScanResult,
    readme_result: ReadmeAnalysisResult,
    config_result: ConfigAnalysisResult,
    stats_result: StatsAnalysisResult,
    module_result: ModuleAnalysisResult,
) -> ReportResult:
    # 先把使用者傳入的路徑轉成絕對路徑，後續檢查與輸出報告位置才會穩定。
    root_path = project_path.expanduser().resolve()

    # 若目標不存在就停止，避免把報告寫到錯誤或意外建立的路徑。
    if not root_path.exists():
        raise FileNotFoundError(f"專案路徑不存在：{root_path}")
    # 報告要寫在專案資料夾內；如果傳入的是檔案，後續組合輸出路徑會不合理。
    if not root_path.is_dir():
        raise NotADirectoryError(f"專案路徑不是資料夾：{root_path}")

    # 報告檔名固定，資料流是「分析結果 -> markdown 文字 -> architecture-summary.md」。
    report_path = root_path / REPORT_FILE_NAME
    report_content = build_architecture_summary(
        scan_result=scan_result,
        readme_result=readme_result,
        config_result=config_result,
        stats_result=stats_result,
        module_result=module_result,
    )
    # 寫入時明確指定 UTF-8，確保報告內容跨環境讀取時不會因編碼不同而亂碼。
    report_path.write_text(report_content, encoding="utf-8")

    # 回傳報告位置與章節數，讓呼叫端知道這次輸出的結果在哪裡。
    return ReportResult(
        path=str(report_path),
        section_count=4,
    )


# 這個函式只負責組裝 markdown 字串，不直接寫檔，讓「內容產生」與「檔案輸出」分開。
def build_architecture_summary(
    scan_result: ScanResult,
    readme_result: ReadmeAnalysisResult,
    config_result: ConfigAnalysisResult,
    stats_result: StatsAnalysisResult,
    module_result: ModuleAnalysisResult,
) -> str:
    # lines 以清單累積每一行 markdown，最後再合併成完整文字，方便依章節逐步加入資料。
    lines: list[str] = [
        "# 架構摘要",
        "",
        "## 概覽",
        "",
        f"- 專案路徑：`{scan_result.root_path}`",
        f"- README.md：{_format_status(readme_result.readme_exists)}",
        f"- 可能使用的技術：{_format_text_list(config_result.technologies)}",
        f"- 可能的分層：{_format_text_list(module_result.layers)}",
        "",
        "## 檔案統計",
        "",
        f"- 檔案數：{scan_result.file_count}",
        f"- 資料夾數：{scan_result.directory_count}",
        f"- 排除來源：`{scan_result.exclude_source}`",
        f"- 略過檔案數：{stats_result.skipped_file_count}",
        "",
        "### 副檔名統計",
        "",
    ]

    # 檔案副檔名統計來自 scanner，先格式化成 markdown 條列後接到目前章節。
    lines.extend(_format_key_value_items(scan_result.extension_counts, empty_text="- （無）"))
    lines.extend(["", "### 行數統計", ""])
    # 行數統計來自 stats 模組，這裡只處理呈現格式，不重新計算資料。
    lines.extend(_format_line_counts(stats_result.line_counts))
    lines.extend(["", "### 大型檔案", ""])
    # 大檔案清單代表潛在維護風險，因此放在 File Stats 底下接續呈現。
    lines.extend(_format_large_files(stats_result.large_files))
    lines.extend(["", "## 模組", "", "### 模組資料夾", ""])
    # module_result 已經完成偵測，reporter 只把偵測結果轉成可閱讀的條列。
    lines.extend(_format_module_directories(module_result.module_directories))
    lines.extend(["", "### 入口檔案", ""])
    # 入口檔案會幫助讀者理解程式從哪裡開始執行，所以獨立成一個小節。
    lines.extend(_format_entry_files(module_result.entry_files))
    lines.extend(["", "## 風險", ""])
    # 風險判斷集中在 _detect_risks，讓主流程維持「收集章節」的閱讀順序。
    lines.extend(_detect_risks(readme_result, config_result, stats_result, module_result))

    # markdown 檔案最後保留換行，讓輸出檔符合常見文字檔格式。
    return "\n".join(lines) + "\n"


# 這個函式把布林值轉成報告用文字，避免每個呼叫點重複寫 found/missing 判斷。
def _format_status(exists: bool) -> str:
    # exists 代表偵測結果是否存在；報告只需要顯示讀者看得懂的狀態字。
    return "已找到" if exists else "缺少"


# 這個函式把文字清單轉成逗號分隔字串，專門用在 Overview 的摘要欄位。
def _format_text_list(values: list[str]) -> str:
    # 沒有偵測到值時顯示 unknown，讓讀者知道是「未知」而不是報告漏印。
    if not values:
        return "（未知）"

    # 有多個值時合併成單行，讓 Overview 保持簡短可掃讀。
    return ", ".join(values)


# 這個函式把 key/value 統計資料轉成 markdown 條列，例如副檔名與檔案數。
def _format_key_value_items(items: dict[str, int], empty_text: str) -> list[str]:
    # 空資料也要回傳一行文字，避免報告章節只有標題沒有內容。
    if not items:
        return [empty_text]

    # 每個 key/value 都轉成一行，讓統計資料在 markdown 中容易閱讀。
    return [f"- `{key}`: {value}" for key, value in items.items()]


# 這個函式把各類檔案行數統計轉成 markdown 條列。
def _format_line_counts(line_counts: list[FileTypeLineCount]) -> list[str]:
    # 沒有可用行數統計時仍回傳佔位文字，維持報告結構完整。
    if not line_counts:
        return ["- （無）"]

    # 每個 line_count 物件都已包含檔案類型、總行數與檔案數，這裡只負責呈現。
    return [
        f"- `{line_count.file_type}`：{line_count.line_count} 行 / {line_count.file_count} 個檔案"
        for line_count in line_counts
    ]


# 這個函式把大檔案偵測結果轉成 markdown 條列。
def _format_large_files(large_files: list[LargeFile]) -> list[str]:
    # 沒有大檔案也是重要結果，因此用 none 明確告訴讀者目前沒有項目。
    if not large_files:
        return ["- （無）"]

    # 每個 large_file 帶有路徑與大小，報告保留這兩個資訊方便後續人工檢查。
    return [
        f"- `{large_file.path}`：{large_file.size_bytes} bytes"
        for large_file in large_files
    ]


# 這個函式把模組資料夾偵測結果轉成 markdown 條列，幫助讀者理解專案分層。
def _format_module_directories(
    module_directories: list[DetectedModuleDirectory],
) -> list[str]:
    # 沒有偵測到常見模組資料夾時，以 none 保留章節，避免讀者誤以為輸出中斷。
    if not module_directories:
        return ["- （無）"]

    # 需要逐筆判斷是否有 path，所以使用一般 for 迴圈讓條件流程更清楚。
    lines: list[str] = []
    for module_directory in module_directories:
        # exists 是布林值，先轉成報告用狀態文字再放進輸出行。
        status = _format_status(module_directory.exists)
        # path 為 None 代表只偵測到模組名稱或概念，沒有實際路徑可附加。
        if module_directory.path is None:
            lines.append(f"- `{module_directory.name}`：{status}")
        # 有實際路徑時一併顯示，讓讀者能回到專案中定位該模組。
        else:
            lines.append(f"- `{module_directory.name}`：{status}（`{module_directory.path}`）")

    # 回傳完整條列給主報告組裝流程接續使用。
    return lines


# 這個函式把入口檔案偵測結果轉成 markdown 條列。
def _format_entry_files(entry_files: list[DetectedEntryFile]) -> list[str]:
    # 沒有入口檔案時仍輸出 none，讓後續 Risks 章節可以再補充可能影響。
    if not entry_files:
        return ["- （無）"]

    # 入口檔案只需要名稱與路徑，讓讀者快速判斷程式可能從哪裡啟動。
    return [
        f"- `{entry_file.name}`：`{entry_file.path}`"
        for entry_file in entry_files
    ]


# 這個函式集中判斷報告中的風險提示，輸入是各分析模組的結果，輸出是 markdown 條列。
def _detect_risks(
    readme_result: ReadmeAnalysisResult,
    config_result: ConfigAnalysisResult,
    stats_result: StatsAnalysisResult,
    module_result: ModuleAnalysisResult,
) -> list[str]:
    # 先建立空清單，後續每個條件命中時就追加一則風險。
    risks: list[str] = []

    # README 不存在會降低新成員理解專案的速度，因此列為 onboarding 風險。
    if not readme_result.readme_exists:
        risks.append("- 缺少 README.md，專案導覽與交接脈絡可能不足。")
    # 沒有偵測到技術設定檔時，代表工具無法明確推論技術棧，需要人工確認。
    if not config_result.technologies:
        risks.append("- 未找到已知設定檔，技術棧目前不明確。")
    # 沒有常見分層資訊時，專案結構可能不是工具可辨識的模式，因此提示人工 review。
    if not module_result.layers:
        risks.append("- 未偵測到常見模組分層，專案結構可能需要人工檢視。")
    # 沒有入口檔案會讓執行流程起點不明確，對理解資料流尤其重要。
    if not module_result.entry_files:
        risks.append("- 未偵測到常見入口檔案，執行起點目前不明確。")
    # 大檔案可能是產物、資料檔或過大的原始碼，會影響維護與 repository 體積。
    if stats_result.large_files:
        risks.append("- 偵測到大型檔案，可能需要檢查是否為產物、資料檔或過大的原始碼。")
    # skipped_file_count 大於 0 代表有些檔案未納入分析，報告結論可能不完整。
    if stats_result.skipped_file_count > 0:
        risks.append("- 部分檔案因 lock file、二進位檔或不支援的文字格式而被略過。")

    # 若沒有任何風險命中，也回傳一行明確結果，避免 Risks 章節空白。
    if not risks:
        return ["- 目前靜態分析未偵測到明顯風險。"]

    # 有風險時直接回傳累積清單，順序就是上方判斷的閱讀順序。
    return risks
