"""
节点5: 项目实战推荐节点 (Agent)
使用LLM推荐递进难度的实战项目
"""
import os
import json
import re
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from graphs.state import ProjectRecommendInput, ProjectRecommendOutput


def _extract_json(content: str) -> dict:
    """从内容中提取JSON，支持多种格式"""
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass
    
    code_block_pattern = r'```(?:json)?\s*([\s\S]*?)\s*```'
    matches = re.findall(code_block_pattern, content)
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue
    
    start_idx = content.find("{")
    if start_idx != -1:
        brace_count = 0
        end_idx = start_idx
        for i, char in enumerate(content[start_idx:], start_idx):
            if char == "{":
                brace_count += 1
            elif char == "}":
                brace_count -= 1
                if brace_count == 0:
                    end_idx = i + 1
                    break
        
        if end_idx > start_idx:
            json_str = content[start_idx:end_idx]
            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                pass
    
    return {"projects": []}


def project_recommend_node(
    state: ProjectRecommendInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ProjectRecommendOutput:
    """
    title: 项目实战推荐
    desc: 使用大语言模型推荐3个递进难度的实战项目，匹配学习进度和技能要求
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    configurable = config.get("configurable", {})
    llm_cfg_path = configurable.get("llm_cfg", "config/project_recommend_llm_cfg.json")
    
    cfg_path = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        llm_cfg_path
    )
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    
    llm_config = cfg.get("config", {})
    sp = cfg.get("sp", "")
    up = cfg.get("up", "")
    
    up_template = Template(up)
    user_prompt = up_template.render(
        knowledge_tree=json.dumps(state.knowledge_tree, ensure_ascii=False),
        level=state.level
    )
    
    client = LLMClient(ctx=ctx)
    
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-2-0-lite-260215"),
        temperature=llm_config.get("temperature", 0.5),
        max_completion_tokens=llm_config.get("max_completion_tokens", 4096)
    )
    
    content = response.content
    if isinstance(content, list):
        content = " ".join(
            item.get("text", "") if isinstance(item, dict) else str(item)
            for item in content
        )
    
    result = _extract_json(content)
    projects = result.get("projects", [])
    
    return ProjectRecommendOutput(projects=projects)
