"""
节点7: 每周详情循环节点
调用子图为每周生成详细学习计划
"""
import os
import json
from typing import List, Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import WeeklyDetailLoopInput, WeeklyDetailLoopOutput
from graphs.loop_graph import process_one_week_subgraph


def weekly_detail_loop_node(
    state: WeeklyDetailLoopInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> WeeklyDetailLoopOutput:
    """
    title: 每周详情循环
    desc: 循环调用子图为每周生成详细学习计划，包含每日安排、资源和练习题匹配
    """
    ctx = runtime.context
    
    week_details: List[Dict[str, Any]] = []
    
    # 遍历每周大纲，调用子图生成详情
    for week_outline in state.weekly_outline:
        week_number = week_outline.get("week", 1)
        topic = week_outline.get("topic", "")
        objectives = week_outline.get("objectives", [])
        hours = week_outline.get("hours", 10)
        knowledge_ids = week_outline.get("knowledge_ids", [])
        project = week_outline.get("project") or {}
        
        # 筛选相关资源
        related_resources: List[Dict[str, Any]] = []
        for resource in state.resources:
            if resource.get("topic", "") in topic or any(
                kid in str(resource) for kid in knowledge_ids
            ):
                related_resources.append(resource)
        related_resources = related_resources[:5]  # 限制数量
        
        # 筛选相关练习题
        related_questions: List[Dict[str, Any]] = []
        for question in state.questions:
            if question.get("topic", "") in topic:
                related_questions.append(question)
        related_questions = related_questions[:3]  # 限制数量
        
        # 构建子图输入
        subgraph_input = {
            "week_number": week_number,
            "topic": topic,
            "objectives": objectives,
            "hours": hours,
            "resources": related_resources,
            "questions": related_questions,
            "project": project
        }
        
        # 调用子图
        try:
            subgraph_result = process_one_week_subgraph.invoke(subgraph_input)
            week_detail = subgraph_result.get("week_detail", {})
        except Exception as e:
            # 子图失败时生成默认结构
            week_detail = {
                "week": week_number,
                "topic": topic,
                "total_hours": hours,
                "daily_plan": [
                    {"day": "周一", "content": f"学习{topic}", "hours": 2},
                    {"day": "周二", "content": f"深入学习{topic}", "hours": 2},
                    {"day": "周三", "content": "练习与巩固", "hours": 2},
                    {"day": "周四", "content": "项目实践", "hours": 2},
                    {"day": "周五", "content": "复习总结", "hours": 2}
                ]
            }
        
        week_details.append(week_detail)
    
    return WeeklyDetailLoopOutput(week_details=week_details)
