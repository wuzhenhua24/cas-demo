"""
高级Agent示例
演示如何创建一个具有多个工具和复杂交互的Agent
"""
import os
import json
from datetime import datetime
from anthropic import Anthropic
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 模拟数据存储
TODO_LIST = []
NOTES = {}

# ===== 工具函数定义 =====

def add_todo(task: str, priority: str = "medium") -> dict:
    """
    添加待办事项

    Args:
        task: 任务描述
        priority: 优先级 (low, medium, high)

    Returns:
        添加的任务信息
    """
    todo_item = {
        "id": len(TODO_LIST) + 1,
        "task": task,
        "priority": priority,
        "created_at": datetime.now().isoformat(),
        "completed": False
    }
    TODO_LIST.append(todo_item)
    return {"status": "success", "todo": todo_item}

def list_todos(filter_priority: str = None) -> dict:
    """
    列出所有待办事项

    Args:
        filter_priority: 可选的优先级过滤 (low, medium, high)

    Returns:
        待办事项列表
    """
    if filter_priority:
        filtered_todos = [t for t in TODO_LIST if t["priority"] == filter_priority]
        return {"todos": filtered_todos, "count": len(filtered_todos)}
    return {"todos": TODO_LIST, "count": len(TODO_LIST)}

def complete_todo(task_id: int) -> dict:
    """
    标记待办事项为完成

    Args:
        task_id: 任务ID

    Returns:
        操作结果
    """
    for todo in TODO_LIST:
        if todo["id"] == task_id:
            todo["completed"] = True
            return {"status": "success", "message": f"任务 {task_id} 已标记为完成"}
    return {"status": "error", "message": f"未找到任务 {task_id}"}

def save_note(title: str, content: str) -> dict:
    """
    保存笔记

    Args:
        title: 笔记标题
        content: 笔记内容

    Returns:
        保存结果
    """
    NOTES[title] = {
        "content": content,
        "created_at": datetime.now().isoformat()
    }
    return {"status": "success", "message": f"笔记 '{title}' 已保存"}

def get_note(title: str) -> dict:
    """
    获取笔记

    Args:
        title: 笔记标题

    Returns:
        笔记内容
    """
    if title in NOTES:
        return {"status": "success", "note": NOTES[title]}
    return {"status": "error", "message": f"未找到笔记 '{title}'"}

def get_current_time() -> dict:
    """
    获取当前时间

    Returns:
        当前时间信息
    """
    now = datetime.now()
    return {
        "datetime": now.isoformat(),
        "date": now.strftime("%Y年%m月%d日"),
        "time": now.strftime("%H:%M:%S"),
        "weekday": now.strftime("%A")
    }

# ===== 工具定义（Anthropic API格式）=====

TOOLS = [
    {
        "name": "add_todo",
        "description": "添加一个新的待办事项到列表中",
        "input_schema": {
            "type": "object",
            "properties": {
                "task": {
                    "type": "string",
                    "description": "任务的描述"
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high"],
                    "description": "任务优先级，默认为medium"
                }
            },
            "required": ["task"]
        }
    },
    {
        "name": "list_todos",
        "description": "列出所有待办事项，可以按优先级过滤",
        "input_schema": {
            "type": "object",
            "properties": {
                "filter_priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high"],
                    "description": "可选的优先级过滤器"
                }
            },
            "required": []
        }
    },
    {
        "name": "complete_todo",
        "description": "将待办事项标记为已完成",
        "input_schema": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "integer",
                    "description": "要完成的任务ID"
                }
            },
            "required": ["task_id"]
        }
    },
    {
        "name": "save_note",
        "description": "保存一个笔记",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "笔记的标题"
                },
                "content": {
                    "type": "string",
                    "description": "笔记的内容"
                }
            },
            "required": ["title", "content"]
        }
    },
    {
        "name": "get_note",
        "description": "获取已保存的笔记",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "要获取的笔记标题"
                }
            },
            "required": ["title"]
        }
    },
    {
        "name": "get_current_time",
        "description": "获取当前的日期和时间",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
]

# 工具执行映射
TOOL_FUNCTIONS = {
    "add_todo": add_todo,
    "list_todos": list_todos,
    "complete_todo": complete_todo,
    "save_note": save_note,
    "get_note": get_note,
    "get_current_time": get_current_time
}

def process_tool_call(tool_name: str, tool_input: dict):
    """处理工具调用"""
    if tool_name in TOOL_FUNCTIONS:
        return TOOL_FUNCTIONS[tool_name](**tool_input)
    else:
        return {"status": "error", "message": f"未知工具: {tool_name}"}

def run_agent_loop(client: Anthropic, user_message: str):
    """运行Agent循环处理用户请求"""
    messages = [{"role": "user", "content": user_message}]

    print(f"\n用户: {user_message}")

    # Agent循环
    iteration = 0
    max_iterations = 10  # 防止无限循环

    while iteration < max_iterations:
        iteration += 1

        # 调用Claude API
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            tools=TOOLS,
            messages=messages
        )

        # 如果Claude想使用工具
        if response.stop_reason == "tool_use":
            # 将Claude的响应添加到消息历史
            messages.append({
                "role": "assistant",
                "content": response.content
            })

            # 处理所有工具调用
            tool_results = []
            for content_block in response.content:
                if content_block.type == "tool_use":
                    tool_name = content_block.name
                    tool_input = content_block.input

                    print(f"  🔧 使用工具: {tool_name}")
                    print(f"     参数: {json.dumps(tool_input, ensure_ascii=False, indent=6)}")

                    # 执行工具
                    result = process_tool_call(tool_name, tool_input)
                    print(f"     结果: {json.dumps(result, ensure_ascii=False, indent=6)}")

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": content_block.id,
                        "content": json.dumps(result, ensure_ascii=False)
                    })

            # 将工具结果添加到消息历史
            messages.append({
                "role": "user",
                "content": tool_results
            })

        # 如果Claude完成了回复
        elif response.stop_reason == "end_turn":
            # 输出最终响应
            for content_block in response.content:
                if hasattr(content_block, "text"):
                    print(f"\nClaude: {content_block.text}")
            break

        else:
            print(f"\n意外的停止原因: {response.stop_reason}")
            break

    if iteration >= max_iterations:
        print("\n警告: 达到最大迭代次数")

def main():
    """运行高级Agent示例"""
    client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    print("=== Claude Agent SDK - 高级Agent示例 ===")
    print("这个Agent可以帮助你管理待办事项和笔记\n")

    # 示例1: 添加多个待办事项
    run_agent_loop(
        client,
        "请帮我添加三个待办事项：1) 完成项目报告（高优先级）2) 买菜（低优先级）3) 给妈妈打电话（中优先级）"
    )

    print("\n" + "="*60 + "\n")

    # 示例2: 查看待办事项
    run_agent_loop(
        client,
        "列出所有高优先级的待办事项"
    )

    print("\n" + "="*60 + "\n")

    # 示例3: 保存笔记并获取时间
    run_agent_loop(
        client,
        "请保存一条笔记，标题是'会议记录'，内容是'今天讨论了新项目的技术方案'。然后告诉我现在几点了。"
    )

    print("\n" + "="*60 + "\n")

    # 示例4: 复杂任务
    run_agent_loop(
        client,
        "完成ID为1的任务，然后列出所有剩余的待办事项，最后读取'会议记录'这条笔记。"
    )

if __name__ == "__main__":
    main()
