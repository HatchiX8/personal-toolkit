from dataclasses import dataclass


@dataclass(frozen=True)
class DetectedConfigFile:
    name: str
    exists: bool
    path: str | None


@dataclass(frozen=True)
class ConfigAnalysisResult:
    root_path: str
    config_files: list[DetectedConfigFile]
    technologies: list[str]
