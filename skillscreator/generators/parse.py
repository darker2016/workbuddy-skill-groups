"""解析器：从用户输入提取团队元信息。"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class ParsedIdea:
    raw: str
    team_name: str
    lead_name: str
    lead_role: str
    description: str
    category: str
    complexity: int  # 1-5
    trigger_words: List[str] = field(default_factory=list)
    owner_hint: str = "TODO: 维护人"


@dataclass
class Template:
    name: str
    category: str
    description: str


# 简易分类启发
CATEGORY_KEYWORDS = {
    "investment": "投 投资 金融 炒股 基金 股票 估值 投研 期货".split(),
    "content": "写 文案 内容 宣传 创作 稿 文 书 脚本".split(),
    "engineering": "开发 工程 代码 前端 后端 网站 应用 系统 部署 dev".split(),
    "legal": "法 律 合规 合同 案 规".split(),
    "education": "教育 教学 学 生 考试 课 题 备考 选刊".split(),
    "marketing": "营销 推广 品牌 seo sem 渠道 传播".split(),
    "research": "研究 调研 论文 综述 查 分析".split(),
    "design": "设计 视觉 品牌 画 图 ppt 界面 ui".split(),
}


CATEGORY_DEFAULTS = {
    "investment":      ("投研专家团", "贺知衡", "基金经理"),
    "content":         ("内容创作专家团", "司远", "创意制片人"),
    "engineering":     ("软件工程专家团", "齐构成", "技术总监"),
    "legal":           ("法律咨询团", "林律师", "首席法律顾问"),
    "education":       ("教育备考团", "徐清楚", "学科总监"),
    "marketing":       ("营销战役团", "方远", "营销总监"),
    "research":        ("深度研究团", "陈言", "首席研究员"),
    "design":          ("设计原型团", "方思", "设计总监"),
    "general":         ("综合专家团", "何执舟", "团队主理"),
}


def detect_category(raw: str, hint: str) -> str:
    if hint and hint != "general":
        return hint
    scores = {k: 0 for k in CATEGORY_KEYWORDS}
    for cid, kws in CATEGORY_KEYWORDS.items():
        for kw in kws:
            if kw in raw:
                scores[cid] += 1
    if not any(scores.values()):
        return "general"
    return max(scores, key=scores.get)


def parse_idea(raw: str, *, category: str = "general") -> ParsedIdea:
    cat = detect_category(raw, hint=category)
    defaults = CATEGORY_DEFAULTS.get(cat, CATEGORY_DEFAULTS["general"])

    # 提取中文触发词：引号里的内容
    triggers = re.findall(r'["""]([^"""]+)["""]', raw) or re.findall(
        r'"([^"]+)"', raw
    )

    return ParsedIdea(
        raw=raw,
        team_name=defaults[0],
        lead_name=defaults[1],
        lead_role=defaults[2],
        description=f"{defaults[0]} — {raw}",
        category=cat,
        complexity=min(5, 2 + len(raw) // 30),
        trigger_words=triggers or ["我需要一个专家团"],
        owner_hint="TODO: 维护人",
    )


def choose_template(parsed: ParsedIdea) -> Template:
    return Template(
        name=f"{parsed.category}-standard",
        category=parsed.category,
        description=f"类别 {parsed.category} 的标准模板",
    )


def skeleton_members(parsed: ParsedIdea, n: int) -> list:
    """生成 N 个成员的缺省 spec。"""
    cat_roles = {
        "investment": [
            ("macro-analyst", "宏观策略师", "宏观政策解读"),
            ("industry-analyst", "产业分析师", "产业链映射"),
            ("fundamental-analyst", "基本面分析师", "财报研究"),
            ("valuation-analyst", "估值分析师", "定价建模"),
            ("risk-manager", "风险经理", "风险评估"),
            ("technical-analyst", "技术分析师", "量价信号"),
        ],
        "content": [
            ("creative-strategist", "创意策略师", "品牌定位、情绪板"),
            ("copywriter", "文案写手", "长文/文案创作"),
            ("video-creator", "视频创作师", "视频生成脚本"),
            ("image-creator", "图片创作师", "图像素材"),
            ("editor", "内容编辑", "润色、排版、改编"),
            ("distributor", "分发运营", "渠道发布、排期"),
        ],
        "engineering": [
            ("product-manager", "产品经理", "PRD、功能规格"),
            ("architect", "系统架构师", "系统设计、ADR"),
            ("frontend-dev", "前端工程师", "UI 页面、React/Vue"),
            ("backend-dev", "后端工程师", "服务端、数据库、接口"),
            ("qa", "测试工程师", "测试、覆盖率、质量"),
            ("devops", "DevOps 工程师", "部署、CI/CD、监控"),
        ],
        "legal": [
            ("info-intake", "信息采集员", "案情收集"),
            ("legal-researcher", "法律研究员", "法条研究"),
            ("case-analyst", "判例分析师", "判例检索"),
            ("advice-writer", "建议撰写人", "综合建议"),
            ("report-finalizer", "报告终稿人", "报告合规"),
        ],
        "education": [
            ("diagnostician", "学情诊断师", "学情测评"),
            ("vocab-builder", " Builder", "词汇语法"),
            ("skill-coach", "专项教练", "听说读写"),
            ("mock-examiner", "模考官", "模考 + 复盘"),
        ],
        "marketing": [
            ("strategy-planner", "策略策划师", "营销战略、目标受众"),
            ("content-creator", "内容创作者", "文案/博客/视频"),
            ("channel-manager", "渠道经理", "渠道、SEO、投放"),
            ("brand-analyst", "品牌分析师", "竞品、定位审核"),
            ("data-analyst", "数据分析师", "效果指标、ROI"),
        ],
        "research": [
            ("research-planner", "研究选题人", "选题、研究设计"),
            ("info-collector", "信息收集员", "文献检索"),
            ("draft-writer", "初稿写手", "报告撰写"),
            ("peer-reviewer", "同行审稿人", "审稿、质量"),
            ("report-publisher", "报告发布", "排版、发布"),
        ],
        "design": [
            ("discovery-analyst", "发现分析师", "用户调研、访谈"),
            ("design-system-expert", "设计系统师", "Design Token"),
            ("prototype-maker", "原型 designer", "高保真原型"),
            ("review-reviewer", "设计评审", "评审、走查"),
            ("export-specialist", "导出工程师", "切图、交付"),
        ],
        "general": [
            ("analyst-1", "分析师", "分析、研究"),
            ("creator-1", "创写人", "内容产出"),
            ("reviewer-1", "审核人", "质量、一致性"),
            ("operator-1", "运营人", "落地执行"),
            ("strategist-1", "策略师", "战略规划"),
        ],
    }
    role_pool = cat_roles.get(parsed.category, cat_roles["general"])
    picks = (role_pool * ((n // len(role_pool)) + 1))[:n]
    return [
        {"id": r[0], "role": r[1], "name": f"P{i+1}", "skills": r[2]}
        for i, r in enumerate(picks)
    ]


def skeleton_phases(parsed: ParsedIdea, n: int) -> list:
    cat_phases = {
        "investment": [
            ("目标确认", "确认分析标的、分析深度、大师阵容"),
            ("并行研究", "各投资哲学家 + 分析师按分工并行输出"),
            ("研究主管审核", "研究主管总结初步信号，形成假设"),
            ("多空辩论", "bull / bear 研究员就假设展开辩论"),
            ("风险评估", "三方风险评估（激进/中性/保守）"),
            ("最终报告", "汇编 -> 收口报告落盘"),
        ],
        "content": [
            ("创意策略", "确定内容形式、情绪板、品牌调性"),
            ("素材生产", "并行视频/图片/文案生成"),
            ("编辑精修", "内容编辑、格式统一、合规审核"),
            ("交付发布", "改制多渠道版本、排期发布"),
        ],
        "engineering": [
            ("需求规格", "产品 / 架构产出 PRD + ADR"),
            ("系统设计", "高层架构 + UserStory"),
            ("并行开发", "前后端并行"),
            ("QA 与部署", "自测 + QA + 部署"),
            ("运维与复盘", "监控 + 复盘"),
        ],
        "legal": [
            ("案情采集", "信息采集 + 初步分流"),
            ("法律研究", "法条 + 判例检索"),
            ("综合分析", "研判 + 起草建议"),
            ("报告终稿", "合规化 + 终稿落盘"),
        ],
        "education": [
            ("学情诊断", "测评、分层"),
            ("基础夯实", "词汇语法 + 基本功"),
            ("专项提分", "听说读写专项突破"),
            ("模考冲刺", "模考 + 复盘"),
        ],
        "marketing": [
            ("调研与策略", "受众 + 竞品 + 渠道调研 -> 战略"),
            ("内容创作", "内容 + 活动策划"),
            ("分发执行", "多渠道发布、排期"),
            ("复盘与迭代", "数据指标 -> 迭代策略"),
        ],
        "research": [
            ("选题与规划", "确定主题 + 研究问题"),
            ("信息收集", "多源检索、去重"),
            ("草稿撰写", "写作初稿"),
            ("审稿修订", "同行审稿 + 修订循环"),
            ("发布与传播", "排版 + 投递"),
        ],
        "design": [
            ("发现与调研", "用户 / 竞品调研"),
            ("设计系统", "设计 Token + 组件库"),
            ("原型产出", "高保真原型 + 交互"),
            ("评审与导出", "设计评审 + 切图 + 交付"),
        ],
        "general": [
            ("准备", "建队、明确目标、确认上下文"),
            ("执行", "分工 + 按阶段交付"),
            ("收口", "汇编 + 自检 + 落盘交付"),
            ("复盘", "回顾 + 改进行动"),
        ],
    }
    pool = cat_phases.get(parsed.category, cat_phases["general"])
    picks = (pool * ((n // len(pool)) + 1))[:n]
    return [{"title": p[0], "body": p[1]} for p in picks]
