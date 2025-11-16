# Claude Agent SDK Python Demo

这是一个基于 Claude Agent SDK 的 Python 示例项目，展示了如何使用 Anthropic 的 Claude API 创建智能对话Agent。

## 📚 项目简介

本项目包含多个示例，从基础到高级，帮助你学习如何：
- 创建基础的Claude对话Agent
- 定义和使用自定义工具
- 实现交互式对话
- 构建具有复杂功能的Agent
- 使用流式响应提升用户体验

## 🚀 快速开始

### 1. 环境准备

确保你已安装 Python 3.8 或更高版本。

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置API密钥

复制环境变量示例文件并配置你的API密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 Anthropic API 密钥：

```
ANTHROPIC_API_KEY=your_api_key_here
```

你可以在 [Anthropic Console](https://console.anthropic.com/) 获取API密钥。

## 📖 示例说明

### 01_basic_agent.py - 基础Agent示例

最简单的Claude Agent实现，展示了如何：
- 初始化Anthropic客户端
- 发送消息给Claude
- 接收和处理响应

**运行方式:**
```bash
python 01_basic_agent.py
```

### 02_custom_tools.py - 自定义工具示例

展示如何创建和使用自定义工具，包括：
- 定义工具函数（天气查询、计算器）
- 配置工具schema
- 处理工具调用和结果
- 实现Agent工具循环

**运行方式:**
```bash
python 02_custom_tools.py
```

**功能演示:**
- ✅ 天气查询工具（模拟API）
- ✅ 数学计算器工具
- ✅ 自动工具调用和结果处理

### 03_interactive_chat.py - 交互式对话

创建一个可以持续对话的Agent：
- 维护对话历史
- 上下文感知的回复
- 用户友好的交互界面

**运行方式:**
```bash
python 03_interactive_chat.py
```

**使用提示:**
- 输入消息进行对话
- 输入 `quit` 或 `exit` 退出

### 04_advanced_agent.py - 高级Agent示例

展示一个功能完整的个人助手Agent，包含：
- 待办事项管理（添加、列表、完成）
- 笔记管理（保存、读取）
- 时间查询
- 多工具协同使用

**运行方式:**
```bash
python 04_advanced_agent.py
```

**可用工具:**
- 📝 `add_todo` - 添加待办事项
- 📋 `list_todos` - 列出待办事项
- ✅ `complete_todo` - 完成待办事项
- 📄 `save_note` - 保存笔记
- 🔍 `get_note` - 获取笔记
- 🕐 `get_current_time` - 获取当前时间

### 05_streaming_agent.py - 流式响应示例

展示如何实现流式对话以获得更好的用户体验：
- 实时显示Claude的回复
- 减少感知延迟
- 流式交互式对话

**运行方式:**
```bash
python 05_streaming_agent.py
```

## 🛠️ 核心概念

### Agent循环

Agent的核心是一个循环，不断处理用户输入和工具调用：

```python
while True:
    # 1. 调用Claude API
    response = client.messages.create(...)

    # 2. 检查是否需要使用工具
    if response.stop_reason == "tool_use":
        # 执行工具
        results = execute_tools(response.content)
        # 将结果返回给Claude
        messages.append(results)

    # 3. 如果完成，返回最终响应
    elif response.stop_reason == "end_turn":
        return response
```

### 工具定义

工具需要遵循特定的schema格式：

```python
{
    "name": "tool_name",
    "description": "工具的描述",
    "input_schema": {
        "type": "object",
        "properties": {
            "param1": {
                "type": "string",
                "description": "参数描述"
            }
        },
        "required": ["param1"]
    }
}
```

### 消息格式

对话历史使用标准的消息格式：

```python
messages = [
    {"role": "user", "content": "用户消息"},
    {"role": "assistant", "content": "助手回复"},
    # 工具调用
    {"role": "assistant", "content": [tool_use_block]},
    {"role": "user", "content": [tool_result_block]}
]
```

## 📋 最佳实践

1. **错误处理**: 始终包含try-except块来处理API错误
2. **Token管理**: 注意token使用，避免超出限制
3. **工具设计**: 工具应该单一职责，功能明确
4. **用户体验**: 使用流式响应提供更好的交互体验
5. **安全性**: 不要在代码中硬编码API密钥

## 🔧 常见问题

### Q: 如何获取API密钥？
A: 访问 [Anthropic Console](https://console.anthropic.com/) 注册账号并创建API密钥。

### Q: 支持哪些模型？
A: 示例中使用 `claude-sonnet-4-20250514`，你也可以使用其他Claude模型如 `claude-3-5-sonnet-20241022`、`claude-opus-4-20250514` 等。

### Q: 如何控制响应长度？
A: 通过 `max_tokens` 参数控制最大输出token数。

### Q: 工具调用失败怎么办？
A: 确保工具schema正确，工具函数实现完整，并添加适当的错误处理。

## 📚 学习资源

- [Claude API 文档](https://docs.anthropic.com/)
- [Agent SDK 文档](https://docs.claude.com/en/docs/agent-sdk/python)
- [Tool Use 指南](https://docs.anthropic.com/en/docs/build-with-claude/tool-use)

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这些示例！

## 📄 许可证

MIT License

## 🎯 下一步

1. 尝试运行所有示例
2. 修改工具定义，创建你自己的工具
3. 结合实际需求，构建自定义Agent
4. 探索更多Claude API功能

祝你学习愉快！🎉
