"""
AI学习路径规划师 - 主图编排
修正后的流程：input_parse -> knowledge_decompose -> 3路并行 -> path_sorting -> weekly_detail_loop -> pdf_gen -> email_push
"""
import os
import json
from typing import List, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    InputParseInput,
    InputParseOutput,
    KnowledgeDecomposeInput,
    KnowledgeDecomposeOutput,
    ResourceSearchInput,
    ResourceSearchOutput,
    QuestionGenInput,
    QuestionGenOutput,
    ProjectRecommendInput,
    ProjectRecommendOutput,
    PathSortingInput,
    PathSortingOutput,
    WeeklyDetailLoopInput,
    WeeklyDetailLoopOutput,
    PdfGenInput,
    PdfGenOutput,
    EmailPushInput,
    EmailPushOutput
)

# 导入节点函数
from graphs.nodes.input_parse_node import input_parse_node
from graphs.nodes.knowledge_decompose_node import knowledge_decompose_node
from graphs.nodes.resource_search_node import resource_search_node
from graphs.nodes.question_gen_node import question_gen_node
from graphs.nodes.project_recommend_node import project_recommend_node
from graphs.nodes.path_sorting_node import path_sorting_node
from graphs.nodes.weekly_detail_loop_node import weekly_detail_loop_node
from graphs.nodes.pdf_gen_node import pdf_gen_node
from graphs.nodes.email_push_node import email_push_node


# ==================== 包装节点函数 ====================

def input_parse_wrapper(
    state: InputParseInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> InputParseOutput:
    """输入解析节点包装"""
    return input_parse_node(state, config, runtime)


def knowledge_decompose_wrapper(
    state: KnowledgeDecomposeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> KnowledgeDecomposeOutput:
    """知识点拆解节点包装"""
    return knowledge_decompose_node(state, config, runtime)


def resource_search_wrapper(
    state: ResourceSearchInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ResourceSearchOutput:
    """资源搜索节点包装"""
    return resource_search_node(state, config, runtime)


def question_gen_wrapper(
    state: QuestionGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> QuestionGenOutput:
    """练习题生成节点包装"""
    return question_gen_node(state, config, runtime)


def project_recommend_wrapper(
    state: ProjectRecommendInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ProjectRecommendOutput:
    """项目推荐节点包装"""
    return project_recommend_node(state, config, runtime)


def path_sorting_wrapper(
    state: PathSortingInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> PathSortingOutput:
    """路径排序节点包装"""
    return path_sorting_node(state, config, runtime)


def weekly_detail_loop_wrapper(
    state: WeeklyDetailLoopInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> WeeklyDetailLoopOutput:
    """每周详情循环节点包装"""
    return weekly_detail_loop_node(state, config, runtime)


def pdf_gen_wrapper(
    state: PdfGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> PdfGenOutput:
    """PDF生成节点包装"""
    return pdf_gen_node(state, config, runtime)


def email_push_wrapper(
    state: EmailPushInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> EmailPushOutput:
    """邮件推送节点包装"""
    return email_push_node(state, config, runtime)


# ==================== 主图构建 ====================

builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput
)

# 添加节点
# ① 输入解析节点
builder.add_node("input_parse", input_parse_wrapper)

# ② 知识点拆解节点 (Agent)
builder.add_node(
    "knowledge_decompose",
    knowledge_decompose_wrapper,
    metadata={
        "type": "agent",
        "llm_cfg": "config/knowledge_decompose_llm_cfg.json"
    }
)

# ③ 学习资源搜索节点
builder.add_node("resource_search", resource_search_wrapper)

# ④ 练习题生成节点 (Agent)
builder.add_node(
    "question_gen",
    question_gen_wrapper,
    metadata={
        "type": "agent",
        "llm_cfg": "config/question_gen_llm_cfg.json"
    }
)

# ⑤ 项目实战推荐节点 (Agent)
builder.add_node(
    "project_recommend",
    project_recommend_wrapper,
    metadata={
        "type": "agent",
        "llm_cfg": "config/project_recommend_llm_cfg.json"
    }
)

# ⑥ 路径排序编排节点 (Agent)
builder.add_node(
    "path_sorting",
    path_sorting_wrapper,
    metadata={
        "type": "agent",
        "llm_cfg": "config/path_sorting_llm_cfg.json"
    }
)

# ⑦ 每周详情循环节点 (调用子图)
builder.add_node(
    "weekly_detail_loop",
    weekly_detail_loop_wrapper,
    metadata={"type": "looparray"}
)

# ⑧ PDF生成节点
builder.add_node("pdf_gen", pdf_gen_wrapper)

# ⑨ 邮件推送节点
builder.add_node("email_push", email_push_wrapper)

# ==================== 边编排 ====================

# 设置入口点
builder.set_entry_point("input_parse")

# input_parse -> knowledge_decompose
builder.add_edge("input_parse", "knowledge_decompose")

# knowledge_decompose -> 3路并行 (resource_search, question_gen, project_recommend)
# 这三个节点都依赖 knowledge_tree
builder.add_edge("knowledge_decompose", "resource_search")
builder.add_edge("knowledge_decompose", "question_gen")
builder.add_edge("knowledge_decompose", "project_recommend")

# 3路并行汇聚 -> path_sorting
builder.add_edge(
    ["resource_search", "question_gen", "project_recommend"],
    "path_sorting"
)

# path_sorting -> weekly_detail_loop -> pdf_gen -> email_push -> END
builder.add_edge("path_sorting", "weekly_detail_loop")
builder.add_edge("weekly_detail_loop", "pdf_gen")
builder.add_edge("pdf_gen", "email_push")
builder.add_edge("email_push", END)

# 编译主图
main_graph = builder.compile()
