<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue.svg" alt="Version" />
  <img src="https://img.shields.io/badge/python-3.10%2B-brightgreen.svg" alt="Python" />
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License" />
  <img src="https://img.shields.io/badge/OSV-integrated-orange.svg" alt="OSV" />
  <img src="https://img.shields.io/badge/SARIF-CI%2FCD-purple.svg" alt="SARIF" />
</p>

<h1 align="center">🔍 dep-scope</h1>

<p align="center">
  <strong>轻量级 Python 依赖健康度诊断 CLI 引擎</strong><br/>
  一站式依赖健康诊断 — 安全检查 · 健康评分 · 许可证审计 · 冲突检测 · 可视化
</p>

<p align="center">
  <a href="https://github.com/gitstq/dep-scope">GitHub</a> ·
  <a href="https://github.com/gitstq/dep-scope/issues">问题反馈</a> ·
  <a href="https://github.com/gitstq/dep-scope/releases">更新日志</a>
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> ·
  <a href="#繁體中文">繁體中文</a> ·
  <a href="#english">English</a>
</p>

---

<a id="简体中文"></a>

## 🎉 项目介绍

`dep-scope` 是一款专为 Python 项目打造的**轻量级依赖健康度诊断工具**。它能够自动解析项目中多种格式的依赖文件，从 PyPI 获取元数据，通过 OSV API 检查已知漏洞，并基于多维度指标为每个依赖计算综合健康度评分。

只需一条命令，即可全面掌握项目依赖的安全状况、许可证合规性、维护活跃度以及潜在冲突风险。

**核心定位：** 零配置、开箱即用、一站式依赖健康诊断。

---

## ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 📄 **多格式解析** | 支持 `requirements.txt`、`pyproject.toml`、`setup.py`、`setup.cfg`、`Pipfile`、`poetry.lock`、`uv.lock` 等 6+ 种依赖文件格式，自动检测并解析 |
| 🛡️ **漏洞检查** | 集成 [OSV API](https://osv.dev/)，实时检查依赖中的已知 CVE 漏洞，支持 Critical / High / Medium / Low 分级 |
| 📜 **许可证审计** | 基于 SPDX 标准自动识别许可证类型，区分宽松许可（MIT / Apache）、弱 Copyleft（LGPL / MPL）和强 Copyleft（GPL / AGPL） |
| 🏥 **健康度评分** | 综合新鲜度（20%）、安全性（30%）、流行度（15%）、维护度（20%）、许可证（15%）五大维度，输出 A-F 等级评分 |
| 🌳 **依赖树构建** | 自动解析传递依赖，构建完整依赖树，检测循环依赖和钻石依赖冲突 |
| 📊 **SARIF 报告** | 原生输出 SARIF 格式报告，无缝对接 GitHub Code Scanning、Azure DevOps 等 CI/CD 平台 |
| 📋 **JSON 报告** | 导出结构化 JSON 报告，便于后续处理和集成 |
| 📡 **离线模式** | 支持 `--offline` 模式，仅解析本地文件，无需网络连接 |
| ⚡ **零配置** | 无需任何配置文件，自动检测项目依赖文件，开箱即用 |

---

## 🚀 快速开始

### 环境要求

- Python 3.10 或更高版本

### 安装

```bash
pip install dep-scope
```

### 一键扫描

在你的项目目录下运行：

```bash
dep-scope scan .
```

输出示例：

```
🔍 dep-scope v1.0.0
Lightweight Python Dependency Health Diagnosis Engine

🔍 Scanning dependencies in: /path/to/your/project
  🔄 Scanning [██████████████████████████████] 100% (12/12) requests

📊 Project Health Summary
  📁 Directory:        /path/to/your/project
  📦 Total Deps:       12 (8 direct)
  🏥 Avg Health Score: 82.5/100 (B)
  ⚠️  Issues:           1 critical | 3 high | 7 total

📦 Dependency Health Report

  [D] requests (latest: 2.31.0)
       ████████████████░░░░ 65/100
       📜 License: Apache-2.0
       🛡️  Vulns:   CVE-2024-1234

  [A] flask (latest: 3.0.0)
       ██████████████████████ 95/100
       📜 License: BSD-3-Clause
```

---

## 📖 详细使用指南

### `scan` — 全面健康扫描

`scan` 是最核心的命令，会对项目依赖进行全面健康诊断。

```bash
# 扫描当前目录
dep-scope scan .

# 扫描指定目录
dep-scope scan ./my-project

# 显示详细信息（包括所有问题）
dep-scope scan . -v

# 跳过漏洞检查（加快速度）
dep-scope scan . --no-vuln

# 离线模式（仅解析本地文件）
dep-scope scan . --offline

# 设置最大依赖树深度
dep-scope scan . --max-depth 5

# 导出为 JSON 报告
dep-scope scan . --export json -o report.json

# 导出为 SARIF 报告（用于 CI/CD）
dep-scope scan . --export sarif -o report.sarif

# 仅显示健康评分低于阈值的依赖
dep-scope scan . --min-score 60

# 仅显示指定严重级别及以上的问题
dep-scope scan . --severity high
```

### `tree` — 依赖树可视化

查看项目的依赖关系树，检测冲突。

```bash
# 以 ASCII 树形结构展示
dep-scope tree .

# 设置最大深度
dep-scope tree . --max-depth 4

# 导出为 Graphviz DOT 格式
dep-scope tree . --format dot -o deps.dot
```

输出示例：

```
.
├── flask
│   ├── werkzeug
│   ├── jinja2
│   └── click
├── requests
│   ├── urllib3
│   └── certifi
└── numpy
    └── (no transitive deps)

⚠️  Conflicts detected:
  • Diamond dependency: werkzeug is required by flask, pytest-flask
```

### `check` — 快速健康检查

专为 CI/CD 场景设计的快速检查命令，通过退出码反映检查结果。

```bash
# 快速检查（发现 critical/high 问题则退出码为 1）
dep-scope check .

# 离线快速检查
dep-scope check . --offline
```

输出示例：

```
PASS: No critical or high issues. Avg health: 85.3
```

### GitHub Actions 集成示例

```yaml
name: Dependency Health Check

on: [push, pull_request]

jobs:
  dep-scope:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dep-scope
        run: pip install dep-scope

      - name: Run health check
        run: dep-scope check .

      - name: Upload SARIF report
        if: always()
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: dep-scope-report.sarif
```

### 健康度评分体系

dep-scope 采用多维度加权评分机制，为每个依赖计算 0-100 分的综合健康度，并映射为 A-F 等级：

| 等级 | 分数范围 | 说明 |
|------|----------|------|
| 🟢 **A** | 90 - 100 | 优秀 — 依赖状态良好，可放心使用 |
| 🔵 **B** | 75 - 89 | 良好 — 整体健康，有少量改进空间 |
| 🟡 **C** | 60 - 74 | 一般 — 存在需要关注的问题 |
| 🟣 **D** | 40 - 59 | 较差 — 存在较多问题，建议优化 |
| 🔴 **F** | 0 - 39 | 危急 — 严重问题，建议立即处理 |

**五大评分维度：**

| 维度 | 权重 | 评估内容 |
|------|------|----------|
| 🕐 新鲜度 | 20% | 最近一次发布距今多久，是否长期未更新 |
| 🛡️ 安全性 | 30% | 是否存在已知 CVE 漏洞及漏洞严重程度 |
| 📈 流行度 | 15% | 是否有 GitHub 仓库、文档、社区活跃度等信号 |
| 🔧 维护度 | 20% | 是否有作者信息、项目链接、是否标记为废弃/归档 |
| 📜 许可证 | 15% | 许可证类型是否清晰，是否存在 Copyleft 风险 |

---

## 💡 设计思路与迭代规划

### 设计理念

dep-scope 的设计围绕以下核心原则展开：

1. **零配置优先** — 自动检测依赖文件，无需用户手动配置，降低使用门槛
2. **多维综合评估** — 不局限于安全漏洞，而是从新鲜度、安全性、流行度、维护度、许可证五个维度综合评估依赖健康状态
3. **CI/CD 原生支持** — 通过 SARIF 格式输出和 `check` 命令的退出码机制，无缝融入现有 CI/CD 流程
4. **轻量高效** — 核心分析不依赖外部工具，仅使用 Python 标准库 + `requests` + `rich`，保持轻量

### 架构概览

```
dep-scope/
├── cli.py          # CLI 入口，命令路由与输出格式化
├── engine.py       # 核心分析引擎，编排完整诊断流程
├── parsers.py      # 多格式依赖文件解析器
├── pypi_client.py   # PyPI 元数据获取与许可证分类
├── osv_client.py    # OSV 漏洞检查客户端
├── scoring.py       # 多维度健康度评分计算
├── tree.py          # 依赖树构建与冲突检测
├── exporter.py      # JSON 报告导出
├── sarif.py         # SARIF 格式报告生成
└── models.py        # 数据模型定义
```

### 未来规划

- [ ] **增量扫描** — 支持缓存上次扫描结果，仅检查变更的依赖
- [ ] **自定义规则** — 允许用户自定义许可证黑名单和评分权重
- [ ] **交互式报告** — 提供 Web 界面的交互式分析报告
- [ ] **更多生态支持** — 扩展至 Node.js（npm/yarn）、Go（go.mod）等生态
- [ ] **依赖更新建议** — 基于分析结果自动生成依赖升级建议
- [ ] **SBOM 生成** — 支持 CycloneDX / SPDX SBOM 格式导出

---

## 📦 打包与部署指南

### 从源码构建

```bash
# 克隆仓库
git clone https://github.com/gitstq/dep-scope.git
cd dep-scope

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest tests/ -v
```

### 构建分发包

```bash
# 安装构建工具
pip install build

# 构建 sdist 和 wheel
python -m build

# 构建产物位于 dist/ 目录
ls dist/
# dep_scope-1.0.0-py3-none-any.whl
# dep-scope-1.0.0.tar.gz
```

### 发布到 PyPI

```bash
# 安装 twine
pip install twine

# 检查包完整性
twine check dist/*

# 上传到 PyPI
twine upload dist/*
```

### Docker 使用

```dockerfile
FROM python:3.12-slim

RUN pip install dep-scope

WORKDIR /app
COPY . .

CMD ["dep-scope", "scan", ".", "--export", "sarif", "-o", "report.sarif"]
```

---

## 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！无论是提交 Bug 报告、功能建议，还是直接贡献代码。

### 开发环境搭建

```bash
# 1. Fork 本仓库
# 2. 克隆你的 Fork
git clone https://github.com/<your-username>/dep-scope.git
cd dep-scope

# 3. 安装开发模式
pip install -e ".[dev]"

# 4. 运行测试
pytest tests/ -v
```

### 提交规范

我们遵循 Angular 提交规范：

- `feat:` 新功能
- `fix:` Bug 修复
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试新增或修改
- `chore:` 构建/工具链维护

### PR 流程

1. 从 `main` 分支创建功能分支
2. 编写或更新对应的测试用例
3. 确保所有测试通过：`pytest tests/ -v`
4. 提交 PR 并附上清晰的变更说明

### 问题反馈

请通过 [GitHub Issues](https://github.com/gitstq/dep-scope/issues) 提交 Bug 报告或功能建议。

---

## 📄 开源协议

本项目基于 [MIT License](https://github.com/gitstq/dep-scope/blob/main/LICENSE) 开源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<!-- 繁體中文 -->

<a id="繁體中文"></a>

## 🎉 專案介紹

`dep-scope` 是一款專為 Python 專案打造的**輕量級依賴健康度診斷工具**。它能夠自動解析專案中多種格式的依賴檔案，從 PyPI 取得元資料，透過 OSV API 檢查已知漏洞，並基於多維度指標為每個依賴計算綜合健康度評分。

只需一條指令，即可全面掌握專案依賴的安全狀況、授權條款合規性、維護活躍度以及潛在衝突風險。

**核心定位：** 零配置、開箱即用、一站式依賴健康診斷。

---

## ✨ 核心特性

| 特性 | 說明 |
|------|------|
| 📄 **多格式解析** | 支援 `requirements.txt`、`pyproject.toml`、`setup.py`、`setup.cfg`、`Pipfile`、`poetry.lock`、`uv.lock` 等 6+ 種依賴檔案格式，自動偵測並解析 |
| 🛡️ **漏洞檢查** | 整合 [OSV API](https://osv.dev/)，即時檢查依賴中的已知 CVE 漏洞，支援 Critical / High / Medium / Low 分級 |
| 📜 **授權條款審計** | 基於 SPDX 標準自動識別授權條款類型，區分寬鬆授權（MIT / Apache）、弱 Copyleft（LGPL / MPL）和強 Copyleft（GPL / AGPL） |
| 🏥 **健康度評分** | 綜合新鮮度（20%）、安全性（30%）、流行度（15%）、維護度（20%）、授權條款（15%）五大維度，輸出 A-F 等級評分 |
| 🌳 **依賴樹建構** | 自動解析傳遞依賴，建構完整依賴樹，偵測循環依賴與鑽石依賴衝突 |
| 📊 **SARIF 報告** | 原生輸出 SARIF 格式報告，無縫對接 GitHub Code Scanning、Azure DevOps 等 CI/CD 平台 |
| 📋 **JSON 報告** | 匯出結構化 JSON 報告，便於後續處理與整合 |
| 📡 **離線模式** | 支援 `--offline` 模式，僅解析本地檔案，無需網路連線 |
| ⚡ **零配置** | 無需任何設定檔，自動偵測專案依賴檔案，開箱即用 |

---

## 🚀 快速開始

### 環境需求

- Python 3.10 或更高版本

### 安裝

```bash
pip install dep-scope
```

### 一鍵掃描

在你的專案目錄下執行：

```bash
dep-scope scan .
```

輸出範例：

```
🔍 dep-scope v1.0.0
Lightweight Python Dependency Health Diagnosis Engine

🔍 Scanning dependencies in: /path/to/your/project
  🔄 Scanning [██████████████████████████████] 100% (12/12) requests

📊 Project Health Summary
  📁 Directory:        /path/to/your/project
  📦 Total Deps:       12 (8 direct)
  🏥 Avg Health Score: 82.5/100 (B)
  ⚠️  Issues:           1 critical | 3 high | 7 total

📦 Dependency Health Report

  [D] requests (latest: 2.31.0)
       ████████████████░░░░ 65/100
       📜 License: Apache-2.0
       🛡️  Vulns:   CVE-2024-1234

  [A] flask (latest: 3.0.0)
       ██████████████████████ 95/100
       📜 License: BSD-3-Clause
```

---

## 📖 詳細使用指南

### `scan` — 全面健康掃描

`scan` 是最核心的指令，會對專案依賴進行全面健康診斷。

```bash
# 掃描目前目錄
dep-scope scan .

# 掃描指定目錄
dep-scope scan ./my-project

# 顯示詳細資訊（包含所有問題）
dep-scope scan . -v

# 跳過漏洞檢查（加快速度）
dep-scope scan . --no-vuln

# 離線模式（僅解析本地檔案）
dep-scope scan . --offline

# 設定最大依賴樹深度
dep-scope scan . --max-depth 5

# 匯出為 JSON 報告
dep-scope scan . --export json -o report.json

# 匯出為 SARIF 報告（用於 CI/CD）
dep-scope scan . --export sarif -o report.sarif

# 僅顯示健康度評分低於閾值的依賴
dep-scope scan . --min-score 60

# 僅顯示指定嚴重級別及以上的問題
dep-scope scan . --severity high
```

### `tree` — 依賴樹視覺化

查看專案的依賴關係樹，偵測衝突。

```bash
# 以 ASCII 樹狀結構展示
dep-scope tree .

# 設定最大深度
dep-scope tree . --max-depth 4

# 匯出為 Graphviz DOT 格式
dep-scope tree . --format dot -o deps.dot
```

輸出範例：

```
.
├── flask
│   ├── werkzeug
│   ├── jinja2
│   └── click
├── requests
│   ├── urllib3
│   └── certifi
└── numpy
    └── (no transitive deps)

⚠️  Conflicts detected:
  • Diamond dependency: werkzeug is required by flask, pytest-flask
```

### `check` — 快速健康檢查

專為 CI/CD 場景設計的快速檢查指令，透過退出碼反映檢查結果。

```bash
# 快速檢查（發現 critical/high 問題則退出碼為 1）
dep-scope check .

# 離線快速檢查
dep-scope check . --offline
```

輸出範例：

```
PASS: No critical or high issues. Avg health: 85.3
```

### GitHub Actions 整合範例

```yaml
name: Dependency Health Check

on: [push, pull_request]

jobs:
  dep-scope:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dep-scope
        run: pip install dep-scope

      - name: Run health check
        run: dep-scope check .

      - name: Upload SARIF report
        if: always()
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: dep-scope-report.sarif
```

### 健康度評分體系

dep-scope 採用多維度加權評分機制，為每個依賴計算 0-100 分的綜合健康度，並映射為 A-F 等級：

| 等級 | 分數範圍 | 說明 |
|------|----------|------|
| 🟢 **A** | 90 - 100 | 優秀 — 依賴狀態良好，可放心使用 |
| 🔵 **B** | 75 - 89 | 良好 — 整體健康，有少量改進空間 |
| 🟡 **C** | 60 - 74 | 一般 — 存在需要關注的問題 |
| 🟣 **D** | 40 - 59 | 較差 — 存在較多問題，建議優化 |
| 🔴 **F** | 0 - 39 | 危急 — 嚴重問題，建議立即處理 |

**五大評分維度：**

| 維度 | 權重 | 評估內容 |
|------|------|----------|
| 🕐 新鮮度 | 20% | 最近一次發佈距今多久，是否長期未更新 |
| 🛡️ 安全性 | 30% | 是否存在已知 CVE 漏洞及漏洞嚴重程度 |
| 📈 流行度 | 15% | 是否有 GitHub 倉庫、文件、社群活躍度等信號 |
| 🔧 維護度 | 20% | 是否有作者資訊、專案連結、是否標記為廢棄/歸檔 |
| 📜 授權條款 | 15% | 授權條款類型是否清晰，是否存在 Copyleft 風險 |

---

## 💡 設計思路與迭代規劃

### 設計理念

dep-scope 的設計圍繞以下核心原則展開：

1. **零配置優先** — 自動偵測依賴檔案，無需使用者手動設定，降低使用門檻
2. **多維綜合評估** — 不侷限於安全漏洞，而是從新鮮度、安全性、流行度、維護度、授權條款五個維度綜合評估依賴健康狀態
3. **CI/CD 原生支援** — 透過 SARIF 格式輸出和 `check` 指令的退出碼機制，無縫融入現有 CI/CD 流程
4. **輕量高效** — 核心分析不依賴外部工具，僅使用 Python 標準庫 + `requests` + `rich`，保持輕量

### 架構概覽

```
dep-scope/
├── cli.py          # CLI 進入點，指令路由與輸出格式化
├── engine.py       # 核心分析引擎，編排完整診斷流程
├── parsers.py      # 多格式依賴檔案解析器
├── pypi_client.py  # PyPI 元資料取得與授權條款分類
├── osv_client.py   # OSV 漏洞檢查客戶端
├── scoring.py      # 多維度健康度評分計算
├── tree.py          # 依賴樹建構與衝突偵測
├── exporter.py      # JSON 報告匯出
├── sarif.py         # SARIF 格式報告生成
└── models.py        # 資料模型定義
```

### 未來規劃

- [ ] **增量掃描** — 支援快取上次掃描結果，僅檢查變更的依賴
- [ ] **自訂規則** — 允許使用者自訂授權條款黑名單和評分權重
- [ ] **互動式報告** — 提供 Web 介面的互動式分析報告
- [ ] **更多生態支援** — 擴展至 Node.js（npm/yarn）、Go（go.mod）等生態
- [ ] **依賴更新建議** — 基於分析結果自動生成依賴升級建議
- [ ] **SBOM 生成** — 支援 CycloneDX / SPDX SBOM 格式匯出

---

## 📦 打包與部署指南

### 從原始碼建構

```bash
# 克隆倉庫
git clone https://github.com/gitstq/dep-scope.git
cd dep-scope

# 安裝開發依賴
pip install -e ".[dev]"

# 執行測試
pytest tests/ -v
```

### 建構分發包

```bash
# 安裝建構工具
pip install build

# 建構 sdist 和 wheel
python -m build

# 建構產物位於 dist/ 目錄
ls dist/
# dep_scope-1.0.0-py3-none-any.whl
# dep-scope-1.0.0.tar.gz
```

### 發佈到 PyPI

```bash
# 安裝 twine
pip install twine

# 檢查套件完整性
twine check dist/*

# 上傳到 PyPI
twine upload dist/*
```

### Docker 使用

```dockerfile
FROM python:3.12-slim

RUN pip install dep-scope

WORKDIR /app
COPY . .

CMD ["dep-scope", "scan", ".", "--export", "sarif", "-o", "report.sarif"]
```

---

## 🤝 貢獻指南

我們歡迎並感謝所有形式的貢獻！無論是提交 Bug 回報、功能建議，還是直接貢獻程式碼。

### 開發環境搭建

```bash
# 1. Fork 本倉庫
# 2. 克隆你的 Fork
git clone https://github.com/<your-username>/dep-scope.git
cd dep-scope

# 3. 安裝開發模式
pip install -e ".[dev]"

# 4. 執行測試
pytest tests/ -v
```

### 提交規範

我們遵循 Angular 提交規範：

- `feat:` 新功能
- `fix:` Bug 修復
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `test:` 測試新增或修改
- `chore:` 建構/工具鏈維護

### PR 流程

1. 從 `main` 分支建立功能分支
2. 撰寫或更新對應的測試案例
3. 確保所有測試通過：`pytest tests/ -v`
4. 提交 PR 並附上清晰的變更說明

### 問題回報

請透過 [GitHub Issues](https://github.com/gitstq/dep-scope/issues) 提交 Bug 回報或功能建議。

---

## 📄 開源協議

本專案基於 [MIT License](https://github.com/gitstq/dep-scope/blob/main/LICENSE) 開源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<!-- English -->

<a id="english"></a>

## 🎉 Introduction

`dep-scope` is a **lightweight dependency health diagnosis tool** built for Python projects. It automatically parses dependency files in multiple formats, fetches metadata from PyPI, checks for known vulnerabilities via the OSV API, and computes a comprehensive health score for each dependency based on multi-dimensional metrics.

With a single command, you get a full picture of your project's dependency security posture, license compliance, maintenance activity, and potential conflict risks.

**Core philosophy:** Zero configuration, ready to use out of the box, all-in-one dependency health diagnosis.

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 📄 **Multi-format Parsing** | Supports 6+ dependency file formats including `requirements.txt`, `pyproject.toml`, `setup.py`, `setup.cfg`, `Pipfile`, `poetry.lock`, and `uv.lock` with auto-detection |
| 🛡️ **Vulnerability Scanning** | Integrates with the [OSV API](https://osv.dev/) to check for known CVE vulnerabilities in real time, with Critical / High / Medium / Low severity classification |
| 📜 **License Auditing** | Automatically identifies license types using SPDX standards, distinguishing permissive licenses (MIT / Apache), weak copyleft (LGPL / MPL), and strong copyleft (GPL / AGPL) |
| 🏥 **Health Scoring** | Computes a composite A-F grade based on five dimensions: freshness (20%), security (30%), popularity (15%), maintenance (20%), and license compatibility (15%) |
| 🌳 **Dependency Tree** | Automatically resolves transitive dependencies, builds a complete dependency tree, and detects circular and diamond dependency conflicts |
| 📊 **SARIF Reports** | Natively outputs SARIF format reports for seamless integration with GitHub Code Scanning, Azure DevOps, and other CI/CD platforms |
| 📋 **JSON Reports** | Exports structured JSON reports for downstream processing and integration |
| 📡 **Offline Mode** | Supports `--offline` mode for local-only file parsing without any network requests |
| ⚡ **Zero Config** | No configuration files needed — auto-detects project dependency files and works out of the box |

---

## 🚀 Quick Start

### Requirements

- Python 3.10 or later

### Installation

```bash
pip install dep-scope
```

### Scan in One Command

Run the following in your project directory:

```bash
dep-scope scan .
```

Sample output:

```
🔍 dep-scope v1.0.0
Lightweight Python Dependency Health Diagnosis Engine

🔍 Scanning dependencies in: /path/to/your/project
  🔄 Scanning [██████████████████████████████] 100% (12/12) requests

📊 Project Health Summary
  📁 Directory:        /path/to/your/project
  📦 Total Deps:       12 (8 direct)
  🏥 Avg Health Score: 82.5/100 (B)
  ⚠️  Issues:           1 critical | 3 high | 7 total

📦 Dependency Health Report

  [D] requests (latest: 2.31.0)
       ████████████████░░░░ 65/100
       📜 License: Apache-2.0
       🛡️  Vulns:   CVE-2024-1234

  [A] flask (latest: 3.0.0)
       ██████████████████████ 95/100
       📜 License: BSD-3-Clause
```

---

## 📖 Detailed Usage Guide

### `scan` — Full Health Scan

The `scan` command is the core of dep-scope. It performs a comprehensive health diagnosis of all project dependencies.

```bash
# Scan the current directory
dep-scope scan .

# Scan a specific directory
dep-scope scan ./my-project

# Verbose mode (show all issues)
dep-scope scan . -v

# Skip vulnerability checks (faster)
dep-scope scan . --no-vuln

# Offline mode (local files only)
dep-scope scan . --offline

# Set maximum dependency tree depth
dep-scope scan . --max-depth 5

# Export as JSON report
dep-scope scan . --export json -o report.json

# Export as SARIF report (for CI/CD)
dep-scope scan . --export sarif -o report.sarif

# Only show dependencies below a health score threshold
dep-scope scan . --min-score 60

# Only show issues at or above a given severity level
dep-scope scan . --severity high
```

### `tree` — Dependency Tree Visualization

View your project's dependency tree and detect conflicts.

```bash
# Display as an ASCII tree
dep-scope tree .

# Set maximum depth
dep-scope tree . --max-depth 4

# Export as Graphviz DOT format
dep-scope tree . --format dot -o deps.dot
```

Sample output:

```
.
├── flask
│   ├── werkzeug
│   ├── jinja2
│   └── click
├── requests
│   ├── urllib3
│   └── certifi
└── numpy
    └── (no transitive deps)

⚠️  Conflicts detected:
  • Diamond dependency: werkzeug is required by flask, pytest-flask
```

### `check` — Quick Health Check

A CI/CD-friendly quick check command that uses exit codes to signal results.

```bash
# Quick check (exit code 1 if critical/high issues found)
dep-scope check .

# Offline quick check
dep-scope check . --offline
```

Sample output:

```
PASS: No critical or high issues. Avg health: 85.3
```

### GitHub Actions Integration Example

```yaml
name: Dependency Health Check

on: [push, pull_request]

jobs:
  dep-scope:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dep-scope
        run: pip install dep-scope

      - name: Run health check
        run: dep-scope check .

      - name: Upload SARIF report
        if: always()
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: dep-scope-report.sarif
```

### Health Scoring System

dep-scope uses a weighted multi-dimensional scoring system. Each dependency receives a 0-100 composite health score mapped to an A-F grade:

| Grade | Score Range | Meaning |
|-------|-------------|---------|
| 🟢 **A** | 90 - 100 | Excellent — dependency is in great shape |
| 🔵 **B** | 75 - 89 | Good — overall healthy with minor room for improvement |
| 🟡 **C** | 60 - 74 | Fair — some issues that warrant attention |
| 🟣 **D** | 40 - 59 | Poor — multiple issues, optimization recommended |
| 🔴 **F** | 0 - 39 | Critical — serious problems, immediate action advised |

**Five scoring dimensions:**

| Dimension | Weight | What it measures |
|-----------|--------|------------------|
| 🕐 Freshness | 20% | How recently the package was last released |
| 🛡️ Security | 30% | Presence and severity of known CVE vulnerabilities |
| 📈 Popularity | 15% | Signals like GitHub repo, documentation, community activity |
| 🔧 Maintenance | 20% | Author info, project links, deprecation/archived status |
| 📜 License | 15% | License clarity and copyleft risk assessment |

---

## 💡 Design Philosophy & Roadmap

### Design Principles

dep-scope is built around these core principles:

1. **Zero Configuration First** — Auto-detects dependency files with no manual setup required, keeping the barrier to entry as low as possible
2. **Multi-dimensional Assessment** — Goes beyond vulnerability scanning by evaluating freshness, security, popularity, maintenance, and license compatibility together
3. **CI/CD Native** — SARIF output and exit-code-based `check` command integrate seamlessly into existing CI/CD pipelines
4. **Lightweight & Efficient** — Core analysis relies only on Python standard library + `requests` + `rich`, keeping the dependency footprint minimal

### Architecture Overview

```
dep-scope/
├── cli.py          # CLI entry point, command routing & output formatting
├── engine.py       # Core analysis engine, orchestrates the full diagnosis pipeline
├── parsers.py      # Multi-format dependency file parsers
├── pypi_client.py  # PyPI metadata fetcher & license classifier
├── osv_client.py   # OSV vulnerability check client
├── scoring.py      # Multi-dimensional health score calculator
├── tree.py         # Dependency tree builder & conflict detector
├── exporter.py     # JSON report exporter
├── sarif.py        # SARIF format report generator
└── models.py       # Data model definitions
```

### Roadmap

- [ ] **Incremental Scanning** — Cache previous scan results and only check changed dependencies
- [ ] **Custom Rules** — Allow users to define license blacklists and custom scoring weights
- [ ] **Interactive Reports** — Web-based interactive analysis dashboard
- [ ] **Multi-ecosystem Support** — Expand to Node.js (npm/yarn), Go (go.mod), and other ecosystems
- [ ] **Update Suggestions** — Auto-generate dependency upgrade recommendations based on analysis results
- [ ] **SBOM Generation** — Support CycloneDX / SPDX SBOM format export

---

## 📦 Packaging & Deployment Guide

### Building from Source

```bash
# Clone the repository
git clone https://github.com/gitstq/dep-scope.git
cd dep-scope

# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v
```

### Building Distribution Packages

```bash
# Install the build tool
pip install build

# Build sdist and wheel
python -m build

# Distribution artifacts are in the dist/ directory
ls dist/
# dep_scope-1.0.0-py3-none-any.whl
# dep-scope-1.0.0.tar.gz
```

### Publishing to PyPI

```bash
# Install twine
pip install twine

# Verify package integrity
twine check dist/*

# Upload to PyPI
twine upload dist/*
```

### Docker Usage

```dockerfile
FROM python:3.12-slim

RUN pip install dep-scope

WORKDIR /app
COPY . .

CMD ["dep-scope", "scan", ".", "--export", "sarif", "-o", "report.sarif"]
```

---

## 🤝 Contributing

We welcome and appreciate contributions of all kinds — bug reports, feature requests, or pull requests.

### Setting Up the Development Environment

```bash
# 1. Fork this repository
# 2. Clone your fork
git clone https://github.com/<your-username>/dep-scope.git
cd dep-scope

# 3. Install in development mode
pip install -e ".[dev]"

# 4. Run tests
pytest tests/ -v
```

### Commit Convention

We follow the Angular commit convention:

- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation updates
- `refactor:` Code refactoring
- `test:` Test additions or modifications
- `chore:` Build/tooling maintenance

### Pull Request Workflow

1. Create a feature branch from `main`
2. Write or update tests for your changes
3. Ensure all tests pass: `pytest tests/ -v`
4. Submit a PR with a clear description of the changes

### Reporting Issues

Please use [GitHub Issues](https://github.com/gitstq/dep-scope/issues) to report bugs or request features.

---

## 📄 License

This project is released under the [MIT License](https://github.com/gitstq/dep-scope/blob/main/LICENSE).

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```
