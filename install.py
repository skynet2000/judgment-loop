#!/usr/bin/env python3
"""judgment-loop 集合安装器：把 skills/ 下的三个技能一次性装进目标 Agent。

用法示例：
    python install.py                          # 自动检测本机 Agent，安装到用户级 skills 目录
    python install.py -a workbuddy             # 只装到 WorkBuddy (~/.workbuddy/skills)
    python install.py -a claude --scope project  # 装到当前项目的 .claude/skills
    python install.py -a workbuddy,claude      # 一次装到多个 Agent
    python install.py --dest ./my-skills       # 装到任意自定义目录
    python install.py --list                   # 只列出仓库里的技能
    python install.py --dry-run                # 预览将要写入的位置
    python install.py -a workbuddy --uninstall # 卸载
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
SKILLS_SRC = REPO_ROOT / "skills"

# user: 用户级目录（相对 ~）；project: 项目级目录（相对当前工作目录）
AGENTS = {
    "workbuddy": {
        "label": "WorkBuddy",
        "user": "~/.workbuddy/skills",
        "project": ".workbuddy/skills",
    },
    "claude": {
        "label": "Claude Code",
        "user": "~/.claude/skills",
        "project": ".claude/skills",
    },
    "codebuddy": {
        "label": "CodeBuddy",
        "user": "~/.codebuddy/skills",
        "project": ".codebuddy/skills",
    },
    "agents": {
        "label": "通用 Agent (Codex / Cursor / OpenCode 等)",
        "user": "~/.agents/skills",
        "project": ".agents/skills",
    },
}
DEFAULT_AGENT = "workbuddy"
SKIP_NAMES = {"__pycache__", ".git", ".DS_Store", "Thumbs.db"}


def fail(message: str) -> "NoReturn":  # type: ignore[name-defined]
    print(f"错误: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_skill_name(skill_md: Path) -> str:
    """读取 SKILL.md YAML frontmatter 里的 name 字段。"""
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---"):
        fail(f"{skill_md} 缺少 YAML frontmatter")
    end = text.find("\n---", 3)
    if end == -1:
        fail(f"{skill_md} 的 frontmatter 没有闭合")
    for line in text[3:end].splitlines():
        if line.strip().startswith("name:"):
            return line.split(":", 1)[1].strip().strip("\"'")
    fail(f"{skill_md} 的 frontmatter 缺少 name 字段")


def discover_skills() -> list[tuple[str, Path]]:
    """发现 skills/<name>/SKILL.md，并校验目录名与 frontmatter name 一致。"""
    if not SKILLS_SRC.is_dir():
        fail(f"找不到技能目录: {SKILLS_SRC}")
    found: list[tuple[str, Path]] = []
    for entry in sorted(SKILLS_SRC.iterdir()):
        skill_md = entry / "SKILL.md"
        if not entry.is_dir() or not skill_md.is_file():
            continue
        name = read_skill_name(skill_md)
        if name != entry.name:
            fail(f"{skill_md} 的 name={name!r} 与目录名 {entry.name!r} 不一致")
        found.append((name, entry))
    if not found:
        fail(f"{SKILLS_SRC} 下没有找到任何 <name>/SKILL.md")
    return found


def resolve_dest(agent: str, scope: str, dest: str | None) -> Path:
    if dest:
        return Path(dest).expanduser().resolve()
    spec = AGENTS[agent]
    raw = spec["user"] if scope == "user" else spec["project"]
    if raw.startswith("~"):
        return Path(raw).expanduser()
    return (Path.cwd() / raw).resolve()


def agent_root(agent: str) -> Path:
    """用于自动检测：user 目录的上两级（如 ~/.workbuddy）。"""
    dest = Path(AGENTS[agent]["user"]).expanduser()
    return dest.parent


def detect_agents() -> list[str]:
    detected = [name for name in AGENTS if agent_root(name).exists()]
    return detected or [DEFAULT_AGENT]


def parse_agents(values: list[str] | None) -> tuple[list[str], bool]:
    """返回 (agents, auto_detected)。"""
    if not values:
        return detect_agents(), True
    agents: list[str] = []
    for value in values:
        for part in value.split(","):
            part = part.strip().lower()
            if not part:
                continue
            if part == "all":
                for name in AGENTS:
                    if name not in agents:
                        agents.append(name)
                continue
            if part not in AGENTS:
                fail(f"未知 Agent: {part}，可选: {', '.join(AGENTS)} 或 all")
            if part not in agents:
                agents.append(part)
    if not agents:
        fail("没有指定有效的 Agent")
    return agents, False


def remove_path(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def install_skills(dest: Path, skills: list[tuple[str, Path]], dry_run: bool) -> int:
    print(f"  目标目录: {dest}")
    for name, src in skills:
        target = dest / name
        existed = target.exists() or target.is_symlink()
        action = "update " if existed else "install"
        if dry_run:
            print(f"    [{action}] {name}  -> {target}")
            continue
        dest.mkdir(parents=True, exist_ok=True)
        if existed:
            remove_path(target)
        shutil.copytree(src, target, ignore=shutil.ignore_patterns(*SKIP_NAMES))
        print(f"    [{action}] {name}  -> {target}{'  (已覆盖旧版本)' if existed else ''}")
    return len(skills)


def uninstall_skills(dest: Path, skills: list[tuple[str, Path]], dry_run: bool) -> int:
    print(f"  目标目录: {dest}")
    removed = 0
    for name, _ in skills:
        target = dest / name
        if not (target.exists() or target.is_symlink()):
            print(f"    [skip   ] {name}  (未安装)")
            continue
        if not dry_run:
            remove_path(target)
        print(f"    [remove ] {name}  -> {target}")
        removed += 1
    return removed


def main() -> int:
    parser = argparse.ArgumentParser(
        description="把 judgment-loop 的三个技能一次性安装到 Agent 的 skills 目录。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-a", "--agent", action="append", metavar="AGENT",
        help=f"目标 Agent，可重复或逗号分隔: {', '.join(AGENTS)}，all 表示全部；缺省自动检测",
    )
    parser.add_argument(
        "--scope", choices=("user", "project"), default="user",
        help="user=用户级（默认），project=当前项目级",
    )
    parser.add_argument("--dest", metavar="DIR", help="自定义安装目录（直接放三个技能子目录）")
    parser.add_argument("-l", "--list", action="store_true", help="列出仓库中的技能与安装位置后退出")
    parser.add_argument("--dry-run", action="store_true", help="不写磁盘，只打印将执行的动作")
    parser.add_argument("--uninstall", action="store_true", help="从目标目录移除三个技能")
    args = parser.parse_args()

    skills = discover_skills()
    names = ", ".join(name for name, _ in skills)

    if args.list:
        print(f"仓库技能 ({len(skills)}): {names}")
        for name, src in skills:
            print(f"  {name:<12} {src / 'SKILL.md'}")
        print("安装位置:")
        for agent, spec in AGENTS.items():
            dest = Path(spec["user"]).expanduser()
            print(f"  {agent:<10} {spec['label']}  用户级: {dest}  项目级: {spec['project']}")
        return 0

    print(f"judgment-loop 集合安装器 | {len(skills)} 个技能: {names}")

    agents: list[str]
    if args.dest:
        agents = []
        destinations = [(None, resolve_dest("", args.scope, args.dest))]
    else:
        agents, auto = parse_agents(args.agent)
        if auto:
            print(f"  自动检测到: {', '.join(agents)}（可用 -a 显式指定）")
        destinations = [(a, resolve_dest(a, args.scope, None)) for a in agents]

    total = 0
    for agent, dest in destinations:
        if agent is not None:
            scope_label = "用户级" if args.scope == "user" else "项目级"
            print(f"\n[{agent}] {AGENTS[agent]['label']} · {scope_label}{' · 预览' if args.dry_run else ''}")
        else:
            print(f"\n[自定义目录]{' · 预览' if args.dry_run else ''}")
        if args.uninstall:
            total += uninstall_skills(dest, skills, args.dry_run)
        else:
            total += install_skills(dest, skills, args.dry_run)

    verb = "卸载" if args.uninstall else "安装"
    suffix = "（预览，未写入磁盘）" if args.dry_run else ""
    print(f"\n完成：{verb} {total} 项{suffix}。")
    if not args.uninstall and not args.dry_run:
        print("下一步：新开一个对话，输入 /principles、/scorecard 或 /verify-idea 手动触发。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
