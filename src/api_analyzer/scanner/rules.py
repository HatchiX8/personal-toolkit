# API 掃描器的目錄排除規則，先避開常見依賴、版本控制與建置產物。
EXCLUDE_DIRECTORY_NAMES = {
    ".git",
    "build",
    "dist",
    "node_modules",
    "__pycache__",
}

# 第一版先用檔名特徵做保守偵測，避免解析不同框架語法造成過度假設。
API_FILE_NAME_KEYWORDS = {
    "api",
    "app",
    "controller",
    "controllers",
    "route",
    "routes",
    "server",
}

API_DIRECTORY_NAMES = {
    "api",
    "apis",
}

API_FILE_EXTENSIONS = {
    ".cs",
    ".go",
    ".java",
    ".js",
    ".ts",
    ".jsx",
    ".php",
    ".py",
    ".rb",
    ".ts",
    ".tsx",
}
