import os
from pathlib import Path

from api_analyzer.extractors.types import DetectedApiPattern, RoutePatternScanResult
from api_analyzer.relations.detectors import (
    find_referenced_services,
    has_service_reference,
    is_service_file,
)
from api_analyzer.relations.rules import (
    LARGE_CONTROLLER_API_COUNT_THRESHOLD,
    RELATION_EXCLUDE_DIRECTORY_NAMES,
    RELATION_FILE_EXTENSIONS,
)
from api_analyzer.relations.types import (
    ApiConcentrationResult,
    ApiRelationsResult,
    ControllerFileRelation,
)


def analyze_api_relations(
    extractor_result: RoutePatternScanResult,
    large_controller_threshold: int = LARGE_CONTROLLER_API_COUNT_THRESHOLD,
) -> ApiRelationsResult:
    backend_patterns = [
        pattern
        for pattern in extractor_result.patterns
        if pattern.source_type == "backend_route"
    ]

    if not backend_patterns:
        return _build_skipped_result(
            skip_reason="未偵測到後端 API route，relations 分析已跳過。",
            large_controller_threshold=large_controller_threshold,
        )

    root_path = Path(extractor_result.root_path)
    backend_file_counts = _build_file_api_counts(backend_patterns)
    controller_files = _detect_controller_files(backend_file_counts)
    service_files = _scan_service_files(root_path)
    controller_relations = _build_controller_relations(
        controller_files=controller_files,
        service_files=service_files,
        file_api_counts=backend_file_counts,
    )

    return ApiRelationsResult(
        skipped=False,
        skip_reason=None,
        controller_files=[str(file_path) for file_path in controller_files],
        service_files=[str(file_path) for file_path in service_files],
        controller_relations=controller_relations,
        large_controller_files=[
            relation
            for relation in controller_relations
            if relation.api_count > large_controller_threshold
        ],
        missing_service_layer_files=[
            relation
            for relation in controller_relations
            if not relation.references_service
        ],
        api_concentration=_build_api_concentration(backend_file_counts),
        large_controller_threshold=large_controller_threshold,
    )


def _build_skipped_result(skip_reason: str, large_controller_threshold: int) -> ApiRelationsResult:
    return ApiRelationsResult(
        skipped=True,
        skip_reason=skip_reason,
        controller_files=[],
        service_files=[],
        controller_relations=[],
        large_controller_files=[],
        missing_service_layer_files=[],
        api_concentration=ApiConcentrationResult(
            is_concentrated=False,
            file_path=None,
            api_count=0,
            total_backend_api_count=0,
        ),
        large_controller_threshold=large_controller_threshold,
    )


def _build_file_api_counts(patterns: list[DetectedApiPattern]) -> dict[str, int]:
    file_counts: dict[str, int] = {}

    for pattern in patterns:
        file_counts[pattern.file_path] = file_counts.get(pattern.file_path, 0) + 1

    return file_counts


def _detect_controller_files(file_api_counts: dict[str, int]) -> list[Path]:
    return sorted(Path(file_path) for file_path in file_api_counts)


def _scan_service_files(root_path: Path) -> list[Path]:
    service_files: list[Path] = []

    for current_dir_text, dir_names, file_names in os.walk(root_path):
        dir_names[:] = [
            dir_name
            for dir_name in dir_names
            if dir_name not in RELATION_EXCLUDE_DIRECTORY_NAMES
        ]

        current_dir = Path(current_dir_text)
        for file_name in file_names:
            file_path = current_dir / file_name
            if file_path.suffix.lower() not in RELATION_FILE_EXTENSIONS:
                continue
            if not is_service_file(file_path):
                continue

            service_files.append(file_path)

    return sorted(service_files)


def _build_controller_relations(
    controller_files: list[Path],
    service_files: list[Path],
    file_api_counts: dict[str, int],
) -> list[ControllerFileRelation]:
    relations: list[ControllerFileRelation] = []

    for controller_file in controller_files:
        controller_content = _read_text_or_empty(controller_file)
        referenced_service_files = find_referenced_services(controller_content, service_files)
        relations.append(
            ControllerFileRelation(
                file_path=str(controller_file),
                api_count=file_api_counts.get(str(controller_file), 0),
                references_service=has_service_reference(controller_content, service_files),
                referenced_service_files=referenced_service_files,
            )
        )

    return sorted(relations, key=lambda relation: (-relation.api_count, relation.file_path))


def _read_text_or_empty(file_path: Path) -> str:
    try:
        return file_path.read_text(encoding="utf-8")
    except OSError:
        return ""


def _build_api_concentration(file_api_counts: dict[str, int]) -> ApiConcentrationResult:
    total_backend_api_count = sum(file_api_counts.values())

    if not file_api_counts:
        return ApiConcentrationResult(
            is_concentrated=False,
            file_path=None,
            api_count=0,
            total_backend_api_count=0,
        )

    top_file_path, top_api_count = max(
        file_api_counts.items(),
        key=lambda item: (item[1], item[0]),
    )

    return ApiConcentrationResult(
        is_concentrated=total_backend_api_count > 1 and top_api_count == total_backend_api_count,
        file_path=top_file_path,
        api_count=top_api_count,
        total_backend_api_count=total_backend_api_count,
    )
