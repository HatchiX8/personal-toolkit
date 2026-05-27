from pathlib import Path

from api_analyzer.relations.rules import CONTROLLER_FILE_KEYWORDS, SERVICE_FILE_KEYWORDS


def is_controller_file(file_path: Path) -> bool:
    path_parts = {part.lower() for part in file_path.parts}
    file_stem = file_path.stem.lower()

    return (
        any(keyword in file_stem for keyword in CONTROLLER_FILE_KEYWORDS)
        or any(part in CONTROLLER_FILE_KEYWORDS for part in path_parts)
    )


def is_service_file(file_path: Path) -> bool:
    path_parts = {part.lower() for part in file_path.parts}
    file_stem = file_path.stem.lower()

    return (
        any(keyword in file_stem for keyword in SERVICE_FILE_KEYWORDS)
        or any(part in SERVICE_FILE_KEYWORDS for part in path_parts)
    )


def find_referenced_services(controller_content: str, service_files: list[Path]) -> list[str]:
    normalized_content = controller_content.lower()
    referenced_services: list[str] = []

    for service_file in service_files:
        service_stem = service_file.stem.lower()
        if service_stem in normalized_content:
            referenced_services.append(str(service_file))

    return sorted(set(referenced_services))


def has_service_reference(controller_content: str, service_files: list[Path]) -> bool:
    if find_referenced_services(controller_content, service_files):
        return True
    return "service" in controller_content.lower()
