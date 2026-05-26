from dataclasses import dataclass


@dataclass(frozen=True)
class DetectedApiFile:
    name: str
    path: str


@dataclass(frozen=True)
class ApiScanResult:
    root_path: str
    scanned_file_count: int
    api_file_count: int
    api_files: list[DetectedApiFile]
