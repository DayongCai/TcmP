# 中医药多智能体教材编写工作流 — 设计规格

**日期**: 2026-06-30  
**状态**: 已批准（2026-06-30）  
**范围**: 样稿试点 → 8 领域 × 120 门学科全行业教材知识库

---

## 1. 目标陈述

构建一套五级编辑智能体工作流，产出的教材知识库须同时满足：

1. **中医整体观念**：各认识论层面（宏观—介观—微观）可执行归一化，同一「世道节律相位」在不同尺度上有明确对应关系。
2. **辨证论治**：在伸缩尺度上识别节律性偏差，支持从群体规律推断个体病证治疗或健康维护的最优路径。
3. **与现实世界对应**：知识结构锚定已发生的天时物候（训练）、可仿真的未来天时物候（验证）、个体健康推断（预测应用）。

---

## 2. 世道模型（统一资源命名本体）

### 2.1 三尺度与五行周期性

| 尺度 | 中文名 | 典型对应（五行轴） | 周期单元 |
|------|--------|-------------------|----------|
| **宏观** | 天时 | 五方、五季、五运、五气 | 甲子 60 年、岁运 |
| **介观** | 方域 | 24 节气、72 物候、Regional 气候带 | 太阳年 365.25 日 |
| **微观** | 人身 | 五脏腑、五体、五音、五味、五色、五志 | 昼夜、脉象、个体生辰节律 |

**核心原则**：任意知识点叶子节点必须携带 `shidao_phase`（世道相位），表示其在上述三尺度上所处的五行相位；跨尺度归一化通过 **同一相位键** 连接（例如「木·春·肝·角」共享 `phase:wood`）。

### 2.2 统一资源命名（URN）

```
tcm://{domain}/{discipline}/{volume}/{chapter}/{node_id}
     ?scale={macro|meso|micro}
     &phase={wood|fire|earth|metal|water}
     &shidao={YYYY-JQ{01-24}-WH{01-72}}   # 世道时刻：年-节气-物候
     &school={path_id}                      # 认识论路径（流派）
     &level={ug|ms|phd}                     # 教学层次
```

**示例**：

```
tcm://zhongyi/jichu-lilun/zonglun/yinyang/tcm.basic.yinyang.001
  ?scale=meso&phase=wood&shidao=2024-JQ05-WH018&school=path-neijing&level=ug
```

### 2.3 五行缩放矩阵（归一化表）

每个知识点节点引用一张 **五行对应行**（存于 `ontology/wuxing-scale-matrix.yaml`）：

| phase | 宏观(五方/五季) | 介观(节气段) | 微观(脏腑/五音) |
|-------|----------------|-------------|----------------|
| wood  | 东·春          | 立春—谷雨    | 肝·胆·角        |
| fire  | 南·夏          | 立夏—大暑    | 心·小肠·徵      |
| earth | 中·长夏        | 立秋—霜降    | 脾·胃·宫        |
| metal | 西·秋          | 寒露—立冬    | 肺·大肠·商      |
| water | 北·冬          | 大雪—大寒    | 肾·膀胱·羽      |

**整体观念的可执行归一化**：Agent 审校时校验 `node.phase` 在三尺度映射表中的一致性；不一致则退回 L4/L5 修订。

---

## 3. 三模时序引擎（与现实世界对应）

教材知识库不仅是文本，还绑定三套可计算模型：

### 3.1 训练模型 M_train（过去 50 年）

| 项 | 规格 |
|----|------|
| 时间窗 | 1976—2025（50 个太阳年） |
| 粒度 | 年 → 24 节气 → 72 物候 |
| 数据源 | **优先**国家气象 / 国家物候观测（离线快照入库；首期不依赖实时 API） |
| 用途 | 为知识点标注 **历史节律基线** `rhythm_baseline` |
| 产出 | `models/train/shidao-baseline-1976-2025.parquet` |

### 3.2 验证模型 M_valid（仿真未来 50 年）

| 项 | 规格 |
|----|------|
| 时间窗 | 2026—2075（50 个太阳年） |
| 方法 | 在甲子/五运六气周期约束下外推节气—物候序列 |
| 用途 | 检验教材知识在 **未观测未来** 上的自洽性 |
| 产出 | `models/valid/shidao-sim-2026-2075.parquet` |
| 门禁 | 章节定稿前，L3 学科主编确认关键节点在 M_valid 上无节律冲突 |

### 3.3 预测模型 M_predict（群体 → 个体）

| 项 | 规格 |
|----|------|
| 输入 | 个体：生辰/居住地/当前 shidao 时刻 + 四诊信息 |
| 中间 | 120 门学科索引上的 **多路径评分** |
| 输出 | 病证治疗或健康维护的 **最优学科—章节—叶子路径** Top-K |
| 用途 | 知识库终极应用：辨证论治的可计算化 |
| 产出 | `models/predict/patient-path-ranker/`（首期规则引擎，后期可 ML） |

```mermaid
flowchart LR
    subgraph RealWorld [现实世界对应]
        Past50[过去50年 节气物候]
        Future50[仿真未来50年]
        Patient[个体患者]
    end
    subgraph Models [三模引擎]
        M_train[M_train 训练]
        M_valid[M_valid 验证]
        M_predict[M_predict 预测]
    end
    subgraph KB [120门学科知识库]
        Tree[知识点搜索树]
        Index[discipline-index.yaml]
    end
    Past50 --> M_train --> Tree
    Future50 --> M_valid --> Tree
    Tree --> Index
    Index --> M_predict
    Patient --> M_predict
```

---

## 4. 120 门学科全量索引

### 4.1 结构

8 领域 × 15 门学科 = **120 门**（与院校 8 类专业设置对齐）。

索引文件：`ontology/discipline-index.yaml`（**全行业单一真相源**）

```yaml
version: 1
domains:
  - id: zhongyi
    label: 中医
    disciplines: [jichu-lilun, zhenduan-xue, ...]  # 15 门
  - id: zhongyao
    label: 中药
    disciplines: [...]
  # zhongzhen, tuina, gushang, kouqiang-wuguan, zhongxiyi-jiehe, zhongyiyao-zhineng
```

### 4.2 每门学科条目 schema

```yaml
- id: jichu-lilun
  label: 中医基础理论
  domain: zhongyi
  prerequisites: []
  enables: [zhenduan-xue, zhongyao-xue]
  volumes: 4                    # 篇章数（试点用 1）
  chapters_per_volume: 4
  teaching_levels: [ug, ms, phd]
  shidao_anchor_phases: [wood, fire, earth, metal, water]  # 学科覆盖的相位
  clinical_routes:              # 辨证论治入口标签
    - syndrome_pattern
    - health_maintenance
```

### 4.3 学科命名来源（已决）

- **不要求**与官方《中医药学科目录》逐字对齐。
- **部分引用**以 enrich 索引元数据（非 slug 硬性约束）：
  - **区域病证谱**：为每门学科附加 `regional_syndrome_tags`，支持地方病证偏好路由。
  - **国家自然基金学科分类**：为每门学科附加 `nsfc_codes[]`，便于科研层次（硕/博）与基金方向映射。
- slug 保持稳定英文 kebab-case；中文 `label` 可迭代修订。

### 4.4 120 门学科分配表（8×15）

| 领域 ID | 领域名 | 15 门学科（slug） |
|---------|--------|-------------------|
| `zhongyi` | 中医 | jichu-lilun, zhenduan-xue, bianzheng-lilun, bingli-xue, zangfu-bianzheng, liuqi-bianzheng, weiqi-yingxue, sanjiao-bianzheng, jingluo-xue, qigong-yangsheng, yiliao-gongwen, gudian-yiwen, linchuang-silu, fangji-peiwu, zhongyi-shiyong |
| `zhongyao` | 中药 | zhongyao-xue, yao用-linlin, zhongyao-paozhi, zhongyao-yanjiu, zhongyao-zhiji, fangji-xue, bencao-xue, zhongyao-huaxue, zhongyao-yao-li, minzu-yaoyong, zhongyao-linchuang, zhongyao-anquan, dongwu-yao, zhongyao-ziyuan, zhongyao-chuangxin |
| `zhongzhen` | 针灸 | jingluo-lilun, zhenjiu-lilun, zhenjiu-jishu, bainzheng-zhenjiu, tou-jiu, dian-zhen, er-zhen, moxibustion, zhenjiu-linchuang, jingjin-bianzheng, shijiu-lilun, gua-sha, zhenjiu-yanjiu, guoji-biaozhun, zhenjiu-anquan |
| `tuina` | 推拿 | tuina-lilun, tuina-shoufa, xiaoer-tuina, jinjie-tuina, neike-tuina, waike-tuina, gu-shang-tuina, kangfu-tuina, bianzheng-tuina, tuina-baojian, tuina-yanjiu, tuina-gongwen, tuina-anquan, tuina-linchuang, tuina-chuangxin |
| `gushang` | 骨伤 | gushang-lilun, zhengji-xue, jiegu-jiufu, jirou-jinmo, yaozhui-bing, guanjie-bing, guzhe-linchuang, chuangshang-gushang, yundong-sunshang, gushang-kangfu, gushang-shoushu, chuantong-gushang, gushang-yanjiu, gushang-anquan, gushang-chuangxin |
| `kouqiang-wuguan` | 口腔五官 | kouqiang-jichu, yachi-jibing, kouqiang-xiufu, erke-jibing, biyan-hou, yanke-jibing, mianbu-jingluo, kouqiang-zhongyi, wuguan-bianzheng, wuguan-shoushu, wuguan-kangfu, wuguan-yanjiu, wuguan-linchuang, wuguan-anquan, wuguan-baojian |
| `zhongxiyi-jiehe` | 中西医结合 | jiehe-lilun, jiehe-zhenduan, jiehe-neike, jiehe-waike, jiehe-fuchan, jiehe-erke, jiehe-zhongliu, jiehe-chuanran, jiehe-jizhen, jiehe-kangfu, jiehe-yanjiu, jiehe-lunwen, jiehe-linchuang-silu, jiehe-anquan, jiehe-chuangxin |
| `zhongyiyao-zhineng` | 中医药智能 | shuju-biaozhun, zhishi-tupu, fuzhu-zhenduan, fuzhu-chufang, yao物-zhineng, wenxian-wajue, linchuang-juece, jiankang-guanli, yuanwen-shuzihua, renji-jiaohu, zhiliang-kongzhi, zhishi-chanquan, zhongyi-llm, shidao-moxing, zhishiku-gongcheng |

> 学科名称可在 L1 行业主编首轮全量索引生成时微调，但 **120 槽位与 8 领域边界** 为硬性约束。

---

## 5. 五级智能体与全行业扩展

### 5.1 组织规模（稳态）

| 层级 | 数量 | 职责 |
|------|------|------|
| L1 行业主编 | 1 | 世道模型总纲、120 索引批准、跨领域归一化 |
| L2 领域主编 | 8 | 本领域认识论框架、15 门学科编排 |
| L3 学科主编 | 120 | 学科大纲、先修链、M_valid 节律审校 |
| L4 篇章主编 | 480 | 4 篇/学科，篇章叶子清单 |
| L5 章节作者 | 1920 | 4 章/篇，三级教学正文 + 知识点树 |

**试点阶段**：仅激活 L2(中医) → L3(中医基础理论) → L4(总论) → L5(阴阳学说) 单链；但 **L1 必须先产出完整 `discipline-index.yaml`**。

### 5.2 从样稿到全行业的三阶段扩展

```mermaid
flowchart TB
    P0[Phase 0 本体层<br/>世道模型+120索引+三模schema]
    P1[Phase 1 样稿链<br/>1领域1学科1篇章1章]
    P2[Phase 2 领域扩展<br/>中医15门学科]
    P3[Phase 3 全行业<br/>8领域120门并行]

    P0 -->     P1 --> P2 --> P3
    P1 -.->|可并行| P2
```

| 阶段 | 激活 Agent 数 | 产出 |
|------|---------------|------|
| **P0** | L1 + 工具链 | `ontology/*`, `models/*/schema`, 空索引 120 槽 |
| **P1** | L1→L5 单链 | 阴阳学说样稿 + 绑定 M_train 基线 |
| **P2** | L2(中医) 编排 15×L3 | 中医领域 15 门教材骨架 |
| **P3** | 8×L2 并行（Kanban） | 全行业 120 门知识库 |

**P1/P2 并行策略（已决）**：P2 **不必**等待 P1 人工审阅通过；P1 样稿链与 P2 中医 15 门骨架可并行启动，通过 **多轮迭代循环** 收敛质量。

### 5.4 地方适应性落地（平台参数）

多次迭代后，在平台环境配置中通过参数做 **区域落地**，无需改代码：

```yaml
# tcm-knowledge-base/platform-config.yaml（或 .hermes/config.yaml 的 tcm: 段）
tcm:
  region:
    id: cn-east-yangtze          # 区域标识
    climate_zone: humid-subtropical
    syndrome_spectrum: regional-east-yangtze   # 区域病证谱引用
  shidao:
    train_years: [1976, 2025]
    valid_years: [2026, 2075]
    data_source: cma-phenology-snapshot   # 国家气象/物候观测快照
  iteration:
    max_loops: 5                 # P1/P2 自动迭代轮次上限
    auto_advance_p2: true        # 不等待人工 gate
  nsfc_mapping: true             # 启用基金分类 enrich
```

L3 审校与 M_predict 路由读取 `region.*`，实现同一知识库在不同区域的参数化运行。

### 5.3 辨证论治：节律性检索算法（概要）

给定患者上下文 `P` 与病证 `S`：

1. **相位对齐**：计算 `P` 在当前 shidao 时刻的 `(macro, meso, micro)` 相位向量。
2. **偏差向量**：`Δ = P.phase - S.expected_phase`（来自 M_train 基线）。
3. **路径搜索**：在 120 门学科索引上，对每门学科的 knowledge-tree 执行带权搜索：
   - 边权 = 认识论路径长度 + 相位偏差惩罚 + 先修满足度
4. **输出**：Top-K `(discipline, chapter, leaf_urn, treatment_or_maintenance_plan)`。

此算法首期以 **规则 + 图搜索** 实现，不依赖深度学习。

---

## 6. 知识点搜索树（扩展）

### 6.1 节点必填字段

```yaml
id: string                    # URN 主体
label: string
type: leaf | concept | school_branch
morphology: root | trunk | branch | leaf   # 树形态（见 §6.3）
content_mode: canonical | reference        # 规范定义 | 引用（见 §6.4）
canonical_id: string                       # 全局唯一；reference 节点可省略
ref_target: string                         # content_mode=reference 时必填
epistemic_fingerprint: string              # SHA256(normalize_key + core_definition)
phase: wood|fire|earth|metal|water
scale: macro|meso|micro
shidao_bindings:              # 与现实世界对应
  - shidao: "2024-JQ05-WH018"
    model: train|valid
    rhythm_value: float       # 物候强度/运气偏差等
schools: [path-neijing, ...]
prerequisites: [urn, ...]
normalize_key: "phase:wood"   # 跨尺度归一化键
rhythm_signature:             # 辨证论治用
  period: solar_year|jiazi_60|day
  amplitude: float
  phase_offset: float
teaching_levels:
  ug: { bloom, hours, grad_project_hook }
  ms: { bloom, thesis_hook }
  phd: { bloom, publication_hook }
```

### 6.2 多流派 = 多路径（不变）

试点章节保留 3 条认识论路径；全行业扩展时 L3 学科主编为每学科注册默认路径集。

### 6.3 树形态：根—干—枝—叶（认识论分层）

知识结构树在认识论上分为四态，对应搜索树的层级分布：

| 形态 | `morphology` | 认识论角色 | 分布约束 |
|------|--------------|------------|----------|
| **根** | `root` | 篇章/章节认识论起点（宏观相位锚） | 每棵树 **1 个主根**；跨树 **根↔根** 以 `normalize_key` 对齐 |
| **干** | `trunk` | 学科内主脉（认识论主干） | 仅接在根下；每主根 ≥1 干 |
| **枝** | `branch` | 概念簇 / 流派分叉 | 接在干或枝下；`school_branch` 必为枝态 |
| **叶** | `leaf` | 可检索最小知识单元 | 仅作终端；每条搜索路径须落到叶 |

**根根对应**：120 门学科全局语料中，凡 `morphology=root` 且 `normalize_key` 相同者，须指向同一 `canonical_id`，或通过 `content_mode: reference` + `ref_target` 引用，禁止重复定义认识论根。

### 6.4 认识论去重与可引用

| 规则 | 说明 |
|------|------|
| **canonical（规范定义）** | 全局唯一 `canonical_id`；正文只存一处 |
| **reference（引用）** | `content_mode: reference`，`ref_target` 指向 canonical URN；允许跨章/跨学科引用 |
| **禁止** | 同一 `(scale, phase, epistemic_fingerprint)` 出现第二份 canonical 正文 |
| **指纹** | `epistemic_fingerprint = SHA256(normalize_key + core_definition)` |

全局注册表：`ontology/canonical-knowledge-registry.yaml`（所有 canonical 叶的索引）。

### 6.5 TreePathValidator 审阅 Subagent（R_tree）

独立于 L1–L5 的 **验证式自动审阅 Subagent**，在每次迭代与 L4/L5 定稿前运行。

```mermaid
flowchart LR
    L5[L5 章节作者] --> Tree[knowledge-tree.json]
    Tree --> Script[validate_tree_morphology.py]
    Script -->|FAIL| R_tree[R_tree Subagent]
    Script -->|PASS| Gate[定稿门禁]
    R_tree --> Fix[修订建议 / delegate L5]
    Fix --> Tree
    R_tree -->|PASS| Gate
```

**R_tree 职责**（「根根、干枝、枝叶」分布对应审阅）：

1. **根根**：跨树 root 节点的 `normalize_key` ↔ `canonical_id` 一致性；缺引用则报 `ROOT_MISMATCH`。
2. **干枝**：干仅挂枝/干；枝不得为空壳（无子且无 `ref_target`）；流派路径从干出发必可达枝。
3. **枝叶**：叶仅作终端；每条 `school` 搜索路径（根→…→叶）完整且叶态合法；无 orphan 枝/叶。
4. **路径验证**：对每条注册路径做 DFS/BFS，输出 `path_coverage_report`；未覆盖叶报 `PATH_GAP`。
5. **认识论去重**：扫描全局 registry，发现重复 canonical 报 `EPISTEMIC_DUPLICATE`；建议改为 `reference`。
6. **跨 120 学科**：合并 P1/P2 已产出树，检查全局 `canonical_id` 冲突。

**触发时机**：

| 时机 | 调用方 |
|------|--------|
| L5 提交后 | Skill 自动跑脚本；FAIL 则 `delegate_task` → R_tree |
| `run_iteration.py` 每轮 | 与 M_valid、rank 并列 |
| P2 批量骨架 | 对 stub 树做形态校验（允许 `reference` 占位） |

**R_tree 输出**：`tree-path-review.yaml`

```yaml
review_id: R-tree-20260630-001
status: fail | pass
checks:
  root_root_alignment: { pass: false, items: [...] }
  trunk_branch_distribution: { pass: true }
  branch_leaf_distribution: { pass: false, items: [...] }
  search_path_coverage: { pass: true, uncovered_leaves: [] }
  epistemic_deduplication: { pass: true, duplicates: [] }
actions:
  - type: convert_to_reference
    node_id: "..."
    ref_target: "tcm://zhongyi/jichu-lilun/..."
```

**Hermes 映射**：`delegate_task(goal="TreePathValidator review", context=脚本 JSON 报告 + 树全文 + registry, toolsets=["file"])`

**平台参数**（`platform-config.yaml`）：

```yaml
tcm:
  tree_validator:
    enabled: true
    subagent_on_fail: true
    morphology_levels: [root, trunk, branch, leaf]
    dedupe_mode: canonical_ref
    global_scan: true          # 跨 120 学科扫描 canonical
```

---

## 7. Hermes 实现架构

### 7.1 仓库布局

```
f:\TcmP\
├── docs/superpowers/specs/          # 本设计文档
├── tcm-knowledge-base/
│   ├── ontology/
│   │   ├── wuxing-scale-matrix.yaml
│   │   ├── discipline-index.yaml    # 120 门全量
│   │   ├── canonical-knowledge-registry.yaml  # 全局规范叶注册
│   │   └── shidao-calendar/         # 节气物候日历数据
│   ├── models/
│   │   ├── train/
│   │   ├── valid/
│   │   └── predict/
│   ├── domains/                     # 8 领域
│   │   └── zhongyi/
│   │       └── jichu-lilun/
│   │           └── zonglun/
│   │               └── yinyang/     # Phase 1 样稿
│   └── pilot-manifest.yaml
└── .hermes/skills/tcm-book-workflow/
    ├── SKILL.md
    └── references/                  # L1-L5 + R_tree Agent 规范
```

### 7.2 Skill 阶段门禁

| 阶段 | 触发 | 通过条件 |
|------|------|----------|
| P0-L1 | `/tcm-book-workflow init` | 120 索引 + 世道模型 YAML 完整 |
| P1-chain | `/tcm-book-workflow pilot yinyang` | 样稿三级正文 + tree + M_train 绑定 + **R_tree PASS** |
| P2-domain | `/tcm-book-workflow domain zhongyi` | 15 门学科骨架 |
| P3-full | `/tcm-book-workflow all` | Kanban 编排 8 领域 |

### 7.3 技术栈

- **编排**：Hermes Skill + `delegate_task`（P0–P1）；P3 叠加 Kanban Dispatcher
- **存储**：YAML/JSON/Markdown + Parquet（时序模型）
- **搜索**：NetworkX 或自研图索引（知识点树 + 120 学科路由）

---

## 8. Phase 1 样稿试点（不变锚点）

| 维度 | 值 |
|------|-----|
| 领域 | 中医 (`zhongyi`) |
| 学科 | 中医基础理论 (`jichu-lilun`) |
| 篇章 | 总论 (`zonglun`) |
| 章节 | 阴阳学说 (`yinyang`) |

**新增约束（相对初版）**：

1. L1 在 L5 启动前 **必须先完成** `discipline-index.yaml`（120 槽）。
2. 样稿 `knowledge-tree.json` 中每个叶子须含 `normalize_key` + `shidao_bindings`(≥1 条 M_train)。
3. L3 审校须跑 M_valid 脚本，输出 `validation-report.yaml`。

---

## 9. 成功标准

### Phase 1（样稿）

- [ ] 120 门学科索引文件存在且 8×15 槽位完整
- [ ] 阴阳学说三级正文 + 知识点树（≥15 叶子，3 条流派路径）
- [ ] 世道模型：所有叶子 `phase` 在三尺度矩阵中可归一化
- [ ] M_train：≥50 个 shidao 时刻绑定
- [ ] M_predict 规则引擎：输入 mock 患者，返回 ≥3 条跨学科路径
- [ ] **R_tree**：根根/干枝/枝叶分布 PASS；无认识论重复 canonical（引用除外）

### Phase 3（全行业）

- [ ] 120 门学科均有四级骨架（篇章+章节标题）
- [ ] 核心临床学科（≥30 门）有完整叶子树
- [ ] 个体路径推荐覆盖 8 领域

---

## 10. 非目标（首期）

- 自动 PDF/Word 排版
- 深度学习预测模型（M_predict 首期仅规则）
- 实时接入国家气象 API（首期使用国家气象/物候观测 **离线快照** 入库）
- 1920 章全量正文一次生成

---

## 11. 已决事项（2026-06-30）

| 议题 | 决策 |
|------|------|
| 120 门学科 slug | 不需官方目录逐字对齐；部分引用 **区域病证谱** + **国家自然基金学科分类** enrich |
| M_train 数据源 | **优先**国家气象 / 物候观测（离线快照） |
| P1→P2 门禁 | **无人工审阅 gate**；P1/P2 可并行，多轮迭代 + `platform-config.yaml` 区域参数落地 |

---

## Spec Self-Review（内审）

- [x] 无未决 TBD
- [x] 世道模型与三模引擎、120 索引、五级 Agent 相互一致
- [x] 样稿→全行业扩展路径清晰，Scope 可分 Phase 交付
- [x] 「整体观念归一化」「辨证论治节律性」均有可执行定义
