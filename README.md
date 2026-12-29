# judgment-loop

> 复制判断力，而不是复制流程。

一套让 Agent 按**你的取舍标准、验收标准、证据标准**自主工作的三件套 skill。

思路来源：Grok Bot 工程师 Lauren Tan（[@poteto](https://x.com/poteto)，社区称「土豆姐」）在 2026-12-29 分享的三个基础 skill —— `/design-principles`、`/project-goals`、`/empirical-research`，以及她的预判：到 2027 年，Agent 要更高程度自主，可能只需要这三个基础模块。

本仓库是**按此思路重写并重命名**的自用版本：内容结构参考公开分享，措辞与模板为本仓库独立整理，不代表原作者原文。

## 核心想法

多数人搭 Agent 的方式是把自己的流程打包进去：什么时候搜索、什么时候调工具，一步步写清楚。
这套 skill 换了个方向：不复刻操作步骤，而是复刻**品味、取舍标准、风险偏好、成功标准**。

前期必然人在回路。你持续校准、纠正判断偏差；随着三份文件沉淀，Agent 逐渐对齐你的思考方式。

## 三个 skill

| Skill | 回答的问题 | 文件 |
|---|---|---|
| `/principles` | 遇到选择时，选哪一个？ | `.agents/skills/principles/SKILL.md` |
| `/scorecard` | 做到什么程度才算合格？ | `.agents/skills/scorecard/SKILL.md` |
| `/verify-idea` | 这个需求值不值得做？ | `.agents/skills/verify-idea/SKILL.md` |

## 闭环

```
新需求/想法 ──▶ /verify-idea ──▶ 决策备忘录（上线 / 拒绝 / 小范围实验）
                    ▲   ▲                    │
        /principles ┘   └ /scorecard         ├─▶ 交付 + 证据核验 ──▶ 校准反馈 ──▶ /scorecard
                    │                        │
                    └──── 发现新权衡标准 ─────┘
```

原则定取舍，目标定验收，实证检验新想法。三者互相修补，形成可自检的循环。

## 安装

三份 skill 均标记 `disable-model-invocation: true`：**只在你手动触发时加载**，平时不占 token、不污染上下文。

**方式一：作为项目 skill（推荐）**
把 `.agents/skills/` 复制到你的项目根目录，或把本仓库作为子模块引入。

**方式二：全局安装**
把三份 `SKILL.md` 复制到你的 Agent 全局 skill 目录，例如 `~/.workbuddy/skills/` 或 `~/.claude/skills/`，各自保持 `<name>/SKILL.md` 的目录结构。

**方式三：直接贴给 Agent**
把 `SKILL.md` 内容发给 Claude Code / Codex / Grok Bot 等，并说：
「用 5 个问题采访我关于这个仓库的情况，然后写出这份 SKILL.md。」

## 落地第一步：把原则填出来

不要凭空写原则，用证据生成：

> 读我最近 100 条提交。我一贯对什么说是、对什么说不？
> 写成 5 条原则，每条附上证明它的提交。

然后让 Agent 按 `/principles` 的五节结构整理，你来校对。

## 校准流程

1. **填真实内容**：把三份文件里的 `[...]` 占位符换成可判定的具体条目。空着等于没有。
2. **记录裁决**：每次人工纠正写进 `calibration/decision-log.md`，标注命中的原则或缺失的原则。
3. **补丁而非口头**：同一类纠正出现第二次 → 转成 lint 规则或不变量，写进文件。
4. **盲测**：`calibration/blind-tests.md` 里隐藏若干历史决策，看 Agent 判断是否与你一致。
5. **逐步放行**：一致率稳定后，在 `/scorecard` 里逐个子系统放开自主执行，不一次性全放。

## 目录

```
judgment-loop/
├── README.md
├── .agents/skills/
│   ├── principles/SKILL.md      # 决策标尺
│   ├── scorecard/SKILL.md       # 成功标准
│   └── verify-idea/SKILL.md     # 实证检验
├── calibration/
│   ├── decision-log.md          # 人工裁决记录（原则的证据来源）
│   └── blind-tests.md           # 历史决策盲测
└── examples/
    └── decision-memo.md         # 决策备忘录模板
```

## 一条反直觉提醒

**自然语言规则是负债。** 仓库里大量写给 Agent 看的规则文档，往往在拉低表现。
能被类型、lint、测试强制的约束，优先写进代码；留在文档里的规则，也要用对照实验验证——拿同一个真实任务对比「全部规则 / 精简规则 / 零规则」，不比零规则更好用的文字，直接删。

## 许可

MIT
