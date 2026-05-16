# 🎓 AI 学习路径规划师

一个基于 LangGraph 的智能学习路径规划系统，能够根据目标技能、当前水平和学习周期，自动生成系统化的学习路径 PDF 并发送到用户邮箱。

## ✨ 核心功能

- **智能知识点拆解**：使用大语言模型将目标技能拆解为系统化的知识点树，包含难度等级、学时估算和前置依赖关系
- **多源资源聚合**：通过 Web Search 搜索课程、书籍、视频、教程等多类型学习资源
- **配套练习生成**：为每个知识点生成难度匹配的练习题和编程任务
- **递进项目推荐**：推荐 3 个递进难度的实战项目，从入门到精通
- **周计划编排**：综合所有信息编排每周学习大纲，包含每日学习安排、资源和练习
- **PDF 输出**：生成专业的学习路线图 PDF 文档
- **邮件推送**：自动发送学习路径到用户邮箱

## 🏗️ 工作流架构

```
输入: 目标技能 + 当前水平 + 学习周期(周) + 邮箱
              │
              ▼
     ┌──────────────────────────────┐
     │ ① input_parse [Task]         │
     │ 解析学习目标/水平/周期         │
     └─────────────┬────────────────┘
                   │
                   ▼
     ┌──────────────────────────────┐
     │ ② knowledge_decompose [Agent]│
     │ 将技能拆解为N个知识点          │
     └─────────────┬────────────────┘
                   │
         ┌─────────┼─────────┬──────────┐
         │         │         │          │
         ▼         ▼         ▼          ▼
   ┌────────┐ ┌────────┐ ┌────────┐ 
   │③资源   │ │④练习    │ │⑤项目    │  ← 3路并行
   │搜索    │ │题生成   │ │推荐     │
   │[Task]  │ │[Agent] │ │[Agent]  │
   └───┬────┘ └───┬────┘ └───┬────┘
       │         │         │    
       └─────────┼─────────┘
                 │ (汇聚)
                 ▼
     ┌──────────────────────────────┐
     │ ⑥ path_sorting [Agent]       │
     │ 综合4路结果 → 排序 → 按周编排  │
     └─────────────┬────────────────┘
                   │
                   ▼
     ┌──────────────────────────────────────┐
     │ ⑦ weekly_detail_loop [looparray]     │
     │  子图循环: 逐周生成详细学习计划        │
     └─────────────┬────────────────────────┘
                   │
                   ▼
     ┌──────────────────────────────┐
     │ ⑧ pdf_gen [Task]             │
     │ 生成学习路线图 PDF             │
     └─────────────┬────────────────┘
                   │
                   ▼
     ┌──────────────────────────────┐
     │ ⑨ email_push [Task]          │
     │ 发送 PDF 到用户邮箱            │
     └─────────────┬────────────────┘
                   │
                   ▼
         输出: { pdf_url, email_sent, milestones, ... }
```

## 🚀 快速开始

### 本地运行

```bash
# 运行完整工作流
bash scripts/local_run.sh -m flow

# 运行单个节点
bash scripts/local_run.sh -m node -n knowledge_decompose
```

### HTTP 服务

```bash
# 启动 HTTP 服务
bash scripts/http_run.sh -m http -p 5000

# 调用接口
curl -X POST http://localhost:5000/run \
  -H "Content-Type: application/json" \
  -d '{
    "skill": "Python后端开发",
    "level": "beginner",
    "weeks": 12,
    "email": "your@email.com"
  }'
```

### API 参数说明

| 参数 | 类型 | 必填 | 说明 |
|-----|------|-----|------|
| skill | string | ✅ | 目标技能，如 "Python后端开发"、"前端开发"、"机器学习" |
| level | string | ✅ | 当前水平：beginner(入门) / intermediate(中级) / advanced(高级) |
| weeks | int | ✅ | 学习周期（周数），建议 4-24 周 |
| email | string | ✅ | 接收学习路径 PDF 的邮箱地址 |

### 返回结果示例

```json
{
  "skill": "Python后端开发",
  "level": "beginner",
  "total_weeks": 12,
  "total_hours": 120,
  "milestones": [
    {"week": 4, "milestone": "能独立编写Python脚本"},
    {"week": 8, "milestone": "能搭建Flask Web应用"},
    {"week": 12, "milestone": "能完成API服务平台"}
  ],
  "pdf_url": "https://xxx/learning_path.pdf",
  "email_sent": true,
  "highlights": ["3个实战项目", "120h系统学习", "从零到就业"]
}
```

## 📁 项目结构

```
├── config/                          # LLM 配置文件
│   ├── knowledge_decompose_llm_cfg.json   # 知识点拆解配置 (pro模型)
│   ├── question_gen_llm_cfg.json          # 练习题生成配置 (lite模型)
│   ├── project_recommend_llm_cfg.json     # 项目推荐配置 (lite模型)
│   ├── path_sorting_llm_cfg.json          # 路径编排配置 (pro模型)
│   └── week_detail_gen_llm_cfg.json       # 每周详情配置 (lite模型)
├── src/
│   ├── graphs/                      # 工作流核心代码
│   │   ├── state.py                 # 状态定义
│   │   ├── graph.py                 # 主图编排
│   │   ├── loop_graph.py            # 子图定义
│   │   └── nodes/                   # 节点实现
│   │       ├── input_parse_node.py
│   │       ├── knowledge_decompose_node.py
│   │       ├── resource_search_node.py
│   │       ├── question_gen_node.py
│   │       ├── project_recommend_node.py
│   │       ├── path_sorting_node.py
│   │       ├── weekly_detail_loop_node.py
│   │       ├── pdf_gen_node.py
│   │       └── email_push_node.py
│   └── main.py                      # 运行入口
├── AGENTS.md                        # 项目结构索引
└── README.md                        # 本文件
```

## 🔧 节点说明

| 节点 | 类型 | 功能 | 模型 |
|-----|------|------|------|
| input_parse | Task | 解析输入参数，验证格式 | - |
| knowledge_decompose | Agent | 知识点拆解，生成知识树 | doubao-seed-2-0-pro |
| resource_search | Task | Web Search 搜索学习资源 | - |
| question_gen | Agent | 生成配套练习题 | doubao-seed-2-0-lite |
| project_recommend | Agent | 推荐递进难度项目 | doubao-seed-2-0-lite |
| path_sorting | Agent | 编排每周学习大纲 | doubao-seed-2-0-pro |
| weekly_detail_loop | LoopArray | 循环生成每周详情 | 子图调用 |
| pdf_gen | Task | 生成学习路径 PDF | - |
| email_push | Task | 发送邮件 | - |

## 🛠️ 技术栈

- **工作流框架**：LangGraph 1.0
- **大语言模型**：豆包系列 (pro + lite 分层降本)
- **Web 搜索**：coze-coding-dev-sdk SearchClient
- **文档生成**：coze-coding-dev-sdk DocumentGenerationClient
- **邮件推送**：SMTP (IMAP/SMTP 集成)

## 📄 输出示例

生成的学习路径 PDF 包含：

1. **总览页**：技能名称、学习周期、总学时、里程碑
2. **学习路线图**：可视化进度条展示每周主题和学时
3. **每周详情**：
   - 每日学习安排（周一至周五）
   - 具体学习资源链接
   - 配套练习题
   - 周末小项目
4. **推荐资源汇总**：课程、书籍、视频、教程
5. **里程碑检查点**：阶段性学习目标

## 📝 许可证

MIT License
