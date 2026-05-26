import os
from pathlib import Path

from api_analyzer.scanner.detectors import is_api_related_file
from api_analyzer.scanner.rules import EXCLUDE_DIRECTORY_NAMES
from api_analyzer.scanner.types import ApiScanResult, DetectedApiFile


def scan_api_files(project_path: Path) -> ApiScanResult:
    root_path = project_path.expanduser().resolve()

    if not root_path.exists():
        raise FileNotFoundError(f"專案路徑不存在：{root_path}")
    if not root_path.is_dir():
        raise NotADirectoryError(f"專案路徑不是資料夾：{root_path}")

    scanned_file_count = 0
    api_files: list[DetectedApiFile] = []

    for current_dir_text, dir_names, file_names in os.walk(root_path):
        dir_names[:] = [
            dir_name
            for dir_name in dir_names
            if dir_name not in EXCLUDE_DIRECTORY_NAMES
        ]

        current_dir = Path(current_dir_text)
        for file_name in file_names:
            file_path = current_dir / file_name
            scanned_file_count += 1

            if not is_api_related_file(file_path):
                continue

            api_files.append(
                DetectedApiFile(
                    name=file_name,
                    path=str(file_path),
                )
            )

    return ApiScanResult(
        root_path=str(root_path),
        scanned_file_count=scanned_file_count,
        api_file_count=len(api_files),
        api_files=sorted(api_files, key=lambda api_file: api_file.path),
    )
