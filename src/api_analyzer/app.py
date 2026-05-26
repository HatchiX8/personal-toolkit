from pathlib import Path

from api_analyzer.scanner import ApiScanResult, scan_api_files


def run(project_path: Path) -> ApiScanResult:
    return scan_api_files(project_path)
