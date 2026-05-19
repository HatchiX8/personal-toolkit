import os
from pathlib import Path

from project_analyzer.module_analyzer.rules import (
    ENTRY_FILE_NAMES,
    EXCLUDE_DIRECTORY_NAMES,
    LAYER_DIRECTORY_RULES,
    MODULE_DIRECTORY_NAMES,
)
from project_analyzer.module_analyzer.types import (
    DetectedEntryFile,
    DetectedModuleDirectory,
)


def detect_module_directories(root_path: Path) -> list[DetectedModuleDirectory]:
    detected_directory_paths: dict[str, Path] = {}

    for current_dir_text, dir_names, _file_names in os.walk(root_path):
        dir_names[:] = [
            dir_name
            for dir_name in dir_names
            if dir_name not in EXCLUDE_DIRECTORY_NAMES
        ]

        current_dir = Path(current_dir_text)
        for dir_name in dir_names:
            if dir_name not in MODULE_DIRECTORY_NAMES or dir_name in detected_directory_paths:
                continue

            detected_directory_paths[dir_name] = current_dir / dir_name

    detected_directories: list[DetectedModuleDirectory] = []
    for directory_name in MODULE_DIRECTORY_NAMES:
        directory_path = detected_directory_paths.get(directory_name)
        exists = directory_path is not None
        detected_directories.append(
            DetectedModuleDirectory(
                name=directory_name,
                exists=exists,
                path=str(directory_path) if directory_path is not None else None,
            )
        )

    return detected_directories


def detect_layers(module_directories: list[DetectedModuleDirectory]) -> list[str]:
    existing_directory_names = {
        module_directory.name
        for module_directory in module_directories
        if module_directory.exists
    }
    layers: list[str] = []

    for layer_name, directory_names in LAYER_DIRECTORY_RULES.items():
        if any(directory_name in existing_directory_names for directory_name in directory_names):
            layers.append(layer_name)

    return layers


def detect_entry_files(root_path: Path) -> list[DetectedEntryFile]:
    entry_files: list[DetectedEntryFile] = []

    for current_dir_text, dir_names, file_names in os.walk(root_path):
        dir_names[:] = [
            dir_name
            for dir_name in dir_names
            if dir_name not in EXCLUDE_DIRECTORY_NAMES
        ]

        current_dir = Path(current_dir_text)
        for file_name in file_names:
            if file_name not in ENTRY_FILE_NAMES:
                continue

            file_path = current_dir / file_name
            entry_files.append(
                DetectedEntryFile(
                    name=file_name,
                    path=str(file_path),
                )
            )

    return sorted(entry_files, key=lambda entry_file: entry_file.path)
