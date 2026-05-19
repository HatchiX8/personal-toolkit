import os
from pathlib import Path

from project_analyzer.config.detectors import count_text_file_lines, detect_large_file
from project_analyzer.config.filters import should_skip_file
from project_analyzer.config.rules import EXCLUDE_DIRECTORY_NAMES
from project_analyzer.config.types import ConfigAnalysisResult, FileTypeLineCount, LargeFile

## 負責串接整個 config 分析流程的功能流程，將偵測器和過濾器的功能組合起來，提供一個簡單的接口給 app.py 呼叫。

def analyze_config(project_path: Path) -> ConfigAnalysisResult:
    root_path = project_path.expanduser().resolve() # 把輸入路徑轉成正式絕對路徑

    # 確認路徑是否存在
    if not root_path.exists():
        raise FileNotFoundError(f"Project path does not exist: {root_path}")
    # 確認這是不是資料夾
    if not root_path.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {root_path}")

    # 建立分析期間的暫存狀態
    line_counts: dict[str, FileTypeLineCount] = {}
    large_files: list[LargeFile] = []
    skipped_file_count = 0

    # 使用 os.walk 遞迴掃描專案目錄，獲取每個目錄的路徑、子目錄名稱和檔案名稱。
    for current_dir_text, dir_names, file_names in os.walk(root_path):
        dir_names[:] = [
            dir_name
            for dir_name in dir_names
            if dir_name not in EXCLUDE_DIRECTORY_NAMES
        ]

        current_dir = Path(current_dir_text) # 把目前資料夾轉成 Path 物件

        # 瀝遍目前資料夾的每個檔案，進行過濾、行數計算和大型檔案偵測。
        for file_name in file_names:
            file_path = current_dir / file_name

            # 第一關，套用檔案過濾器，如果 should_skip_file 回傳 True，表示這個檔案應該被略過，不進行後續分析，直接跳到下一個檔案。
            if should_skip_file(file_path): 
                skipped_file_count += 1
                continue

            # 第二關，檢查是否為大型檔案，並加入檔案列表，如果是大型檔案，則不進行行數計算，直接跳到下一個檔案。
            large_file = detect_large_file(file_path)
            if large_file is not None:
                large_files.append(large_file)
            
            # 第三關，讀取檔案內容計算行數，如果無法計算行數（例如檔案不是文本或是二進位），則將該檔案視為被略過，增加 skipped_file_count 計數，並跳到下一個檔案。
            line_count = count_text_file_lines(file_path)
            if line_count is None:
                skipped_file_count += 1
                continue
            
            # 取得副檔名類型
            file_type = file_path.suffix.lower() or "[no extension]"
            # 取得目前副檔名統計
            current_count = line_counts.get(
                file_type,
                FileTypeLineCount(file_type=file_type, file_count=0, line_count=0),
            )
            line_counts[file_type] = FileTypeLineCount(
                file_type=file_type,
                file_count=current_count.file_count + 1, # 累加檔案數量
                line_count=current_count.line_count + line_count, # 累加行數
            )

    return ConfigAnalysisResult(
        root_path=str(root_path),
        line_counts=sorted(line_counts.values(), key=lambda item: item.file_type),
        large_files=sorted(large_files, key=lambda item: item.size_bytes, reverse=True),
        skipped_file_count=skipped_file_count,
    )
