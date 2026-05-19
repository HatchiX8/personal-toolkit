# README 分析模組會檢查的專案根目錄檔案
README_FILE_NAME = "README.md"

PROJECT_FILE_NAMES = [
    README_FILE_NAME,
    "package.json",
    "requirements.txt",
    "pyproject.toml",
    "Dockerfile",
    "docker-compose.yml",
]

# 依照常見設定檔推測可能的技術棧；這裡只做保守推測，不解析細部依賴。
TECHNOLOGY_FILE_RULES = {
    "Node.js / JavaScript": ["package.json"],
    "Python": ["requirements.txt", "pyproject.toml"],
    "Docker": ["Dockerfile"],
    "Docker Compose": ["docker-compose.yml"],
}
