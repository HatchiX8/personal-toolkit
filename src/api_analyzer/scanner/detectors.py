from pathlib import Path

from api_analyzer.scanner.rules import API_FILE_EXTENSIONS, API_FILE_NAME_KEYWORDS


def is_api_related_file(file_path: Path) -> bool:
    if file_path.suffix.lower() not in API_FILE_EXTENSIONS:
        return False

    file_stem = file_path.stem.lower()
    return any(keyword in file_stem for keyword in API_FILE_NAME_KEYWORDS)
