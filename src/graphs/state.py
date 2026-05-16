"""
AI学习路径规划师 - 状态定义
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


# ==================== 全局状态 ====================
class GlobalState(BaseModel):
    """全局状态定义"""
    # 输入参数
    skill: str = Field(default="", description="目标技能")
    level: str = Field(default="", description="当前水平: beginner/intermediate/advanced")
    weeks: int = Field(default=12, description="学习周期(周)")
    email: str = Field(default="", description="用户邮箱")
    
    # 中间状态 - 解析后参数
    params: Dict[str, Any] = Field(default={}, description="解析后的参数")
    
    # 4路并行结果
    knowledge_tree: List[Dict[str, Any]] = Field(default=[], description="知识点树")
    resources: List[Dict[str, Any]] = Field(default=[], description="学习资源列表")
    questions: List[Dict[str, Any]] = Field(default=[], description="练习题列表")
    projects: List[Dict[str, Any]] = Field(default=[], description="项目推荐列表")
    
    # 路径编排结果
    weekly_outline: List[Dict[str, Any]] = Field(default=[], description="每周大纲")
    milestones: List[Dict[str, Any]] = Field(default=[], description="里程碑列表")
    
    # 每周详情
    week_details: List[Dict[str, Any]] = Field(default=[], description="每周详细计划")
    
    # 统计数据
    total_hours: int = Field(default=0, description="总学习时长")
    
    # 最终输出
    pdf_url: str = Field(default="", description="PDF下载链接")
    email_sent: bool = Field(default=False, description="邮件发送状态")


# ==================== 图输入输出 ====================
class GraphInput(BaseModel):
    """工作流输入"""
    skill: str = Field(..., description="目标技能，如: Python后端开发")
    level: str = Field(..., description="当前水平: beginner/intermediate/advanced")
    weeks: int = Field(..., description="学习周期(周)，如: 12")
    email: str = Field(..., description="用户邮箱，用于发送学习路径PDF")


class GraphOutput(BaseModel):
    """工作流输出"""
    skill: str = Field(..., description="目标技能")
    level: str = Field(..., description="当前水平")
    total_weeks: int = Field(..., description="总周数")
    total_hours: int = Field(default=0, description="总学习时长")
    milestones: List[Dict[str, Any]] = Field(default=[], description="里程碑列表")
    pdf_url: str = Field(..., description="PDF下载链接")
    email_sent: bool = Field(..., description="邮件发送状态")
    highlights: List[str] = Field(default=[], description="亮点摘要")


# ==================== 节点独立输入输出 ====================

# ① 输入解析节点
class InputParseInput(BaseModel):
    """输入解析节点入参"""
    skill: str = Field(..., description="目标技能")
    level: str = Field(..., description="当前水平")
    weeks: int = Field(..., description="学习周期")
    email: str = Field(..., description="用户邮箱")


class InputParseOutput(BaseModel):
    """输入解析节点出参"""
    params: Dict[str, Any] = Field(..., description="解析后的参数")
    skill: str = Field(..., description="目标技能")
    level: str = Field(..., description="当前水平")
    weeks: int = Field(..., description="学习周期")
    email: str = Field(..., description="用户邮箱")


# ② 知识点拆解节点
class KnowledgeDecomposeInput(BaseModel):
    """知识点拆解节点入参"""
    skill: str = Field(..., description="目标技能")
    level: str = Field(..., description="当前水平")
    weeks: int = Field(..., description="学习周期")


class KnowledgeDecomposeOutput(BaseModel):
    """知识点拆解节点出参"""
    knowledge_tree: List[Dict[str, Any]] = Field(..., description="知识点树")
    milestones: List[Dict[str, Any]] = Field(default=[], description="里程碑列表")


# ③ 学习资源搜索节点
class ResourceSearchInput(BaseModel):
    """学习资源搜索节点入参"""
    knowledge_tree: List[Dict[str, Any]] = Field(..., description="知识点树")


class ResourceSearchOutput(BaseModel):
    """学习资源搜索节点出参"""
    resources: List[Dict[str, Any]] = Field(..., description="学习资源列表")


# ④ 练习题生成节点
class QuestionGenInput(BaseModel):
    """练习题生成节点入参"""
    knowledge_tree: List[Dict[str, Any]] = Field(..., description="知识点树")
    level: str = Field(..., description="当前水平")


class QuestionGenOutput(BaseModel):
    """练习题生成节点出参"""
    questions: List[Dict[str, Any]] = Field(..., description="练习题列表")


# ⑤ 项目实战推荐节点
class ProjectRecommendInput(BaseModel):
    """项目实战推荐节点入参"""
    knowledge_tree: List[Dict[str, Any]] = Field(..., description="知识点树")
    level: str = Field(..., description="当前水平")


class ProjectRecommendOutput(BaseModel):
    """项目实战推荐节点出参"""
    projects: List[Dict[str, Any]] = Field(..., description="项目推荐列表")


# ⑥ 路径排序编排节点
class PathSortingInput(BaseModel):
    """路径排序编排节点入参"""
    knowledge_tree: List[Dict[str, Any]] = Field(..., description="知识点树")
    resources: List[Dict[str, Any]] = Field(..., description="学习资源列表")
    questions: List[Dict[str, Any]] = Field(..., description="练习题列表")
    projects: List[Dict[str, Any]] = Field(..., description="项目推荐列表")
    weeks: int = Field(..., description="学习周期")
    level: str = Field(..., description="当前水平")


class PathSortingOutput(BaseModel):
    """路径排序编排节点出参"""
    weekly_outline: List[Dict[str, Any]] = Field(..., description="每周大纲")
    total_hours: int = Field(default=0, description="总学习时长")


# ⑦ 每周详情循环节点 (主图调用子图)
class WeeklyDetailLoopInput(BaseModel):
    """每周详情循环节点入参"""
    weekly_outline: List[Dict[str, Any]] = Field(..., description="每周大纲")
    resources: List[Dict[str, Any]] = Field(default=[], description="学习资源列表")
    questions: List[Dict[str, Any]] = Field(default=[], description="练习题列表")
    projects: List[Dict[str, Any]] = Field(default=[], description="项目推荐列表")


class WeeklyDetailLoopOutput(BaseModel):
    """每周详情循环节点出参"""
    week_details: List[Dict[str, Any]] = Field(..., description="每周详细计划列表")


# ⑧ PDF生成节点
class PdfGenInput(BaseModel):
    """PDF生成节点入参"""
    skill: str = Field(..., description="目标技能")
    level: str = Field(..., description="当前水平")
    weeks: int = Field(..., description="学习周期")
    week_details: List[Dict[str, Any]] = Field(..., description="每周详细计划")
    milestones: List[Dict[str, Any]] = Field(default=[], description="里程碑列表")
    resources: List[Dict[str, Any]] = Field(default=[], description="学习资源列表")


class PdfGenOutput(BaseModel):
    """PDF生成节点出参"""
    pdf_url: str = Field(..., description="PDF下载链接")


# ⑨ 邮件推送节点
class EmailPushInput(BaseModel):
    """邮件推送节点入参"""
    pdf_url: str = Field(..., description="PDF下载链接")
    email: str = Field(..., description="用户邮箱")
    skill: str = Field(..., description="目标技能")
    weeks: int = Field(..., description="学习周期")


class EmailPushOutput(BaseModel):
    """邮件推送节点出参"""
    email_sent: bool = Field(..., description="邮件发送状态")
    total_weeks: int = Field(default=0, description="总周数")
    total_hours: int = Field(default=0, description="总学习时长")
    highlights: List[str] = Field(default=[], description="亮点摘要")


# ==================== 子图状态 ====================

class SubgraphState(BaseModel):
    """子图全局状态"""
    week_number: int = Field(default=1, description="周次")
    topic: str = Field(default="", description="本周主题")
    objectives: List[str] = Field(default=[], description="本周目标")
    resources: List[Dict[str, Any]] = Field(default=[], description="相关资源")
    questions: List[Dict[str, Any]] = Field(default=[], description="相关练习题")
    project: Dict[str, Any] = Field(default={}, description="本周项目")
    hours: int = Field(default=10, description="本周学时")
    week_detail: Dict[str, Any] = Field(default={}, description="本周详细计划")


class SubgraphInput(BaseModel):
    """子图输入"""
    week_number: int = Field(..., description="周次")
    topic: str = Field(..., description="本周主题")
    objectives: List[str] = Field(default=[], description="本周目标")
    hours: int = Field(default=10, description="本周学习时长")
    resources: List[Dict[str, Any]] = Field(default=[], description="相关资源")
    questions: List[Dict[str, Any]] = Field(default=[], description="相关练习题")
    project: Dict[str, Any] = Field(default={}, description="本周项目")


class SubgraphOutput(BaseModel):
    """子图输出"""
    week_detail: Dict[str, Any] = Field(..., description="本周详细计划")


# ⑩ 每周详情生成节点 (子图内)
class WeekDetailGenInput(BaseModel):
    """每周详情生成节点入参"""
    week_number: int = Field(..., description="周次")
    topic: str = Field(..., description="本周主题")
    objectives: List[str] = Field(default=[], description="本周目标")
    hours: int = Field(default=10, description="本周学习时长")
    resources: List[Dict[str, Any]] = Field(default=[], description="相关资源")
    questions: List[Dict[str, Any]] = Field(default=[], description="相关练习题")
    project: Dict[str, Any] = Field(default={}, description="本周项目")


class WeekDetailGenOutput(BaseModel):
    """每周详情生成节点出参"""
    week_detail: Dict[str, Any] = Field(..., description="本周详细计划")
