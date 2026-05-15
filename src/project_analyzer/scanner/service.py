import os
from fnmatch import fnmatch
from pathlib import Path

from project_analyzer.scanner.rules import DEFAULT_EXCLUDE_PATTERNS
from project_analyzer.scanner.types import ScanResult


def scan_project(project_path: Path) -> ScanResult:
    root_path = project_path.expanduser().resolve()
    if not root_path.exists():
        raise FileNotFoundError(f"Project path does not exist: {root_path}")
    if not root_path.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {root_path}")

    exclude_patterns, exclude_source = _load_exclude_patterns(root_path)
    file_count = 0
    directory_count = 0
    extension_counts: dict[str, int] = {}

    for current_dir_text, dir_names, file_names in os.walk(root_path):
        current_dir = Path(current_dir_text)
        dir_names[:] = [
            dir_name
            for dir_name in dir_names
            if not _is_excluded(current_dir / dir_name, root_path, exclude_patterns, True)
        ]

        for dir_name in dir_names:
            if current_dir / dir_name != root_path:
                directory_count += 1

        for file_name in file_names:
            file_path = current_dir / file_name
            if _is_excluded(file_path, root_path, exclude_patterns, False):
                continue

            file_count += 1
            extension = file_path.suffix.lower() or "[no extension]"
            extension_counts[extension] = extension_counts.get(extension, 0) + 1

    return ScanResult(
        root_path=str(root_path),
        file_count=file_count,
        directory_count=directory_count,
        extension_counts=dict(sorted(extension_counts.items())),
        exclude_source=exclude_source,
    )


def _load_exclude_patterns(root_path: Path) -> tuple[list[str], str]:
    gitignore_path = root_path / ".gitignore"
    if not gitignore_path.exists():
        return DEFAULT_EXCLUDE_PATTERNS, "default"

    patterns = list(DEFAULT_EXCLUDE_PATTERNS)
    for line in gitignore_path.read_text(encoding="utf-8").splitlines():
        pattern = line.strip()
        if not pattern or pattern.startswith("#"):
            continue
        if pattern not in patterns:
            patterns.append(pattern)

    return patterns, ".gitignore"


def _is_excluded(
    path: Path,
    root_path: Path,
    patterns: list[str],
    is_directory: bool,
) -> bool:
    relative_path = path.relative_to(root_path).as_posix()
    check_path = f"{relative_path}/" if is_directory else relative_path
    name = path.name

    for pattern in patterns:
        normalized = pattern.strip()
        if not normalized or normalized.startswith("!"):
            continue

        if normalized.startswith("/"):
            normalized = normalized[1:]

        if normalized.endswith("/"):
            directory_pattern = normalized.rstrip("/")
            if is_directory and _matches_path(relative_path, name, directory_pattern):
                return True
            if relative_path.startswith(f"{directory_pattern}/"):
                return True
            continue

        if _matches_path(check_path, name, normalized):
            return True

    return False


def _matches_path(path_text: str, name: str, pattern: str) -> bool:
    if "/" in pattern:
        return fnmatch(path_text, pattern) or fnmatch(path_text, f"{pattern}/*")

    return fnmatch(name, pattern) or fnmatch(path_text, pattern) or fnmatch(path_text, f"*/{pattern}")
