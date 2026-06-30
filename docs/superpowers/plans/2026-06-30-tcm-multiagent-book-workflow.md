# 中医药多智能体教材工作流 — 实现计划（P0–P2）

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 `f:\TcmP` 落地世道模型本体、120 门学科索引、三模时序引擎与 Hermes 五级 Agent Skill，完成阴阳学说样稿（P1）并与中医 15 门骨架（P2）并行迭代。

**Architecture:** 知识库以 YAML/JSON/Markdown 落盘；Python 脚本负责 schema 校验、M_train 快照导入、M_valid 仿真、M_predict 规则路由；Hermes Skill 通过 `delegate_task` 驱动 L1–L5；区域落地读 `platform-config.yaml`，不阻塞 P2 启动。

**Tech Stack:** Python 3.11+、PyYAML、pandas/parquet（可选）、Hermes Agent Skill、`delegate_task`

**Spec:** [`docs/superpowers/specs/2026-06-30-tcm-multiagent-book-workflow-design.md`](../specs/2026-06-30-tcm-multiagent-book-workflow-design.md)

---

## 文件结构总览

| 路径 | 职责 |
|------|------|
| `tcm-knowledge-base/platform-config.yaml` | 区域、迭代、数据源参数 |
| `tcm-knowledge-base/ontology/wuxing-scale-matrix.yaml` | 宏观—介观—微观五行归一化表 |
| `tcm-knowledge-base/ontology/discipline-index.yaml` | 120 门学科 + nsfc + 区域病证谱标签 |
| `tcm-knowledge-base/ontology/schemas/*.json` | JSON Schema 校验 |
| `tcm-knowledge-base/models/train/` | 国家气象/物候观测快照 |
| `tcm-knowledge-base/models/valid/` | 未来 50 年仿真输出 |
| `tcm-knowledge-base/models/predict/` | 规则路由引擎 |
| `tcm-knowledge-base/ontology/canonical-knowledge-registry.yaml` | 全局规范叶注册（认识论去重） |
| `tcm-knowledge-base/scripts/validate_tree_morphology.py` | 根根/干枝/枝叶 + 路径验证 |
| `tcm-knowledge-base/domains/zhongyi/` | P1 样稿 + P2 十五门骨架 |
| `.hermes/skills/tcm-book-workflow/references/agent-r-tree-validator.md` | R_tree 审阅 Subagent 规范 |
| `tcm-knowledge-base/scripts/` | ingest / validate / simulate / rank / tree morphology CLI |

---

### Task 1: 平台配置与目录脚手架

**Files:**
- Create: `tcm-knowledge-base/platform-config.yaml`
- Create: `tcm-knowledge-base/README.md`
- Create: 上述目录空结构（`.gitkeep` 按需）

- [ ] **Step 1: 写入 platform-config.yaml**

```yaml
tcm:
  region:
    id: cn-default
    climate_zone: temperate-monsoon
    syndrome_spectrum: regional-default
  shidao:
    train_years: [1976, 2025]
    valid_years: [2026, 2075]
    data_source: cma-phenology-snapshot
  iteration:
    max_loops: 5
    auto_advance_p2: true
  nsfc_mapping: true
  tree_validator:
    enabled: true
    subagent_on_fail: true
    morphology_levels: [root, trunk, branch, leaf]
    dedupe_mode: canonical_ref
    global_scan: true
```

- [ ] **Step 2: 创建目录树**

```powershell
cd /d f:\TcmP
mkdir tcm-knowledge-base\ontology\schemas
mkdir tcm-knowledge-base\models\train
mkdir tcm-knowledge-base\models\valid
mkdir tcm-knowledge-base\models\predict
mkdir tcm-knowledge-base\scripts
mkdir tcm-knowledge-base\domains\zhongyi\jichu-lilun\zonglun\yinyang
```

- [ ] **Step 3: README 说明运行入口（init / pilot / domain）**

---

### Task 2: 世道模型 — 五行缩放矩阵

**Files:**
- Create: `tcm-knowledge-base/ontology/wuxing-scale-matrix.yaml`

- [ ] **Step 1: 写入五 phase 完整对应行**

每行含：`macro`（五方/五季）、`meso`（节气段 JQ 范围）、`micro`（脏腑/五音/五味）、`normalize_key`。

- [ ] **Step 2: 校验**

```powershell
cd /d f:\TcmP\tcm-knowledge-base
python scripts\validate_ontology.py --file ontology\wuxing-scale-matrix.yaml
```

Expected: `OK: wuxing-scale-matrix`

---

### Task 3: 120 门学科全量索引（含 NSFC + 区域病证谱）

**Files:**
- Create: `tcm-knowledge-base/ontology/discipline-index.yaml`
- Create: `tcm-knowledge-base/ontology/nsfc-tcm-mapping.yaml`（基金代码 → 学科 slug 多对多）
- Create: `tcm-knowledge-base/ontology/regional-syndrome-spectra.yaml`（区域病证谱 → 学科 tags）

- [ ] **Step 1: discipline-index.yaml — 8 领域 × 15 门**

每门学科字段：

```yaml
- id: jichu-lilun
  label: 中医基础理论
  domain: zhongyi
  prerequisites: []
  enables: [zhenduan-xue]
  volumes: 4
  chapters_per_volume: 4
  teaching_levels: [ug, ms, phd]
  shidao_anchor_phases: [wood, fire, earth, metal, water]
  nsfc_codes: ["H3101"]
  regional_syndrome_tags: [yinxu, yangxu]
  clinical_routes: [syndrome_pattern, health_maintenance]
```

从 spec §4.4 复制 120 slug；为每门至少分配 1 个 `nsfc_codes` 与 1 个 `regional_syndrome_tags`（可引用占位谱 `regional-default`）。

- [ ] **Step 2: 写入 nsfc-tcm-mapping.yaml 与 regional-syndrome-spectra.yaml 最小集**

`regional-default` 含 ≥10 常见病证 tag；`nsfc-tcm-mapping` 含 ≥20 条 H 开头中医药相关代码。

- [ ] **Step 3: 校验 120 槽完整**

```powershell
python scripts\validate_discipline_index.py
```

Expected: `disciplines: 120, domains: 8`

---

### Task 4: JSON Schema 与校验脚本

**Files:**
- Create: `tcm-knowledge-base/ontology/schemas/knowledge-node.schema.json`
- Create: `tcm-knowledge-base/ontology/schemas/discipline-index.schema.json`
- Create: `tcm-knowledge-base/scripts/validate_ontology.py`
- Create: `tcm-knowledge-base/scripts/validate_discipline_index.py`
- Create: `tcm-knowledge-base/scripts/validate_knowledge_tree.py`
- Create: `tcm-knowledge-base/requirements.txt`（`pyyaml`, `jsonschema`, `pandas`, `pyarrow`）

- [ ] **Step 1: knowledge-node.schema.json**

必填：`id`, `label`, `type`, `phase`, `scale`, `normalize_key`, `shidao_bindings`, `rhythm_signature`, `teaching_levels`。

- [ ] **Step 2: validate_knowledge_tree.py**

检查：叶子 ≥1 条 `shidao_bindings`；`phase` 在 wuxing 矩阵中存在；先修无环。

- [ ] **Step 3: 安装依赖并跑通**

```powershell
pip install -r tcm-knowledge-base\requirements.txt
python tcm-knowledge-base\scripts\validate_discipline_index.py
```

Expected: `disciplines: 120, domains: 8`

---

### Task 5: 树路径验证 — 脚本 + R_tree Subagent

**Files:**
- Create: `tcm-knowledge-base/ontology/canonical-knowledge-registry.yaml`
- Create: `tcm-knowledge-base/ontology/schemas/tree-morphology-rules.yaml`
- Create: `tcm-knowledge-base/scripts/validate_tree_morphology.py`
- Create: `.hermes/skills/tcm-book-workflow/references/agent-r-tree-validator.md`

- [ ] **Step 1: tree-morphology-rules.yaml — 根根/干枝/枝叶规则**

```yaml
morphology_hierarchy:
  root: [trunk]
  trunk: [trunk, branch]
  branch: [branch, leaf]
  leaf: []
root_root:
  align_by: normalize_key
  require_canonical_or_ref: true
search_paths:
  require_all_leaves_covered: true
  path_sources: [schools, edges]
dedupe:
  fingerprint_fields: [normalize_key, core_definition]
  allow_reference: true
```

- [ ] **Step 2: validate_tree_morphology.py**

输入：单棵 `knowledge-tree.json` + 可选 `--global`（扫描 `domains/**/knowledge-tree*.json` + registry）。

检查项与 spec §6.5 一致：

| 代码 | 检查 |
|------|------|
| `ROOT_MISMATCH` | 根根 `normalize_key` 未对齐 canonical/ref |
| `TRUNK_BRANCH_VIOLATION` | 干枝层级违法 |
| `BRANCH_LEAF_ORPHAN` | 枝叶 orphan |
| `PATH_GAP` | 搜索路径未覆盖叶 |
| `EPISTEMIC_DUPLICATE` | 重复 canonical 指纹 |

输出：`tree-path-review.yaml` + exit 0/1。

```powershell
python scripts\validate_tree_morphology.py domains\zhongyi\jichu-lilun\zonglun\yinyang\knowledge-tree.json --global
```

- [ ] **Step 3: canonical-knowledge-registry.yaml**

初始空 registry；脚本在 `--register-canonical` 模式下将 PASS 的 canonical 叶写入。

- [ ] **Step 4: agent-r-tree-validator.md**

定义 R_tree Subagent：

- **输入**：`validate_tree_morphology.py` 的 JSON stdout + 树文件 + registry
- **输出**：修订后的 `tree-path-review.yaml`；必要时列出 `convert_to_reference` 动作
- **失败处理**：Skill 将 `actions` 委派回 L5；或自动把重复节点改为 `content_mode: reference`

Hermes 调用模板：

```python
delegate_task(
    goal="TreePathValidator: 审阅根根/干枝/枝叶分布与搜索路径",
    context="""CHECK REPORT JSON:
{report_json}

RULES: 认识论层不重复；重复须改 reference；根根 normalize_key 对齐。
OUTPUT: 更新 tree-path-review.yaml 并给出 L5 可执行修订清单。""",
    toolsets=["file"]
)
```

- [ ] **Step 5: 更新 knowledge-node.schema.json**

新增必填/条件字段：`morphology`, `content_mode`, `epistemic_fingerprint`；`ref_target` 在 `reference` 时必填。

---

### Task 6: M_train — 国家气象/物候观测快照导入

**Files:**
- Create: `tcm-knowledge-base/models/train/README.md`（数据来源说明）
- Create: `tcm-knowledge-base/models/train/shidao-baseline-schema.yaml`
- Create: `tcm-knowledge-base/scripts/ingest_cma_phenology.py`
- Create: `tcm-knowledge-base/models/train/sample/shidao-baseline-sample.csv`（开发用最小样本）

- [ ] **Step 1: 定义 CSV 列**

`year, jq_index (1-24), wh_index (1-72), solar_term_name, phenology_desc, temp_anomaly, phase`

- [ ] **Step 2: ingest_cma_phenology.py**

读 CSV → 写 `models/train/shidao-baseline-{start}-{end}.parquet`（无 parquet 时写 CSV）。

支持参数：`--source`, `--years 1976 2025`, `--region cn-default`（读 platform-config）。

- [ ] **Step 3: 导入样本并验证行数**

```powershell
python scripts\ingest_cma_phenology.py --input models\train\sample\shidao-baseline-sample.csv
```

Expected: ≥ `50 years × 24 jq = 1200` 行（样本可缩小，生产按真实快照）

---

### Task 7: M_valid — 未来 50 年节气物候仿真

**Files:**
- Create: `tcm-knowledge-base/scripts/simulate_shidao_valid.py`
- Create: `tcm-knowledge-base/models/valid/shidao-sim-schema.yaml`

- [ ] **Step 1: 实现仿真逻辑**

基于 M_train 的 phase 频率 + 60 甲子周期偏移，生成 2026–2075 每节气行；输出 `models/valid/shidao-sim-2026-2075.parquet`。

- [ ] **Step 2: 章节审校报告**

```powershell
python scripts\simulate_shidao_valid.py --report domains\zhongyi\jichu-lilun\zonglun\yinyang\validation-report.yaml
```

检查样稿叶子绑定的 shidao 时刻在 M_valid 中是否存在冲突（phase 跳变 > 阈值则 WARN）。

---

### Task 8: M_predict — 规则路径排名引擎

**Files:**
- Create: `tcm-knowledge-base/scripts/rank_patient_paths.py`
- Create: `tcm-knowledge-base/models/predict/mock-patient.yaml`

- [ ] **Step 1: mock-patient.yaml**

```yaml
patient_id: mock-001
region: cn-default
birth_year: 1990
current_shidao: "2024-JQ05-WH018"
syndrome_tags: [yinxu]
phase_vector: { macro: wood, meso: wood, micro: wood }
```

- [ ] **Step 2: rank_patient_paths.py**

1. 读 `discipline-index.yaml` + 区域病证谱权重  
2. 读已存在的 knowledge-tree（P1 样稿 + P2 骨架中带 tree 的章节）  
3. 带权 BFS：偏差 = |patient.phase - node.phase| + 病证 tag 匹配  
4. 输出 Top-K JSON

```powershell
python scripts\rank_patient_paths.py --patient models\predict\mock-patient.yaml --top 5
```

Expected: ≥3 条跨 `discipline` 路径

---

### Task 9: Hermes Skill — tcm-book-workflow

**Files:**
- Create: `.hermes/skills/tcm-book-workflow/SKILL.md`
- Create: `.hermes/skills/tcm-book-workflow/references/agent-l1-industry.md`
- Create: `.hermes/skills/tcm-book-workflow/references/agent-l2-domain.md`
- Create: `.hermes/skills/tcm-book-workflow/references/agent-l3-discipline.md`
- Create: `.hermes/skills/tcm-book-workflow/references/agent-l4-volume.md`
- Create: `.hermes/skills/tcm-book-workflow/references/agent-l5-chapter.md`
- Create: `.hermes/skills/tcm-book-workflow/references/agent-r-tree-validator.md`
- Create: `.hermes/skills/tcm-book-workflow/references/review-checklist.md`
- Create: `.hermes/skills/tcm-book-workflow/references/iteration-loop.md`

- [ ] **Step 1: SKILL.md 定义三条命令**

| 命令 | 行为 |
|------|------|
| `init` | L1 产出/校验 120 索引 + 世道模型 + ingest M_train |
| `pilot yinyang` | L1→L5 单链样稿；L5 后 **R_tree** 必跑 |
| `domain zhongyi` | L2 并行 15 门 L3 骨架（**不要求 pilot 人工批准**） |
| `validate-tree` | 单独触发 `validate_tree_morphology.py` + R_tree subagent |

- [ ] **Step 2: iteration-loop.md**

描述 `max_loops` 轮：每轮依次跑 `validate_tree_morphology`（**含 R_tree subagent on fail**）→ `validate_knowledge_tree` → M_valid report → rank_patient_paths；失败则 delegate L5/L4 或 R_tree 修订。

- [ ] **Step 3: 各 agent-l*.md + agent-r-tree-validator.md 写清输入/输出与门禁**

- [ ] **Step 4: 验证 Skill 可见**

```powershell
cd /d f:\TcmP\hermes-agent
venv\Scripts\hermes.exe skills list | findstr tcm-book
```

---

### Task 10: P1 样稿 — 阴阳学说

**Files:**
- Create: `tcm-knowledge-base/domains/zhongyi/jichu-lilun/zonglun/yinyang/knowledge-tree.json`
- Create: `.../undergraduate.md`, `master.md`, `doctoral.md`
- Create: `tcm-knowledge-base/domains/zhongyi/jichu-lilun/zonglun/yinyang/pilot-manifest.yaml`
- Create: 上级 outline 文件 `00`–`03`（相对 domains 或 pilot 根）

- [ ] **Step 1: knowledge-tree.json**

≥15 叶子；3 条路径；每叶含 `morphology`, `content_mode`, `epistemic_fingerprint`；树含 1 根、≥1 干、多条枝、多叶；重复认识论内容用 `reference` + `ref_target`。

- [ ] **Step 2: 三级 Markdown**

本科/硕/博各含：正文 + 毕业设计/论文/论著题纲段。

- [ ] **Step 3: 跑校验链**

```powershell
python scripts\validate_tree_morphology.py domains\zhongyi\jichu-lilun\zonglun\yinyang\knowledge-tree.json --global
python scripts\validate_knowledge_tree.py domains\zhongyi\jichu-lilun\zonglun\yinyang\knowledge-tree.json
python scripts\simulate_shidao_valid.py --report domains\zhongyi\jichu-lilun\zonglun\yinyang\validation-report.yaml
python scripts\rank_patient_paths.py --patient models\predict\mock-patient.yaml --top 5
```

若 `validate_tree_morphology` exit 1 且 `tree_validator.subagent_on_fail: true`，Skill 自动 `delegate_task` → R_tree。

---

### Task 11: P2 并行 — 中医 15 门骨架

**Files:**
- Create: `tcm-knowledge-base/domains/zhongyi/{discipline}/volume-index.yaml` ×15
- Create: 每门 `{discipline}/zonglun/outline.md`（篇章 + 4 章标题）
- Optional: 空 `knowledge-tree.stub.json`（仅根 + 占位叶）

- [ ] **Step 1: 从 discipline-index 读取 zhongyi 下 15 id**

- [ ] **Step 2: 批量生成 volume-index.yaml**

```yaml
discipline: zhenduan-xue
volumes:
  - id: zonglun
    chapters: [intro, methods, cases, summary]
```

- [ ] **Step 3: 与 P1 **并行**执行（auto_advance_p2: true）**

不要求 `pilot-manifest.yaml` 人工 sign-off；共享同一 `iteration.max_loops` 收敛。

- [ ] **Step 4: 校验 15 门目录齐全**

```powershell
python scripts\validate_zhongyi_skeleton.py
```

Expected: `skeletons: 15/15`

---

### Task 12: 迭代循环入口

**Files:**
- Create: `tcm-knowledge-base/scripts/run_iteration.py`

- [ ] **Step 1: run_iteration.py**

读 `platform-config.yaml` → for loop in range(max_loops):

1. `validate_tree_morphology.py --global`（FAIL → 触发 R_tree subagent）
2. 其余校验（M_valid、rank、骨架）

汇总 `iteration-report.md` → 全 PASS 则 exit 0。

```powershell
python scripts\run_iteration.py --phase p1+p2
```

---

### Task 13: 区域落地文档

**Files:**
- Modify: `tcm-knowledge-base/README.md`

- [ ] **Step 1: 文档说明如何复制 platform-config 做省/流域落地**

示例：`region.id: cn-sichuan-basin`, `syndrome_spectrum: regional-sichuan`。

- [ ] **Step 2: 说明替换 M_train 快照路径即可切换观测源区域**

---

## Plan Self-Review

| Spec 章节 | 对应 Task |
|-----------|-----------|
| §2 世道模型 URN/五行矩阵 | Task 2, 4, 10 |
| §3 三模 M_train/M_valid/M_predict | Task 6, 7, 8 |
| §4 120 索引 + NSFC + 区域病证谱 | Task 3 |
| §5 P1/P2 并行 + platform-config | Task 1, 11, 12, 13 |
| §6.3–6.5 根干枝叶 + R_tree | **Task 5**, 9, 10, 12 |
| §7 Hermes Skill | Task 9 |
| §9 成功标准 | Task 10 校验链 + Task 11 15/15 |

无 TBD；类型/路径前后一致。

---

## 执行方式

**Plan 已保存至** `docs/superpowers/plans/2026-06-30-tcm-multiagent-book-workflow.md`

两种执行选项：

1. **Subagent-Driven（推荐）** — 每 Task 派发子 Agent，任务间两阶段审校  
2. **Inline Execution** — 本会话按 Task 顺序直接实现，Checkpoint Review  

请选择执行方式，或指定从 **Task 1** 开始全量实现。
