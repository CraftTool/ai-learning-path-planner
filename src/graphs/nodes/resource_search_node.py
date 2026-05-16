"""
节点3: 学习资源搜索节点
使用Web Search搜索学习资源
"""
import os
import json
from typing import List, Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import SearchClient
from graphs.state import ResourceSearchInput, ResourceSearchOutput


def resource_search_node(
    state: ResourceSearchInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ResourceSearchOutput:
    """
    title: 学习资源搜索
    desc: 使用Web Search为每个知识点搜索相关的学习资源（课程、书籍、教程、视频）
    integrations: Web Search
    """
    ctx = runtime.context
    
    # 初始化搜索客户端
    client = SearchClient(ctx=ctx)
    
    resources: List[Dict[str, Any]] = []
    
    # 为每个知识点搜索资源
    for knowledge in state.knowledge_tree:
        topic_name = knowledge.get("name", "")
        if not topic_name:
            continue
        
        # 构建搜索查询
        query = f"{topic_name} 教程 课程 学习资源"
        
        try:
            # 执行搜索
            response = client.web_search(
                query=query,
                count=5,
                need_summary=True
            )
            
            # 解析搜索结果
            if response.web_items:
                for item in response.web_items:
                    resource: Dict[str, Any] = {
                        "topic": topic_name,
                        "title": item.title or "",
                        "url": item.url or "",
                        "platform": item.site_name or "",
                        "snippet": item.snippet or "",
                        "summary": item.summary or ""
                    }
                    resources.append(resource)
        except Exception as e:
            # 搜索失败时继续下一个
            continue
    
    return ResourceSearchOutput(resources=resources)
