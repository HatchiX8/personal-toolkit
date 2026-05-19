from dataclasses import dataclass


@dataclass(frozen=True)
class ReportResult:
    path: str
    section_count: int
