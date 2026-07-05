"""规则集：lint / doctor 共享的规范约束。

DRY: 所有规范在此一份代码里定义；lint 只读，doctor 会修补。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional


# —— Disclaimer 必要片段 ——
DISCLAIMER_FRAGMENTS = [
    "WorkBuddy 平台官方渠道",
    "以普通对话方式生成",
    "未使用破解安装包",
    "不保证与 WorkBuddy 原版",
]

# —— Skill 目录 slug 正则 ——
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*-skills$")

# —— Frontmatter 必要字段 ——
FRONTMATTER_REQUIRED = ("name", "description")

# —— 主理人 SKILL.md 必要章节 ——
LEAD_REQUIRED_HEADINGS = {
    "概述": re.compile(r"^##?\s+(概述|About|Overview)\b"),
    "团队成员": re.compile(r"^##?\s+(团队成员|团队结构|Team|Members)"),
    "工作流": re.compile(r"^##?\s+(工作流|SOP|阶段|Workflow|Phases)"),
    "使用": re.compile(r"^##?\s+(使用|Usage|如何使用|Quickstart)"),
}

# —— 目录内必须的文件 ——
DIR_REQUIRED_FILES = ("README.md", "DISCLAIMERFragments")


@dataclass
class Violation:
    file: Path
    slug: str
    code: str  # 机器可读的违规编码
    message: str  # 人类可读
    hint: str
    fixable: bool = False  # doctor 能否自动修复


@dataclass
class LintReport:
    target: Path
    violations: List[Violation] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.violations

    def add(self, *args, **kwargs):
        self.violations.append(Violation(*args, **kwargs))


def frontmatter_of(md: Path) -> Optional[dict]:
    try:
        text = md.read_text(encoding="utf-8")[:4000]
    except OSError:
        return None
    m = re.match(r"---\n(.*?)\n(?:---|\.\.\.)\n", text, re.S)
    if not m:
        return None
    import yaml  # 延迟导入；失败则 frontmatter 不参与检查

    try:
        data = yaml.safe_load(m.group(1))
        return data if isinstance(data, dict) else None
    except yaml.YAMLError:
        return None


def headings_of(md: Path) -> List[str]:
    try:
        lines = md.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    return [ln.strip() for ln in lines if re.match(r"^#{1,3}\s+", ln)]


def lint_dir(dir_path: Path) -> LintReport:
    """对一个 skill 目录跑所有规则。"""
    report = LLintReport = LintReport(target=dir_path)
    name = dir_path.name

    # 1) 目录 slug
    if not SLUG_RE.match(name):
        report.add(
            dir_path, name,
            "dir/bad-slug",
            f"目录 '{name}' 不匹配 ^[a-z0-9]+(-[a-z0-9]+)*-skills$",
            "重命名为 kebab-case 且以 -skills 结尾",
            fixable=False,
        )

    # 2) README.md
    readme = dir_path / "README.md"
    if not readme.exists():
        report.add(
            readme, name,
            "dir/missing-readme",
            "缺少 README.md",
            "运行 skillscreator doctor <path> 自动生成",
            fixable=True,
        )
    else:
        text = readme.read_text(encoding="utf-8")
        missing = [f for f in DISCLAIMER_FRAGMENTS if f not in text]
        if missing:
            report.add(
                readme, name,
                "readme/missing-disclaimer",
                f"README.md 缺少 disclaimer 片段: {missing[:2]}…",
                "在 README.md 顶部插入标准 disclaimer",
                fixable=True,
            )

    # 3) 寻找主理人 SKILL.md
    lead = _find_lead(dir_path)
    if lead is None:
        report.add(
            dir_path / "<lead?>", name,
            "dir/missing-lead",
            "未找到主理人 SKILL.md（没匹配到 *team-lead* / *lead* / lead.md）",
            "在根目录放置一份 *team-lead.md",
            fixable=False,
        )
    else:
        headings = headings_of(lead)
        for label, re_ in LEAD_REQUIRED_HEADINGS.items():
            if not any(re_.match(h) for h in headings):
                report.add(
                    lead, name,
                    f"lead/missing-{label}",
                    f"主理人 SKILL.md 缺少章节: {label}",
                    f"添加 '## {label}' 章节",
                    fixable=True,
                )

        if _has_yaml():
            fm = frontmatter_of(lead)
            if fm is None:
                report.add(
                    lead, name,
                    "lead/missing-frontmatter",
                    "主理人 SKILL.md 缺少 frontmatter 块 (--- … ---)",
                    "在顶部插入 frontmatter，至少含 name / description",
                    fixable=True,
                )
            else:
                for req in FRONTMATTER_REQUIRED:
                    if req not in fm:
                        report.add(
                            lead, name,
                            "lead/missing-fm-field",
                            f"frontmatter 缺少必填字段: {req}",
                            f"在 frontmatter 中添加 '{req}: …'",
                            fixable=True,
                        )

    return report


def _find_lead(dir_path: Path) -> Optional[Path]:
    """启发式：找主理人 SKILL.md。"""
    # 1) 根目录 *team-lead*
    for pat in ("*team-lead*.md", "*team_lead*.md"):
        found = list(dir_path.glob(pat))
        if found:
            return min(found, key=lambda p: len(p.name))
    # 2) 根目录 *lead* 但非 README
    for p in dir_path.glob("*-lead.md"):
        return p
    for p in dir_path.glob("*lead*"):
        if p.is_file() and p.suffix == ".md" and p.name != "README.md":
            return p
    # 3) 子目录里找
    for sub in sorted(p for p in dir_path.iterdir() if p.is_dir() and not p.name.startswith(".")):
        for pat in ("*team-lead*.md", "*team_lead*.md", "*lead.md", "SKILL.md"):
            found = list(sub.glob(pat))
            if found:
                return min(found, key=lambda p: len(p.name))
    return None


def _has_yaml() -> bool:
    try:
        import yaml  # noqa: F401
        return True
    except ImportError:
        return False
