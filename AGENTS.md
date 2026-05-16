## 项目概述
- **名称**: AI学习路径规划师
- **功能**: 根据目标技能、当前水平和学习周期，自动生成系统化的学习路径PDF并发送到用户邮箱

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| input_parse | `nodes/input_parse_node.py` | task | 解析输入参数，验证技能、水平、周期 | - | - |
| knowledge_decompose | `nodes/knowledge_decompose_node.py` | agent | 使用LLM拆解技能为知识点树 | - | `config/knowledge_decompose_llm_cfg.json` |
| resource_search | `nodes/resource_search_node.py` | task | Web Search搜索学习资源 | - | - |
| question_gen | `nodes/question_gen_node.py` | agent | 使用LLM生成配套练习题 | - | `config/question_gen_llm_cfg.json` |
| project_recommend | `nodes/project_recommend_node.py` | agent | 使用LLM推荐实战项目 | - | `config/project_recommend_llm_cfg.json` |
| path_sorting | `nodes/path_sorting_node.py` | agent | 使用LLM编排每周学习大纲 | - | `config/path_sorting_llm_cfg.json` |
| weekly_detail_loop | `nodes/weekly_detail_loop_node.py` | looparray | 循环调用子图生成每周详情 | - | - |
| pdf_gen | `nodes/pdf_gen_node.py` | task | 生成学习路径PDF文档 | - | - |
| email_push | `nodes/email_push_node.py` | task | 发送PDF到用户邮箱 | - | - |

**类型说明**: task(任务节点) / agent(大模型节点) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 子图清单
| 子图名 | 文件位置 | 功能描述 | 被调用节点 |
|-------|---------|------|---------|
| process_one_week | `graphs/loop_graph.py` | 为单周生成详细学习计划 | weekly_detail_loop |

## 工作流结构
```
input_parse
    │
    ├──→ knowledge_decompose ──┐
    ├──→ resource_search       ├── 4路并行
    ├──→ question_gen          │
    └──→ project_recommend     ──┘
         │
         ▼
    path_sorting (LLM) → 每周大纲
         │
         ▼
    weekly_detail_loop [子图循环]
         │  子图(W1)→ 详情
         │  子图(W2)→ 详情
         │  ... 共N周
         ▼
    pdf_gen → 生成PDF
         │
         ▼
    email_push → 发送邮件
```

## 技能使用
- 节点 `knowledge_decompose` 使用 **大语言模型** (doubao-seed-2-0-pro-260215)
- 节点 `resource_search` 使用 **Web Search**
- 节点 `question_gen` 使用 **大语言模型** (doubao-seed-2-0-lite-260215)
- 节点 `project_recommend` 使用 **大语言模型** (doubao-seed-2-0-lite-260215)
- 节点 `path_sorting` 使用 **大语言模型** (doubao-seed-2-0-pro-260215)
- 节点 `week_detail_gen` 使用 **大语言模型** (doubao-seed-2-0-lite-260215)
- 节点 `pdf_gen` 使用 **文档生成**
- 节点 `email_push` 使用 **邮件集成**

## 配置文件
| 配置文件 | 模型 | 温度 | 用途 |
|---------|------|------|------|
| knowledge_decompose_llm_cfg.json | doubao-seed-2-0-pro-260215 | 0.3 | 知识点拆解 |
| question_gen_llm_cfg.json | doubao-seed-2-0-lite-260215 | 0.3 | 练习题生成 |
| project_recommend_llm_cfg.json | doubao-seed-2-0-lite-260215 | 0.5 | 项目推荐 |
| path_sorting_llm_cfg.json | doubao-seed-2-0-pro-260215 | 0.3 | 路径编排 |
| week_detail_gen_llm_cfg.json | doubao-seed-2-0-lite-260215 | 0.3 | 每周详情生成 |

## 输入输出
**输入**:
- skill: 目标技能 (如: Python后端开发)
- level: 当前水平 (beginner/intermediate/advanced)
- weeks: 学习周期 (如: 12)
- email: 用户邮箱

**输出**:
- pdf_url: PDF下载链接
- email_sent: 邮件发送状态
- milestones: 里程碑列表
- highlights: 亮点摘要
