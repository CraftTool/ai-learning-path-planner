"""
节点4: 练习题生成节点 (Agent)
使用LLM为每个知识点生成配套练习题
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
from graphs.state import QuestionGenInput, QuestionGenOutput


def _extract_json(content: str) -> dict:
    """从内容中提取JSON，支持多种格式"""
    # 尝试直接解析
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass
    
    # 尝试提取代码块中的JSON
    code_block_pattern = r'```(?:json)?\s*([\s\S]*?)\s*```'
    matches = re.findall(code_block_pattern, content)
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue
    
    # 尝试提取大括号包围的内容
    start_idx = content.find("{")
    if start_idx != -1:
        # 找到匹配的右大括号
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
    
    # 返回默认结构
    return {"questions": []}


def question_gen_node(
    state: QuestionGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> QuestionGenOutput:
    """
    title: 练习题生成
    desc: 使用大语言模型为每个知识点生成配套的练习题，根据难度匹配题量和题型
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 从 config 的 configurable 中获取 llm_cfg
    configurable = config.get("configurable", {})
    llm_cfg_path = configurable.get("llm_cfg", "config/question_gen_llm_cfg.json")
    
    # 读取配置文件
    cfg_path = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        llm_cfg_path
    )
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    
    llm_config = cfg.get("config", {})
    sp = cfg.get("sp", "")
    up = cfg.get("up", "")
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        knowledge_tree=json.dumps(state.knowledge_tree, ensure_ascii=False),
        level=state.level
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
    result = _extract_json(content)
    questions = result.get("questions", [])
    
    return QuestionGenOutput(questions=questions)
