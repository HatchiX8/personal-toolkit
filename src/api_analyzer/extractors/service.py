import os
from pathlib import Path

from api_analyzer.extractors.detectors import detect_api_patterns_in_text
from api_analyzer.extractors.rules import (
    ROUTE_PATTERN_EXCLUDE_DIRECTORY_NAMES,
    ROUTE_PATTERN_FILE_EXTENSIONS,
)
from api_analyzer.extractors.types import DetectedApiPattern, RoutePatternScanResult


def scan_route_patterns(project_path: Path) -> RoutePatternScanResult:
    root_path = project_path.expanduser().resolve()

    if not root_path.exists():
        raise FileNotFoundError(f"專案路徑不存在：{root_path}")
    if not root_path.is_dir():
        raise NotADirectoryError(f"專案路徑不是資料夾：{root_path}")

    scanned_file_count = 0
    patterns: list[DetectedApiPattern] = []

    for current_dir_text, dir_names, file_names in os.walk(root_path):
        dir_names[:] = [
            dir_name
            for dir_name in dir_names
            if dir_name not in ROUTE_PATTERN_EXCLUDE_DIRECTORY_NAMES
        ]

        current_dir = Path(current_dir_text)
        for file_name in file_names:
            file_path = current_dir / file_name
            if file_path.suffix.lower() not in ROUTE_PATTERN_FILE_EXTENSIONS:
                continue

            scanned_file_count += 1
            content = file_path.read_text(encoding="utf-8")
            patterns.extend(detect_api_patterns_in_text(content, file_path))

    return RoutePatternScanResult(
        root_path=str(root_path),
        scanned_file_count=scanned_file_count,
        detected_pattern_count=len(patterns),
        patterns=sorted(
            patterns,
            key=lambda pattern: (
                pattern.file_path,
                pattern.line_number if pattern.line_number is not None else 0,
                pattern.source_type,
                pattern.framework,
            ),
        ),
    )
