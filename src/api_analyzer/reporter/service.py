from pathlib import Path

from api_analyzer.extractors.types import DetectedApiPattern, RoutePatternScanResult
from api_analyzer.metrics.types import ApiMetricsResult, FileApiMetric
from api_analyzer.relations.types import ApiRelationsResult
from api_analyzer.reporter.types import ApiSummaryReport
from api_analyzer.scanner.types import ApiScanResult


def write_api_summary_report(
    scan_result: ApiScanResult,
    extractor_result: RoutePatternScanResult,
    metrics_result: ApiMetricsResult,
    relations_result: ApiRelationsResult,
    output_path: Path | None = None,
) -> ApiSummaryReport:
    report_path = output_path
    if report_path is None:
        report_path = Path(scan_result.root_path) / "api-summary.md"

    content = render_api_summary_report(
        scan_result=scan_result,
        extractor_result=extractor_result,
        metrics_result=metrics_result,
        relations_result=relations_result,
    )
    report_path.write_text(content, encoding="utf-8")

    return ApiSummaryReport(
        output_path=str(report_path),
        content=content,
    )


def render_api_summary_report(
    scan_result: ApiScanResult,
    extractor_result: RoutePatternScanResult,
    metrics_result: ApiMetricsResult,
    relations_result: ApiRelationsResult,
) -> str:
    lines = [
        "# API Summary",
        "",
        "## Overview",
        "",
        f"- 專案路徑：{scan_result.root_path}",
        f"- 偵測到的 API 檔案數量：{scan_result.api_file_count}",
        f"- 偵測到的 endpoint 數量：{metrics_result.endpoint_count}",
        f"- 可能使用的後端框架：{_format_backend_frameworks(extractor_result.patterns)}",
        f"- API 主要集中位置：{_format_api_concentration(metrics_result, relations_result)}",
        "",
        "## API Stats",
        "",
        f"- GET：{metrics_result.method_metrics.get_count}",
        f"- POST：{metrics_result.method_metrics.post_count}",
        f"- PUT：{metrics_result.method_metrics.put_count}",
        f"- PATCH：{metrics_result.method_metrics.patch_count}",
        f"- DELETE：{metrics_result.method_metrics.delete_count}",
        "",
        "## Endpoint List",
        "",
        "| Method | Path | File |",
        "|---|---|---|",
    ]
    lines.extend(_render_endpoint_rows(extractor_result.patterns))
    lines.extend(
        [
            "",
            "## File Distribution",
            "",
            "| File | Endpoint Count | Lines |",
            "|---|---:|---:|",
        ]
    )
    lines.extend(_render_file_distribution_rows(metrics_result.file_api_counts))
    lines.extend(
        [
            "",
            "## Controller / Service Structure",
            "",
            f"- 偵測到的 controller：{len(relations_result.controller_files)}",
            f"- 偵測到的 service：{len(relations_result.service_files)}",
            f"- 可能缺乏 service 分層的 controller：{_format_missing_service_layer(relations_result)}",
            "",
            "## Risks",
            "",
        ]
    )
    lines.extend(_render_risks(metrics_result, relations_result))

    return "\n".join(lines) + "\n"


def _render_endpoint_rows(patterns: list[DetectedApiPattern]) -> list[str]:
    rows: list[str] = []

    for pattern in patterns:
        if pattern.path is None:
            continue

        method = pattern.method.upper() if pattern.method is not None else "-"
        rows.append(f"| {method} | {pattern.path} | {_to_report_path(pattern.file_path)} |")

    if not rows:
        return ["| - | - | - |"]

    return rows


def _render_file_distribution_rows(file_metrics: list[FileApiMetric]) -> list[str]:
    if not file_metrics:
        return ["| - | 0 | 0 |"]

    return [
        f"| {_to_report_path(file_metric.file_path)} | {file_metric.api_count} | {_count_file_lines(file_metric.file_path)} |"
        for file_metric in file_metrics
    ]


def _render_risks(metrics_result: ApiMetricsResult, relations_result: ApiRelationsResult) -> list[str]:
    return [
        f"- API 過度集中在單一檔案：{_format_yes_no(relations_result.api_concentration.is_concentrated)}",
        f"- controller 檔案過大：{_format_yes_no(bool(relations_result.large_controller_files))}",
        f"- route 與 business logic 混在一起：{_format_yes_no(bool(relations_result.missing_service_layer_files))}",
        f"- 缺乏明確 service layer：{_format_yes_no(bool(relations_result.missing_service_layer_files))}",
        f"- endpoint 命名不一致：{_format_endpoint_naming_risk(metrics_result.endpoint_count)}",
    ]


def _format_backend_frameworks(patterns: list[DetectedApiPattern]) -> str:
    frameworks = sorted(
        {
            pattern.framework
            for pattern in patterns
            if pattern.source_type == "backend_route"
        }
    )
    if not frameworks:
        return "未偵測到"
    return "、".join(frameworks)


def _format_api_concentration(
    metrics_result: ApiMetricsResult,
    relations_result: ApiRelationsResult,
) -> str:
    if relations_result.api_concentration.is_concentrated:
        concentration = relations_result.api_concentration
        return f"{_to_report_path(concentration.file_path)} ({concentration.api_count}/{concentration.total_backend_api_count})"

    if not metrics_result.file_api_counts:
        return "無"

    top_file = metrics_result.file_api_counts[0]
    return f"{_to_report_path(top_file.file_path)} ({top_file.api_count})"


def _format_missing_service_layer(relations_result: ApiRelationsResult) -> str:
    if relations_result.skipped:
        return "已跳過"
    if not relations_result.missing_service_layer_files:
        return "無"
    return "、".join(
        _to_report_path(relation.file_path)
        for relation in relations_result.missing_service_layer_files
    )


def _format_endpoint_naming_risk(endpoint_count: int) -> str:
    if endpoint_count == 0:
        return "無法判斷"
    return "待人工確認"


def _format_yes_no(value: bool) -> str:
    return "是" if value else "否"


def _count_file_lines(file_path: str) -> int:
    path = Path(file_path)
    try:
        return len(path.read_text(encoding="utf-8").splitlines())
    except OSError:
        return 0


def _to_report_path(file_path: str | None) -> str:
    if file_path is None:
        return "-"
    return file_path.replace("\\", "/")
