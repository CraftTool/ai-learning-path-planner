"""
节点8: PDF生成节点
使用Document Generation生成学习路径PDF
"""
import os
from typing import List, Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import DocumentGenerationClient
from graphs.state import PdfGenInput, PdfGenOutput


def pdf_gen_node(
    state: PdfGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> PdfGenOutput:
    """
    title: PDF生成
    desc: 使用文档生成服务将完整学习路径生成为PDF格式，包含总览、每周详情、资源和里程碑
    integrations: 文档生成
    """
    ctx = runtime.context
    
    # 构建Markdown内容
    markdown_content = _build_markdown(state)
    
    # 初始化文档生成客户端
    client = DocumentGenerationClient()
    
    # 生成PDF文件名（必须英文）
    safe_skill_name = state.skill.replace(" ", "_").replace("/", "_")[:20]
    title = f"learning_path_{safe_skill_name}_{state.weeks}w"
    
    # 生成PDF
    pdf_url = client.create_pdf_from_markdown(markdown_content, title)
    
    return PdfGenOutput(pdf_url=pdf_url)


def _build_markdown(state: PdfGenInput) -> str:
    """构建Markdown内容"""
    lines: List[str] = []
    
    # 标题
    lines.append(f"# 📚 {state.skill}")
    lines.append(f"## {state.weeks}周学习路径")
    lines.append(f"**适合**: {_get_level_desc(state.level)}")
    lines.append("")
    
    # 总览
    total_hours = sum(
        wd.get("total_hours", 0) for wd in state.week_details
    )
    lines.append("## 📊 总览")
    lines.append(f"- **总学习时长**: {total_hours}小时")
    lines.append(f"- **学习周期**: {state.weeks}周")
    lines.append(f"- **知识点数**: {sum(len(wd.get('daily_plan', [])) for wd in state.week_details)}个")
    lines.append("")
    
    # 学习路线
    lines.append("## 🗺️ 学习路线")
    lines.append("")
    for wd in state.week_details:
        week = wd.get("week", 0)
        topic = wd.get("topic", "")
        hours = wd.get("total_hours", 0)
        progress_bar = "█" * (hours // 4) + "░" * (20 - hours // 4)
        lines.append(f"- **W{week}** {topic} `{progress_bar}` {hours}h")
    lines.append("")
    
    # 每周详情
    lines.append("## 📅 每周学习计划")
    lines.append("")
    for wd in state.week_details:
        week = wd.get("week", 0)
        topic = wd.get("topic", "")
        hours = wd.get("total_hours", 0)
        
        lines.append(f"### 第{week}周: {topic}")
        lines.append(f"**总时长**: {hours}小时")
        lines.append("")
        lines.append("| 日期 | 学习内容 | 时长 |")
        lines.append("|------|----------|------|")
        
        for daily in wd.get("daily_plan", []):
            day = daily.get("day", "")
            content = daily.get("content", "")
            h = daily.get("hours", 0)
            lines.append(f"| {day} | {content} | {h}h |")
        
        lines.append("")
        
        # 里程碑检验点
        milestone_check = wd.get("milestone_check", "")
        if milestone_check:
            lines.append(f"**✨ 本周目标**: {milestone_check}")
            lines.append("")
    
    # 里程碑
    if state.milestones:
        lines.append("## 🏆 里程碑")
        lines.append("")
        for m in state.milestones:
            week = m.get("week", 0)
            milestone = m.get("milestone", "")
            lines.append(f"- **W{week}** {milestone}")
        lines.append("")
    
    # 推荐资源
    if state.resources:
        lines.append("## 📚 推荐资源")
        lines.append("")
        seen_titles = set()
        for r in state.resources[:15]:
            title = r.get("title", "")
            if title and title not in seen_titles:
                seen_titles.add(title)
                platform = r.get("platform", "")
                url = r.get("url", "")
                if url:
                    lines.append(f"- [{title}]({url}) ({platform})")
                else:
                    lines.append(f"- {title} ({platform})")
        lines.append("")
    
    return "\n".join(lines)


def _get_level_desc(level: str) -> str:
    """获取水平描述"""
    level_map = {
        "beginner": "零基础 → 入门",
        "intermediate": "有基础 → 进阶",
        "advanced": "进阶 → 专家"
    }
    return level_map.get(level, "零基础 → 入门")
