# 常見專案分層資料夾名稱
MODULE_DIRECTORY_NAMES = [
    "src",
    "app",
    "pages",
    "components",
    "routes",
    "services",
    "models",
]

# 資料夾對應的初步分層判斷
LAYER_DIRECTORY_RULES = {
    "Source root": ["src"],
    "Application layer": ["app"],
    "Page layer": ["pages"],
    "UI component layer": ["components"],
    "Routing layer": ["routes"],
    "Service layer": ["services"],
    "Data model layer": ["models"],
}

# 常見入口檔案名稱，先做保守偵測，不解析 framework 設定。
ENTRY_FILE_NAMES = {
    "__main__.py",
    "app.py",
    "asgi.py",
    "cli.py",
    "index.js",
    "index.ts",
    "main.js",
    "main.py",
    "main.ts",
    "manage.py",
    "server.js",
    "server.ts",
    "wsgi.py",
}

EXCLUDE_DIRECTORY_NAMES = {
    ".git",
    ".hg",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".svn",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "env",
    "node_modules",
    "venv",
}
