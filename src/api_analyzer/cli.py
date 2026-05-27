import argparse
from pathlib import Path

from api_analyzer.app import run
from api_analyzer.extractors import RoutePatternScanResult, scan_route_patterns
from api_analyzer.metrics import ApiMetricsResult, analyze_api_metrics
from api_analyzer.scanner import ApiScanResult


class ChineseArgumentParser(argparse.ArgumentParser):
    def format_help(self) -> str:
        help_text = super().format_help()
        return (
            help_text
            .replace("usage:", "用法：")
            .replace("positional arguments:", "必要參數：")
            .replace("options:", "選項：")
        )

    def format_usage(self) -> str:
        return super().format_usage().replace("usage:", "用法：")


def main() -> None:
    parser = ChineseArgumentParser(
        description="掃描專案資料夾並統計可能的 API 檔案。",
        usage="python api_analyzer.py [-h] 專案路徑",
        add_help=False,
    )
    parser.add_argument("-h", "--help", action="help", help="顯示說明並結束。")
    parser.add_argument("project_path", metavar="專案路徑", type=Path, help="要分析的專案資料夾路徑。")

    args = parser.parse_args()
    scan_result = run(args.project_path)
    _print_scan_summary(scan_result)

    route_pattern_result = scan_route_patterns(args.project_path)
    _print_route_pattern_summary(route_pattern_result)

    metrics_result = analyze_api_metrics(route_pattern_result)
    _print_metrics_summary(metrics_result)


def _print_scan_summary(result: ApiScanResult) -> None:
    print(f"專案路徑：{result.root_path}")
    print(f"掃描檔案數：{result.scanned_file_count}")
    print(f"可能的 API 檔案數：{result.api_file_count}")

    if not result.api_files:
        return

    print("可能的 API 檔案：")
    for api_file in result.api_files:
        print(f"- {api_file.path}")


def _print_route_pattern_summary(result: RoutePatternScanResult) -> None:
    print("Route Pattern 偵測：")
    print(f"掃描檔案數：{result.scanned_file_count}")
    print(f"偵測 pattern 數：{result.detected_pattern_count}")

    if not result.patterns:
        print("未偵測到 API route pattern。")
        return

    print("偵測到的 API pattern：")
    for pattern in result.patterns:
        method = pattern.method.upper() if pattern.method is not None else "-"
        path = pattern.path if pattern.path is not None else "-"
        line_number = pattern.line_number if pattern.line_number is not None else "-"
        print(
            f"- [{pattern.source_type}] {pattern.framework} {method} {path} "
            f"({pattern.file_path}:{line_number})"
        )


def _print_metrics_summary(result: ApiMetricsResult) -> None:
    print("API Metrics 分析：")
    print(f"endpoint 總數：{result.endpoint_count}")
    print(
        "HTTP method 統計："
        f" GET={result.method_metrics.get_count},"
        f" POST={result.method_metrics.post_count},"
        f" PUT={result.method_metrics.put_count},"
        f" PATCH={result.method_metrics.patch_count},"
        f" DELETE={result.method_metrics.delete_count}"
    )

    if result.file_api_counts:
        print("各檔案 API 數量：")
        for file_metric in result.file_api_counts:
            print(f"- {file_metric.api_count} {file_metric.file_path}")
    else:
        print("各檔案 API 數量：無")

    if result.excessive_api_files:
        print(f"API 數量過多的檔案（>{result.excessive_api_threshold}）：")
        for file_metric in result.excessive_api_files:
            print(f"- {file_metric.api_count} {file_metric.file_path}")
    else:
        print(f"API 數量過多的檔案（>{result.excessive_api_threshold}）：無")


if __name__ == "__main__":
    main()
