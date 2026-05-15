import argparse ## python內建 CLI參數解析器
from pathlib import Path ##將路徑轉換成Path物件 path('路徑')

from project_analyzer.app import run ## 匯入主要邏輯

## 入口函式，整個CLI從這邊開始執行
def main() -> None: ## None代表沒有任何回傳值
    ## 建立CLI解析器
    parser = argparse.ArgumentParser(description="Scan a project directory.")

    ## 定義CLI參數，這裡是必須提供的專案路徑
    parser.add_argument("project_path", type=Path, help="Path to the project directory.")
    args = parser.parse_args()

    run(args.project_path)

## 執行入口函式
if __name__ == "__main__":
    main()
