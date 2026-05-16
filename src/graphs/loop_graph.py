"""
子图: process_one_week
为单周生成详细学习计划
"""
import os
import json
from typing import Dict, Any
from jinja2 import Template
from langgraph.graph import StateGraph
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from graphs.state import (
    SubgraphState,
    SubgraphInput,
    SubgraphOutput,
    WeekDetailGenInput,
    WeekDetailGenOutput
)


def week_detail_gen_for_subgraph(
    state: SubgraphState,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> Dict[str, Any]:
    """子图内每周详情生成节点"""
    ctx = runtime.context
    
    # 读取配置文件
    cfg_path = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        "config/week_detail_gen_llm_cfg.json"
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
        hours=state.objectives.get("hours", 10) if isinstance(state.objectives, dict) else 10,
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
                "total_hours": 10,
                "daily_plan": []
            }
    
    return {"week_detail": week_detail}


# 构建子图
subgraph_builder = StateGraph(
    SubgraphState,
    input_schema=SubgraphInput,
    output_schema=SubgraphOutput
)

# 添加节点
subgraph_builder.add_node(
    "week_detail_gen",
    week_detail_gen_for_subgraph,
    metadata={
        "type": "agent",
        "llm_cfg": "config/week_detail_gen_llm_cfg.json"
    }
)

# 设置入口和出口
subgraph_builder.set_entry_point("week_detail_gen")
subgraph_builder.set_finish_point("week_detail_gen")

# 编译子图
process_one_week_subgraph = subgraph_builder.compile()
