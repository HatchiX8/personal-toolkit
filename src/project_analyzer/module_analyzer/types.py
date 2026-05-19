from dataclasses import dataclass


@dataclass(frozen=True)
class DetectedModuleDirectory:
    name: str
    exists: bool
    path: str | None


@dataclass(frozen=True)
class DetectedEntryFile:
    name: str
    path: str


@dataclass(frozen=True)
class ModuleAnalysisResult:
    root_path: str
    module_directories: list[DetectedModuleDirectory]
    layers: list[str]
    entry_files: list[DetectedEntryFile]
