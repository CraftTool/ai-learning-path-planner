"""
节点1: 输入解析节点
解析用户输入，验证参数有效性
"""
import os
import json
from typing import Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import InputParseInput, InputParseOutput


def input_parse_node(
    state: InputParseInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> InputParseOutput:
    """
    title: 输入解析
    desc: 解析用户输入参数，验证技能、水平、周期等参数的有效性
    """
    ctx = runtime.context
    
    # 解析参数
    skill = state.skill.strip()
    level = state.level.strip().lower()
    weeks = state.weeks
    email = state.email.strip()
    
    # 验证水平参数
    valid_levels = ["beginner", "intermediate", "advanced"]
    if level not in valid_levels:
        level = "beginner"  # 默认为初学者
    
    # 验证周期参数
    if weeks < 1:
        weeks = 4
    elif weeks > 52:
        weeks = 52
    
    # 构建参数对象
    params: Dict[str, Any] = {
        "skill": skill,
        "level": level,
        "weeks": weeks,
        "email": email,
        "validated": True
    }
    
    return InputParseOutput(
        params=params,
        skill=skill,
        level=level,
        weeks=weeks,
        email=email
    )
