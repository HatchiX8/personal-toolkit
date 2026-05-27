from dataclasses import dataclass


@dataclass(frozen=True)
class ApiSummaryReport:
    output_path: str
    content: str
