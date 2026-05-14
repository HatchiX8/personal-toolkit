# Architecture Rules

- 優先延伸既有模組，而非建立新模組
- 不得新增 generic helper module
- 不得新增 catch-all utils.py

## Project Structure

src/project_analyzer/
├── `__init__.py`
├── cli.py
├── app.py
├── scanner/
├── readme/
├── config/
├── stats/
├── module_analyzer/
├── reporter/
└── shared/

---

## Module File Responsibilities

### `__init__.py`

- 模組入口
- 控制對外 export
- 類似 Node.js 的 index.ts

### `service.py`

- 該模組主要 workflow
- 外部優先透過 service 呼叫模組功能

### `rules.py`

- 規則、allowlist、blocklist、constants

### `parser.py`

- 將 raw text / file content 解析成 structured data

### `detectors.py`

- 偵測 framework、config、feature existence

### `types.py`

- dataclass、TypedDict、Enum
- 不放 business logic

### `filters.py`

- 過濾邏輯
- 不放統計邏輯

## File Creation Rules

- 若新增資料夾或模組，需符合既有 Project Structure 命名風格
- 新增檔案前，優先評估是否能延伸既有模組
- 不得因最佳實踐主動拆分過小檔案
- 不得建立未被使用的抽象層
- 僅在責任明確增加時建立新檔案

## Shared Rules

- shared/ 僅放跨模組共用內容
- shared/ 不得放 feature-specific logic
