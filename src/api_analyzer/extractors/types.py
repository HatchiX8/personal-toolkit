from dataclasses import dataclass


@dataclass(frozen=True)
class DetectedApiPattern:
    source_type: str  # frontend_call | mock_definition | backend_route
    framework: str  # axios | fetch | express | fastapi | flask | aspnet
    method: str | None
    path: str | None
    file_path: str
    line_number: int | None = None


@dataclass(frozen=True)
class RoutePatternScanResult:
    root_path: str
    scanned_file_count: int
    detected_pattern_count: int
    patterns: list[DetectedApiPattern]
