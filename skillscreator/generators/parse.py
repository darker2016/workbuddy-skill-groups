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
    "lottery": "彩票 足彩 胜负彩 竞彩 世界杯 足彩预测".split(),
    "investment": "投 投资 金融 炒股 基金 股票 估值 投研 期货".split(),
    "content": "写 文案 内容 宣传 创作 稿 文 书 脚本 通讯 周报 邮件".split(),
    "engineering": "开发 工程 代码 前端 后端 网站 应用 系统 部署 dev".split(),
    "legal": "法 律 合规 合同 案 规".split(),
    "education": "教育 教学 学 生 考试 课 题 备考 选刊".split(),
    "marketing": "营销 推广 品牌 seo sem 渠道 传播".split(),
    "research": "研究 调研 论文 综述 查 分析".split(),
    "design": "设计 视觉 品牌 画 图 ppt 界面 ui".split(),
    "health": "健康 健身 减肥 体重 饮食 运动 睡眠 医师 营养师 教练".split(),
    "career": "职业 求职 简历 面试 薪资 跳槽 晋升 就业 跳槽 转行".split(),
    "family": "家庭 育儿 孩子 父母 亲子 婚姻 养育 早教 儿童 宝妈".split(),
    "voiceover": "口播 演讲 讲稿 逐字稿 PPT讲稿 路演稿 讲课稿 会议演讲".split(),
}


CATEGORY_DEFAULTS = {
    "lottery":          ("足球彩票预测专家团", "贺知衡", "首席彩票分析师"),
    "investment":       ("投研专家团", "贺知衡", "基金经理"),
    "content":         ("内容创作专家团", "司远", "创意制片人"),
    "engineering":     ("软件工程专家团", "齐构成", "技术总监"),
    "legal":           ("法律咨询团", "林律师", "首席法律顾问"),
    "education":       ("教育备考团", "徐清楚", "学科总监"),
    "marketing":       ("营销战役团", "方远", "营销总监"),
    "research":        ("深度研究团", "陈言", "首席研究员"),
    "design":          ("设计原型团", "方思", "设计总监"),
    "health":          ("健康教练专家团", "康宁", "首席健康教练"),
    "career":          ("职业发展专家团", "向前", "职业发展总监"),
    "family":          ("家庭育儿专家团", "林心", "家庭育儿首席顾问"),
    "voiceover":       ("PPT讲稿口播专家团", "言予", "口播总监"),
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
            ("technical-analyst", "技术分析师", "量价信号、技术指标、形态识别"),
            ("fundamental-analyst", "基本面分析师", "财务三表、估值模型、行业景气"),
            ("news-analyst", "新闻分析师", "消息面、政策解读、事件驱动"),
            ("sentiment-analyst", "情绪分析师", "市场情绪、资金流向、持仓结构"),
            ("bull-researcher", "多头研究员", "看多逻辑、催化因素、目标价测算"),
            ("bear-researcher", "空头研究员", "看空逻辑、风险点、下行测算"),
            ("research-chief", "研究主管", "假设归纳、多空辩论主持、信号汇总"),
            ("risk-analyst", "风险分析师", "风险评估、仓位建议、止损规则"),
            ("trader", "交易员", "执行方案、仓位管理、纪律"),
            ("portfolio-manager", "基金经理", "组合构建、再平衡、业绩归因"),
        ],
        "lottery": [
            ("lottery-analyst", "彩票数据分析师", "赔率解读、泊松建模、凯利注码"),
            ("match-predictor", "比赛预测专家", "球队实力评估、ELO 评分、蒙特卡洛"),
            ("risk-manager", "风险管理专家", "凯利公式、注码、串关、止损"),
            ("data-collector", "数据采集员", "历史战绩、赔率、阵容、伤停"),
            ("report-finalizer", "报告终稿人", "汇总多源产出 → 生成投注建议"),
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
        "health": [
            ("health-intake", "健康评估员", "健康数据采集、症状问诊"),
            ("nutritionist", "营养师", "膳食计划、热量计算、食材推荐"),
            ("fitness-coach", "运动教练", "运动计划、动作指导、体能评估"),
            ("sleep-advisor", "睡眠顾问", "睡眠质量评估、入睡 /作息调整"),
            ("progress-tracker", "进度跟踪员", "体重体脂追踪、习惯打卡、激励机制"),
            ("lifestyle-advisor", "生活方式顾问", "压力管理、日常节律、目标设定"),
        ],
        "career": [
            ("cv-auditor", "简历审计师", "简历诊断、关键词优化、成果量化"),
            ("interview-coach", "面试教练", "面试模拟、问答库、行为面试法 STAR"),
            ("offer-evaluator", "Offer 评估师", "总包拆解、成长性、公司背评"),
            ("salary-negotiator", "薪资谈判顾问", " BAT/外企/创业公司薪谈策略"),
            ("path-planner", "职业路径规划师", "行业研究、转型路径、学习路线图"),
            ("psych-supporter", "求职心理辅导员", "焦虑疏导、动机维持、信心重建"),
        ],
        "family": [
            ("dev-assessor", "发育评估师", "儿童发展里程碑、能力评估"),
            ("behavior-coach", "行为习惯教练", "行为偏差识别、正向管教、习惯培养"),
            ("family-communicator", "家庭沟通调解", "亲子沟通、夫妻协作、代际关系"),
            ("safety-health", "安全健康顾问", "急救、营养、疫苗、居家安全"),
            ("activity-designer", "亲子活动设计", "不同年龄段的亲子游戏与教育活动"),
            ("edu-advisor", "教育资源顾问", "理念辨析、学校选择、课外活动"),
        ],
        "education": [
            ("diagnostician", "学情诊断师", "学情测评、分层、薄弱点定位"),
            ("vocab-builder", "词汇语法教练", "词汇、语法、长难句训练"),
            ("skill-coach", "专项教练", "听说读写专项突破"),
            ("mock-examiner", "模考官", "模考命题、评分、复盘"),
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
            ("discovery-analyst", "用户发现分析师", "用户调研、访谈、场景梳理"),
            ("design-system-expert", "设计系统师", "Design Token、组件规范"),
            ("prototype-maker", "原型设计师", "高保真原型、交互说明"),
            ("design-reviewer", "设计评审师", "评审、走查、反模式检查"),
            ("export-specialist", "交付工程师", "切图、标注、资产导出"),
        ],
        "voiceover": [
            ("ppt-parser", "PPT内容解析师", "逐页拆解+叙事线重构+视觉-口头映射"),
            ("style-strategist", "风格策略师", "6种风格矩阵(故事/专家/讲课/白话/路演/圆桌)"),
            ("voice-script-writer", "口播脚本撰写人", "逐页口播稿+金句+时长控制"),
            ("aigc-detoxer", "去AI味优化师", "AI痕迹检测+人类化替换+人格注入"),
            ("quality-checker", "质量审核员", "5维度质检(时长/节奏/风格/信息/PPT对齐)"),
        ],
        "general": [
            ("analyst-1", "分析师", "分析、研究"),
            ("creator-1", "创写人", "内容产出"),
            ("reviewer-1", "审核人", "质量、一致性"),
            ("operator-1", "运营人", "落地执行"),
            ("strategist-1", "策略师", "战略规划"),
        ],
    }
    phases_pool = {
        "lottery": [
            ("数据采集", "历史战绩 + 赔率 + 阵容 + 伤停信息"),
            ("分析预测", "赔率建模 + 泊松进球 + 蒙特卡洛模拟"),
            ("风控方案", "凯利公式注码 + 串关策略 + 止损规则"),
            ("终稿输出", "汇总 → 生成可执行投注建议日报"),
        ],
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
        "health": [
            ("健康评估", "健康数据采集（身高体重 BMI / 体脂 / 日常作息 / 症状）"),
            ("方案制定", "饮食 + 运动 + 睡眠 三位一体方案"),
            ("执行辅导", "饮食打卡、动作示范、作息提醒"),
            ("追踪复盘", "周/月数据复盘、方案微调"),
        ],
        "career": [
            ("现状评估", "求职意愿、背景盘点、优势劣势分析"),
            ("CV 优化", "简历诊断 + 成果量化 + 关键词打磨"),
            ("面试准备", "模拟面试 + 行为面试 + 技术问答"),
            ("Offer 决策", "Offer 对比、谈判策略、决策支持"),
            ("路径规划", "长期职业路径 + 学习路线图"),
        ],
        "family": [
            ("家庭评估", "儿童年龄/发展阶段/家庭现状多维画像"),
            ("方案制定", "习惯/沟通/安全/教育 综合方案"),
            ("日常执行", "具体技巧、对话脚本、活动模板"),
            ("评估迭代", "生长发育、情绪行为指标追踪复盘"),
        ],
        "voiceover": [
            ("内容解析 + 风格定位", "PPT解析师拆解页面 + 风格策略师选定口播风格（并行）"),
            ("口播撰写", "口播脚本撰写人按选定风格逐页生成完整逐字稿"),
            ("去AI味 + 质检", "去AI味优化师消除AI痕迹 + 质量审核员5维度质检（并行）"),
            ("终稿汇编", "主理人汇编 → 终版口播稿落盘 + 演讲者朗读建议"),
        ],
        "general": [
            ("准备", "建队、明确目标、确认上下文"),
            ("执行", "分工 + 按阶段交付"),
            ("收口", "汇编 + 自检 + 落盘交付"),
            ("复盘", "回顾 + 改进行动"),
        ],
    }
    roles = cat_roles
    role_pool = roles.get(parsed.category, roles["general"])
    n = max(n, 1)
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
