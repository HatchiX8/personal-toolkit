from dataclasses import dataclass


@dataclass(frozen=True)
class DetectedProjectFile:
    name: str
    exists: bool
    path: str | None


@dataclass(frozen=True)
class ReadmeAnalysisResult:
    root_path: str
    readme_exists: bool
    project_files: list[DetectedProjectFile]
    technologies: list[str]
