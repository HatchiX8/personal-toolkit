from dataclasses import dataclass


@dataclass(frozen=True)
class FileTypeLineCount:
    file_type: str
    file_count: int
    line_count: int


@dataclass(frozen=True)
class LargeFile:
    path: str
    size_bytes: int


@dataclass(frozen=True)
class ConfigAnalysisResult:
    root_path: str
    line_counts: list[FileTypeLineCount]
    large_files: list[LargeFile]
    skipped_file_count: int
