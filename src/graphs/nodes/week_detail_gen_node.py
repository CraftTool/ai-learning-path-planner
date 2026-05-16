"""
节点10: 每周详情生成节点 (子图内Agent)
使用LLM生成单周的详细学习计划
"""
import os
import json
from jinja2 import Template
from typing import Dict, Any
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from graphs.state import WeekDetailGenInput, WeekDetailGenOutput


def week_detail_gen_node(
    state: WeekDetailGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> WeekDetailGenOutput:
    """
    title: 每周详情生成
    desc: 使用大语言模型将周级目标细化为每日学习安排
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_path = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config["configurable"]["llm_cfg"]
    )
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    
    llm_config = cfg.get("config", {})
    sp = cfg.get("sp", "")
    up = cfg.get("up", "")
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        week_number=state.week_number,
        topic=state.topic,
        objectives=json.dumps(state.objectives, ensure_ascii=False),
        hours=state.hours,
        resources=json.dumps(state.resources[:5], ensure_ascii=False),
        questions=json.dumps(state.questions[:3], ensure_ascii=False),
        project=json.dumps(state.project, ensure_ascii=False)
    )
    
    # 初始化LLM客户端
    client = LLMClient(ctx=ctx)
    
    # 构建消息
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    # 调用LLM
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-2-0-lite-260215"),
        temperature=llm_config.get("temperature", 0.3),
        max_completion_tokens=llm_config.get("max_completion_tokens", 4096)
    )
    
    # 解析响应内容
    content = response.content
    if isinstance(content, list):
        content = " ".join(
            item.get("text", "") if isinstance(item, dict) else str(item)
            for item in content
        )
    
    # 提取JSON
    try:
        week_detail = json.loads(content)
    except json.JSONDecodeError:
        start_idx = content.find("{")
        end_idx = content.rfind("}") + 1
        if start_idx != -1 and end_idx > start_idx:
            json_str = content[start_idx:end_idx]
            week_detail = json.loads(json_str)
        else:
            week_detail = {
                "week": state.week_number,
                "topic": state.topic,
                "total_hours": state.hours,
                "daily_plan": []
            }
    
    return WeekDetailGenOutput(week_detail=week_detail)
