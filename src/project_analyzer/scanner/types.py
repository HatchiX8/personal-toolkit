from dataclasses import dataclass


@dataclass(frozen=True)
class ScanResult:
    root_path: str
    file_count: int
    directory_count: int
    extension_counts: dict[str, int]
    exclude_source: str
