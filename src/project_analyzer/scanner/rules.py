# 掃描檔案的過濾規則，會排除下列檔案或資料夾

# 目前MVP版本先暫定這版，未來如需其它像.NET / Docker / Java等相關的專案，可以再增加對應的規則
DEFAULT_EXCLUDE_PATTERNS = [
    ".git/",
    ".hg/",
    ".svn/",
    ".venv/",
    "venv/",
    "env/",
    "node_modules/",
    "dist/",
    "build/",
    "__pycache__/",
    ".pytest_cache/",
    ".mypy_cache/",
    ".ruff_cache/",
    ".idea/",
    ".vscode/",
]
