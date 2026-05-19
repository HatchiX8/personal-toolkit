# 圖片與常見二進位資源不納入文字行數統計
IMAGE_EXTENSIONS = {
    ".avif",
    ".bmp",
    ".gif",
    ".ico",
    ".jpeg",
    ".jpg",
    ".png",
    ".psd",
    ".svg",
    ".tif",
    ".tiff",
    ".webp",
}

BINARY_EXTENSIONS = {
    ".7z",
    ".dll",
    ".dmg",
    ".exe",
    ".gz",
    ".jar",
    ".pdf",
    ".pyc",
    ".rar",
    ".sqlite",
    ".tar",
    ".zip",
}

LOCK_FILE_NAMES = {
    "Cargo.lock",
    "Gemfile.lock",
    "Pipfile.lock",
    "composer.lock",
    "package-lock.json",
    "pnpm-lock.yaml",
    "poetry.lock",
    "yarn.lock",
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
    "agents",
    "build",
    "dist",
    "env",
    "node_modules",
    "venv",
}

LARGE_FILE_SIZE_BYTES = 100 * 1024
