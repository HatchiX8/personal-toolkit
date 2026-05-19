from pathlib import Path

from project_analyzer.config.types import ConfigAnalysisResult
from project_analyzer.module_analyzer.types import (
    DetectedEntryFile,
    DetectedModuleDirectory,
    ModuleAnalysisResult,
)
from project_analyzer.readme.types import ReadmeAnalysisResult
from project_analyzer.reporter.types import ReportResult
from project_analyzer.scanner.types import ScanResult
from project_analyzer.stats.types import FileTypeLineCount, LargeFile, StatsAnalysisResult


REPORT_FILE_NAME = "architecture-summary.md"


def write_architecture_summary(
    project_path: Path,
    scan_result: ScanResult,
    readme_result: ReadmeAnalysisResult,
    config_result: ConfigAnalysisResult,
    stats_result: StatsAnalysisResult,
    module_result: ModuleAnalysisResult,
) -> ReportResult:
    root_path = project_path.expanduser().resolve()

    if not root_path.exists():
        raise FileNotFoundError(f"Project path does not exist: {root_path}")
    if not root_path.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {root_path}")

    report_path = root_path / REPORT_FILE_NAME
    report_content = build_architecture_summary(
        scan_result=scan_result,
        readme_result=readme_result,
        config_result=config_result,
        stats_result=stats_result,
        module_result=module_result,
    )
    report_path.write_text(report_content, encoding="utf-8")

    return ReportResult(
        path=str(report_path),
        section_count=4,
    )


def build_architecture_summary(
    scan_result: ScanResult,
    readme_result: ReadmeAnalysisResult,
    config_result: ConfigAnalysisResult,
    stats_result: StatsAnalysisResult,
    module_result: ModuleAnalysisResult,
) -> str:
    lines: list[str] = [
        "# Architecture Summary",
        "",
        "## Overview",
        "",
        f"- Project path: `{scan_result.root_path}`",
        f"- README.md: {_format_status(readme_result.readme_exists)}",
        f"- Possible technologies: {_format_text_list(config_result.technologies)}",
        f"- Possible layers: {_format_text_list(module_result.layers)}",
        "",
        "## File Stats",
        "",
        f"- Files: {scan_result.file_count}",
        f"- Directories: {scan_result.directory_count}",
        f"- Exclude source: `{scan_result.exclude_source}`",
        f"- Skipped files: {stats_result.skipped_file_count}",
        "",
        "### Extensions",
        "",
    ]

    lines.extend(_format_key_value_items(scan_result.extension_counts, empty_text="- (none)"))
    lines.extend(["", "### Line Counts", ""])
    lines.extend(_format_line_counts(stats_result.line_counts))
    lines.extend(["", "### Large Files", ""])
    lines.extend(_format_large_files(stats_result.large_files))
    lines.extend(["", "## Modules", "", "### Module Directories", ""])
    lines.extend(_format_module_directories(module_result.module_directories))
    lines.extend(["", "### Entry Files", ""])
    lines.extend(_format_entry_files(module_result.entry_files))
    lines.extend(["", "## Risks", ""])
    lines.extend(_detect_risks(readme_result, config_result, stats_result, module_result))

    return "\n".join(lines) + "\n"


def _format_status(exists: bool) -> str:
    return "found" if exists else "missing"


def _format_text_list(values: list[str]) -> str:
    if not values:
        return "(unknown)"

    return ", ".join(values)


def _format_key_value_items(items: dict[str, int], empty_text: str) -> list[str]:
    if not items:
        return [empty_text]

    return [f"- `{key}`: {value}" for key, value in items.items()]


def _format_line_counts(line_counts: list[FileTypeLineCount]) -> list[str]:
    if not line_counts:
        return ["- (none)"]

    return [
        f"- `{line_count.file_type}`: {line_count.line_count} lines / {line_count.file_count} files"
        for line_count in line_counts
    ]


def _format_large_files(large_files: list[LargeFile]) -> list[str]:
    if not large_files:
        return ["- (none)"]

    return [
        f"- `{large_file.path}`: {large_file.size_bytes} bytes"
        for large_file in large_files
    ]


def _format_module_directories(
    module_directories: list[DetectedModuleDirectory],
) -> list[str]:
    if not module_directories:
        return ["- (none)"]

    lines: list[str] = []
    for module_directory in module_directories:
        status = _format_status(module_directory.exists)
        if module_directory.path is None:
            lines.append(f"- `{module_directory.name}`: {status}")
        else:
            lines.append(f"- `{module_directory.name}`: {status} (`{module_directory.path}`)")

    return lines


def _format_entry_files(entry_files: list[DetectedEntryFile]) -> list[str]:
    if not entry_files:
        return ["- (none)"]

    return [
        f"- `{entry_file.name}`: `{entry_file.path}`"
        for entry_file in entry_files
    ]


def _detect_risks(
    readme_result: ReadmeAnalysisResult,
    config_result: ConfigAnalysisResult,
    stats_result: StatsAnalysisResult,
    module_result: ModuleAnalysisResult,
) -> list[str]:
    risks: list[str] = []

    if not readme_result.readme_exists:
        risks.append("- README.md is missing, project onboarding context may be weak.")
    if not config_result.technologies:
        risks.append("- No known config files were found, technology stack is unclear.")
    if not module_result.layers:
        risks.append("- No common module layers were detected, project structure may need manual review.")
    if not module_result.entry_files:
        risks.append("- No common entry files were detected, runtime entry point is unclear.")
    if stats_result.large_files:
        risks.append("- Large files were detected, repository size or generated artifacts may need review.")
    if stats_result.skipped_file_count > 0:
        risks.append("- Some files were skipped because they are lock files, binary files, or unsupported text.")

    if not risks:
        return ["- No obvious risks detected from the current static analysis."]

    return risks
