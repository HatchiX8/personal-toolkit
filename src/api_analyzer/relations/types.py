from dataclasses import dataclass


@dataclass(frozen=True)
class ControllerFileRelation:
    file_path: str
    api_count: int
    references_service: bool
    referenced_service_files: list[str]


@dataclass(frozen=True)
class ApiConcentrationResult:
    is_concentrated: bool
    file_path: str | None
    api_count: int
    total_backend_api_count: int


@dataclass(frozen=True)
class ApiRelationsResult:
    skipped: bool
    skip_reason: str | None
    controller_files: list[str]
    service_files: list[str]
    controller_relations: list[ControllerFileRelation]
    large_controller_files: list[ControllerFileRelation]
    missing_service_layer_files: list[ControllerFileRelation]
    api_concentration: ApiConcentrationResult
    large_controller_threshold: int
