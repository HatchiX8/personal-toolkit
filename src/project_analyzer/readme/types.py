from dataclasses import dataclass


@dataclass(frozen=True)
class ReadmeAnalysisResult:
    root_path: str
    readme_exists: bool
    readme_path: str | None
