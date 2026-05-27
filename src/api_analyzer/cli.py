import argparse
from pathlib import Path

from api_analyzer.app import run
from api_analyzer.extractors import scan_route_patterns
from api_analyzer.metrics import analyze_api_metrics
from api_analyzer.relations import analyze_api_relations
from api_analyzer.reporter import write_api_summary_report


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
    route_pattern_result = scan_route_patterns(args.project_path)
    metrics_result = analyze_api_metrics(route_pattern_result)
    relations_result = analyze_api_relations(route_pattern_result)
    report = write_api_summary_report(
        scan_result=scan_result,
        extractor_result=route_pattern_result,
        metrics_result=metrics_result,
        relations_result=relations_result,
    )
    print(f"API Summary 報告：{report.output_path}")


if __name__ == "__main__":
    main()
