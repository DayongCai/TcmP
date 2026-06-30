---
name: excel-report-organizer
description: "整理、清洗、合并与规范化 Excel 报表（.xlsx/.xls/.csv）。当用户提到 Excel 报表整理、表格清洗、多表合并、统一表头、去重、汇总透视、格式统一、月度/销售/财务报表明细整理时，务必使用本技能——即使用户没有明确说「技能」或「skill」。适用于 messy spreadsheet、raw export、台账、明细表、汇总表等场景。"
version: 1.0.0
author: User
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [excel, xlsx, spreadsheet, 报表, 数据清洗, productivity]
    related_skills: [skill-creator, ocr-and-documents, google-workspace]
---

# Excel 报表整理

## 概述

本技能指导 Agent 系统化整理 Excel 报表：先理解业务目标与数据结构，再备份原文件，执行清洗与规范化，最后输出整理后的工作簿并说明变更。

**优先工具链**：`pandas` + `openpyxl`（读写 .xlsx）；`.xls` 用 `xlrd`；`.csv` 直接 `pandas.read_csv`。

```bash
pip install pandas openpyxl xlrd
```

## 何时使用

- 多张表/多文件合并为一张规范报表
- 表头不统一、列名混乱、多余空行空列
- 重复记录、类型错误（日期/金额被存成文本）
- 需要汇总行、分类小计、透视表或标准格式输出
- 导出给领导/财务/业务前做最后一遍规范化

**不适用**：复杂 VBA 宏开发、实时在线协作表（Google Sheets 用 `google-workspace` 技能）、PDF 扫描件（先用 `ocr-and-documents`）。

## 标准工作流

按顺序执行，除非用户明确要求跳过某步。

### 1. 澄清需求（30 秒内完成）

向用户确认（能从上下文推断则不必逐条追问）：

| 问题 | 示例 |
|------|------|
| 输入是什么？ | 单文件多 Sheet / 多文件 / CSV 导出 |
| 期望输出？ | 清洗后的 xlsx、汇总 Sheet、透视表、固定模板 |
| 关键列？ | 日期、部门、金额、SKU、客户名 |
| 业务规则？ | 去重键、金额精度、日期格式、是否保留原 Sheet |

### 2. 备份与探查

```bash
# 复制原文件（Windows）
copy "原始报表.xlsx" "原始报表.backup.xlsx"

python scripts/inspect_workbook.py "原始报表.xlsx"
```

记录：Sheet 名、行数、列名、明显问题（空行、合并单元格、类型异常）。

### 3. 清洗规则（默认）

1. **表头**：取首个非空行作表头；去首尾空格；统一全角/半角
2. **空行/空列**：删除整行为空；删除无表头且无数据的列
3. **去重**：默认按用户指定键；未指定则提示并列出候选列
4. **类型**：日期 → `datetime`；金额 → `numeric`（去千分位、货币符号）
5. **命名**：Sheet 名 ≤ 31 字符，禁止 `\ / * ? : [ ]`
6. **输出 Sheet 结构**（推荐）：
   - `原始数据`（可选保留）
   - `清洗数据`
   - `汇总`（按需）

### 4. 执行整理

**交互式小任务**：在 `execute_code` / 终端里写短脚本即可。

**批量/可重复任务**：使用 bundled 脚本：

```bash
# 单文件清洗
python scripts/organize_report.py input.xlsx -o output.xlsx

# 多文件合并（同结构）
python scripts/organize_report.py ./reports/*.xlsx -o merged.xlsx --merge

# 指定去重列
python scripts/organize_report.py input.xlsx -o output.xlsx --dedupe 日期,订单号

# 生成基础汇总（按列分组求和）
python scripts/organize_report.py input.xlsx -o output.xlsx --summary-by 部门 --sum-col 金额
```

### 5. 交付说明

向用户汇报：

- 处理了哪些 Sheet / 文件
- 删除了多少重复行、空行
- 修改了哪些列名或格式
- 输出文件路径
- 需人工复核的点（合并单元格、公式引用、异常值）

## 常见场景速查

| 场景 | 做法 |
|------|------|
| 表头在第 2/3 行 | `read_excel(..., header=N)` 或脚本 `--header-row N` |
| 多个 CSV 合并 | `pd.concat` + 统一列顺序 |
| 金额带「¥」「,」 | `str.replace` 后 `to_numeric` |
| 日期格式混乱 | `pd.to_datetime(..., errors='coerce')`，无效值单独 Sheet |
| 需要透视表 | `pd.pivot_table` → 写入 `汇总` Sheet |
| 合并单元格导致读表失败 | 先用 openpyxl 取消合并或让用户提供未合并版本 |

详细检查项见 `references/checklist.md`。

## 代码模板

```python
import pandas as pd
from pathlib import Path

path = Path("report.xlsx")
xl = pd.ExcelFile(path)
frames = []
for sheet in xl.sheet_names:
    df = pd.read_excel(path, sheet_name=sheet)
    df.insert(0, "_source_sheet", sheet)
    frames.append(df)
merged = pd.concat(frames, ignore_index=True)
merged.columns = merged.columns.str.strip()
merged = merged.dropna(how="all")
merged = merged.drop_duplicates()
with pd.ExcelWriter("report.cleaned.xlsx", engine="openpyxl") as writer:
    merged.to_excel(writer, sheet_name="清洗数据", index=False)
```

## 质量与安全

- **始终保留原文件备份**，除非用户明确说可覆盖
- 不删除数据列，除非用户确认；可移到「已剔除」Sheet
- 含敏感信息（身份证、银行卡）时提醒用户脱敏
- 大文件（>10 万行）先抽样验证逻辑再全量跑

## 与用户沟通

- 用「整理后的表」「汇总页」等业务词，少堆砌库名
- 整理前先一句话复述理解的目标
- 完成后给出「下一步可选」：加透视、按模板套格式、定时自动化
