# judgment-loop

> 复制判断力，而不是复制流程。

一套让 Agent 按**你的取舍标准、验收标准、证据标准**自主工作的三件套 skill，整个仓库即一个可一次性安装的 skill 集合。

思路来源：Grok Bot 工程师 Lauren Tan（[@poteto](https://x.com/poteto)，社区称「土豆姐」）在 2026-12-29 分享的三个基础 skill —— `/design-principles`、`/project-goals`、`/empirical-research`，以及她的预判：到 2027 年，Agent 要更高程度自主，可能只需要这三个基础模块。

本仓库是**按此思路重写并重命名**的自用版本：内容结构参考公开分享，措辞与模板为本仓库独立整理，不代表原作者原文。

## 核心想法

多数人搭 Agent 的方式是把自己的流程打包进去：什么时候搜索、什么时候调工具，一步步写清楚。
这套 skill 换了个方向：不复刻操作步骤，而是复刻**品味、取舍标准、风险偏好、成功标准**。

前期必然人在回路。你持续校准、纠正判断偏差；随着三份文件沉淀，Agent 逐渐对齐你的思考方式。

## 三个 skill

| Skill | 回答的问题 | 文件 |
|---|---|---|
| `/principles` | 遇到选择时，选哪一个？ | `skills/principles/SKILL.md` |
| `/scorecard` | 做到什么程度才算合格？ | `skills/scorecard/SKILL.md` |
| `/verify-idea` | 这个需求值不值得做？ | `skills/verify-idea/SKILL.md` |

三个 skill 都标记了 `disable-model-invocation: true`：**只在你手动触发时加载**，平时不占 token、不污染上下文。安装时以 `skills/` 为唯一来源，三个目录一次全部装好。

## 闭环

```
新需求/想法 ──▶ /verify-idea ──▶ 决策备忘录（上线 / 拒绝 / 小范围实验）
                    ▲   ▲                    │
        /principles ┘   └ /scorecard         ├─▶ 交付 + 证据核验 ──▶ 校准反馈 ──▶ /scorecard
                    │                        │
                    └──── 发现新权衡标准 ─────┘
```

原则定取舍，目标定验收，实证检验新想法。三者互相修补，形成可自检的循环。

## 一键安装

任选一种方式，**三个 skill 一次装完**。

### 方式一：WorkBuddy / Claude Code / CodeBuddy / 通用目录（克隆后一条命令）

需要本机有 Python 3.8+，不依赖网络安装包：

```bash
git clone https://github.com/skynet2000/judgment-loop.git
cd judgment-loop
python install.py
```

`install.py` 会自动检测本机已有的 Agent，把三个 skill 复制到对应的用户级 `skills/` 目录；不放心可以先 `--dry-run` 预览。

```bash
python install.py --list                      # 只看仓库里有哪些 skill、各装到哪
python install.py --dry-run                   # 预演，不写磁盘
python install.py -a workbuddy                # 只装到 WorkBuddy
python install.py -a claude -a workbuddy      # 指定多个 Agent（也可写 -a claude,workbuddy）
python install.py -a claude --scope project   # 装到当前项目的 .claude/skills
python install.py --dest D:\my-skills         # 装到任意自定义目录
python install.py -a workbuddy --uninstall    # 卸载三个 skill
```

各 Agent 对应的安装目录：

| `-a` | Agent | 用户级（默认 `--scope user`） | 项目级（`--scope project`） |
|---|---|---|---|
| `workbuddy` | WorkBuddy | `~/.workbuddy/skills/` | `.workbuddy/skills/` |
| `claude` | Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| `codebuddy` | CodeBuddy | `~/.codebuddy/skills/` | `.codebuddy/skills/` |
| `agents` | 通用（Codex / Cursor / OpenCode 等） | `~/.agents/skills/` | `.agents/skills/` |

每个 skill 装成独立的 `<name>/SKILL.md` 目录，覆盖安装会先移除旧目录，不会留下残留文件。

### 方式二：Claude Code 插件市场（仓库本身也是插件）

```text
/plugin marketplace add skynet2000/judgment-loop
/plugin install judgment-loop@judgment-loop
```

安装后三个技能随插件一起加载，调用时带插件命名空间：`/judgment-loop:principles`、`/judgment-loop:scorecard`、`/judgment-loop:verify-idea`。

仓库内置 `.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`，`source` 指向仓库根目录；`.codebuddy-plugin/plugin.json` 与 `ai.workbuddy/` 则是同一份内容的 WorkBuddy（Agent Plugins 1.0.0）插件清单。

### 方式三：通用 skills CLI（支持 70+ Agent）

```bash
# 先看仓库里有哪些 skill
npx skills add skynet2000/judgment-loop --list

# 三个一次装完（全局装到 Claude Code；Agent 名可用 claude-code / codex / cursor / opencode 等）
npx skills add skynet2000/judgment-loop --skill '*' -g -a claude-code -y

# 或交互式：自己选 Agent 和 scope，默认装到当前项目
npx skills add skynet2000/judgment-loop
```

更新与卸载同样走这个 CLI：`npx skills update`、`npx skills remove principles scorecard verify-idea`。

### 方式四：手动复制 / 直接贴给 Agent

把 `skills/` 下的三个目录原样复制到目标 Agent 的 `skills/` 目录即可（保持 `skills/<name>/SKILL.md`）。
或把 `SKILL.md` 内容直接发给 Agent，并说：
「用 5 个问题采访我关于这个仓库的情况，然后写出这份 SKILL.md。」

### 装好了怎么确认

```bash
npx skills list -g            # 应能看到 principles / scorecard / verify-idea
ls ~/.workbuddy/skills        # 或直接看目录：三个 skill 目录齐全
```

然后新开一个对话，输入 `/principles`（Claude Code 插件方式用 `/judgment-loop:principles`）即可触发。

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
├── install.py                       # 一键安装脚本：三个 skill 一起装到目标 Agent
├── skills/                          # 唯一内容来源（每个子目录一个 skill）
│   ├── principles/SKILL.md          # 决策标尺
│   ├── scorecard/SKILL.md           # 成功标准
│   └── verify-idea/SKILL.md         # 实证检验
├── .claude-plugin/                  # Claude Code 插件与市场清单
│   ├── plugin.json
│   └── marketplace.json
├── .codebuddy-plugin/plugin.json    # WorkBuddy / Agent Plugins 1.0.0 插件清单
├── ai.workbuddy/assets/icon.svg     # WorkBuddy 插件图标
├── calibration/
│   ├── decision-log.md              # 人工裁决记录（原则的证据来源）
│   └── blind-tests.md               # 历史决策盲测
└── examples/
    └── decision-memo.md             # 决策备忘录模板
```

## 一条反直觉提醒

**自然语言规则是负债。** 仓库里大量写给 Agent 看的规则文档，往往在拉低表现。
能被类型、lint、测试强制的约束，优先写进代码；留在文档里的规则，也要用对照实验验证——拿同一个真实任务对比「全部规则 / 精简规则 / 零规则」，不比零规则更好用的文字，直接删。

## 许可

MIT
