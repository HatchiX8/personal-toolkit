import os
from fnmatch import fnmatch
from pathlib import Path

from project_analyzer.scanner.rules import DEFAULT_EXCLUDE_PATTERNS
from project_analyzer.scanner.types import ScanResult

# 核心掃描器，接收一個專案路徑，掃描該專案後回傳一個ScanResult物件，包含專案的基本資訊和統計數據
def scan_project(project_path: Path) -> ScanResult:
    # 轉換使用者傳入的路徑，確保它是絕對路徑並且存在
    root_path = project_path.expanduser().resolve()

    # 驗證路徑是否存在且為資料夾，如果不符合條件，則拋出相應的錯誤
    if not root_path.exists():
        raise FileNotFoundError(f"Project path does not exist: {root_path}")
    if not root_path.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {root_path}")

    # 載入過濾規則，過濾專案根目錄中的.gitignore，如果沒有該文件，則使用預設的過濾規則
    exclude_patterns, exclude_source = _load_exclude_patterns(root_path)

    # 初始化統計資料
    file_count = 0 ## 統計專案中的檔案數量
    directory_count = 0 ## 統計專案中的資料夾數量
    extension_counts: dict[str, int] = {} ## 統計專案中不同副檔名的數量，使用字典來儲存副檔名和對應的數量

    # 遞迴掃描資料夾工具，os.walk會返回當前資料夾的路徑、該資料夾下的子資料夾名稱列表和檔案名稱列表
    for current_dir_text, dir_names, file_names in os.walk(root_path):
        current_dir = Path(current_dir_text)

        # 動態修改 os.walk 的掃描行為，避免os.walk進入被過濾的資料夾全掃描
        # 不進去比進去後再過濾快很多
        dir_names[:] = [
            dir_name
            for dir_name in dir_names
            if not _is_excluded(current_dir / dir_name, root_path, exclude_patterns, True)
        ]

        # Path 物件把 / 重新定義成「路徑拼接」
        # 所以 current_dir / dir_name
        # 是在組合完整資料夾路徑
        for dir_name in dir_names:
            if current_dir / dir_name != root_path:
                directory_count += 1

        # 同樣的邏輯應用在檔案上，組合完整檔案路徑後，檢查是否被過濾，如果沒有被過濾則統計檔案數量和副檔名數量
        for file_name in file_names:
            file_path = current_dir / file_name
            if _is_excluded(file_path, root_path, exclude_patterns, False):
                continue

            file_count += 1
            extension = file_path.suffix.lower() or "[no extension]"
            extension_counts[extension] = extension_counts.get(extension, 0) + 1

    # 最後將掃描結果封裝成 ScanResult 物件並回傳，包含專案的根路徑、檔案數量、資料夾數量、不同副檔名的統計以及使用的過濾規則來源
    return ScanResult(
        root_path=str(root_path),
        file_count=file_count,
        directory_count=directory_count,
        extension_counts=dict(sorted(extension_counts.items())),
        exclude_source=exclude_source,
    )

# 規則載入器，決定這次掃描要使用哪些排除規則
def _load_exclude_patterns(root_path: Path) -> tuple[list[str], str]: # tuple回傳兩個值
   
    gitignore_path = root_path / ".gitignore"  # 組合 .gitignore 路徑
    
    # 如果 .gitignore 不存在，則回傳預設的排除規則和來源標識 "default"
    if not gitignore_path.exists():
        return DEFAULT_EXCLUDE_PATTERNS, "default"

    # 先複製一份預設規則，確保不會修改到原始的預設規則列表
    patterns = list(DEFAULT_EXCLUDE_PATTERNS) 

    # 讀取 .gitignore 文件的內容，逐行處理，將有效的規則加入到 patterns 列表中，並且確保不會重複添加相同的規則
    for line in gitignore_path.read_text(encoding="utf-8").splitlines():
        pattern = line.strip()
        if not pattern or pattern.startswith("#"):
            continue
        if pattern not in patterns:
            patterns.append(pattern)

    return patterns, ".gitignore"

# 核心規則判斷器，根據當前檢查的路徑、專案根路徑、排除規則列表和是否為資料夾的資訊，判斷該路徑是否應該被排除在掃描之外
def _is_excluded(
    path: Path, # 目前正在檢查的路徑。
    root_path: Path, # 專案的根路徑，用於計算相對路徑。
    patterns: list[str], # 排除規則列表，包含預設規則和從 .gitignore 讀取的規則。
    is_directory: bool, # 布林值，指示當前檢查的路徑是否為資料夾。
) -> bool:
    
    # 計算當前路徑相對於專案根路徑的相對路徑，並將其轉換為 POSIX 格式（使用 / 作為分隔符），以便與排除規則進行匹配
    relative_path = path.relative_to(root_path).as_posix()
    
    # 根據是否為資料夾，決定要匹配的路徑格式，如果是資料夾則在相對路徑後面加上 /，以便正確匹配以 / 結尾的目錄規則
    check_path = f"{relative_path}/" if is_directory else relative_path
    name = path.name # 取得目前路徑的名稱部分，用於匹配不包含路徑的規則

    # 遍歷所有的排除規則，對每個規則進行標準化處理（去除前後空白、忽略空行和註解行），然後根據規則的格式進行匹配
    for pattern in patterns:
        normalized = pattern.strip()
        
        # 忽略空行和以 # 開頭的註解行，還有以 ! 開頭的反向規則（這些規則表示不排除某些路徑，因此在這裡直接跳過）
        if not normalized or normalized.startswith("!"):
            continue

        # 如果規則以 / 開頭，表示這是一個相對於專案根目錄的路徑規則，因此在匹配時需要去掉開頭的 /，以便與相對路徑進行比較
        if normalized.startswith("/"):
            normalized = normalized[1:]

        # 如果規則以 / 結尾，表示這是一個目錄規則，匹配時需要確保當前路徑是資料夾並且相對路徑符合該目錄規則，或者相對路徑以該目錄規則開頭（表示在該目錄下的所有內容都被排除）
        if normalized.endswith("/"):
            directory_pattern = normalized.rstrip("/")
            if is_directory and _matches_path(relative_path, name, directory_pattern):
                return True
            if relative_path.startswith(f"{directory_pattern}/"):
                return True
            continue

        # 否則，這是一個普通的檔案或資料夾名稱規則，匹配時需要檢查當前路徑的名稱是否符合該規則，或者相對路徑是否符合該規則（這樣可以匹配專案根目錄下的檔案或資料夾）
        if _matches_path(check_path, name, normalized):
            return True

    return False

# 比對器，根據規則的格式（是否包含 /）來決定匹配的方式，如果規則包含 /，則直接使用 fnmatch 來匹配整個路徑；如果規則不包含 /，則同時匹配名稱和相對路徑，以確保能夠正確處理專案根目錄下的檔案和資料夾
def _matches_path(path_text: str, name: str, pattern: str) -> bool:
    if "/" in pattern:
        return fnmatch(path_text, pattern) or fnmatch(path_text, f"{pattern}/*")

    return fnmatch(name, pattern) or fnmatch(path_text, pattern) or fnmatch(path_text, f"*/{pattern}")
