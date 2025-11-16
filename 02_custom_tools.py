"""
自定义工具示例
演示如何定义和使用自定义工具
"""
import os
from anthropic import Anthropic
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 定义自定义工具
def get_weather(location: str, unit: str = "celsius") -> dict:
    """
    获取指定地点的天气信息（模拟数据）

    Args:
        location: 城市名称
        unit: 温度单位 (celsius 或 fahrenheit)

    Returns:
        包含天气信息的字典
    """
    # 这是一个模拟的天气API
    weather_data = {
        "北京": {"temp": 15, "condition": "晴朗", "humidity": 45},
        "上海": {"temp": 20, "condition": "多云", "humidity": 65},
        "深圳": {"temp": 25, "condition": "小雨", "humidity": 80},
    }

    data = weather_data.get(location, {"temp": 18, "condition": "未知", "humidity": 50})

    if unit == "fahrenheit":
        data["temp"] = data["temp"] * 9/5 + 32
        data["unit"] = "°F"
    else:
        data["unit"] = "°C"

    return {
        "location": location,
        "temperature": data["temp"],
        "condition": data["condition"],
        "humidity": data["humidity"],
        "unit": data["unit"]
    }

def calculate(operation: str, a: float, b: float) -> float:
    """
    执行基础数学运算

    Args:
        operation: 运算类型 (add, subtract, multiply, divide)
        a: 第一个数字
        b: 第二个数字

    Returns:
        运算结果
    """
    operations = {
        "add": lambda x, y: x + y,
        "subtract": lambda x, y: x - y,
        "multiply": lambda x, y: x * y,
        "divide": lambda x, y: x / y if y != 0 else "Error: Division by zero"
    }

    if operation in operations:
        return operations[operation](a, b)
    else:
        return "Error: Unknown operation"

# 工具定义（按照Anthropic API格式）
TOOLS = [
    {
        "name": "get_weather",
        "description": "获取指定城市的当前天气信息，包括温度、天气状况和湿度",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "城市名称，例如：北京、上海、深圳"
                },
                "unit": {
                    "type": "string",
                    "enum": ["celsius", "fahrenheit"],
                    "description": "温度单位，默认为celsius（摄氏度）"
                }
            },
            "required": ["location"]
        }
    },
    {
        "name": "calculate",
        "description": "执行基础的数学运算（加、减、乘、除）",
        "input_schema": {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["add", "subtract", "multiply", "divide"],
                    "description": "要执行的运算类型"
                },
                "a": {
                    "type": "number",
                    "description": "第一个数字"
                },
                "b": {
                    "type": "number",
                    "description": "第二个数字"
                }
            },
            "required": ["operation", "a", "b"]
        }
    }
]

# 工具执行映射
TOOL_FUNCTIONS = {
    "get_weather": get_weather,
    "calculate": calculate
}

def process_tool_call(tool_name: str, tool_input: dict):
    """处理工具调用"""
    if tool_name in TOOL_FUNCTIONS:
        return TOOL_FUNCTIONS[tool_name](**tool_input)
    else:
        return f"Error: Unknown tool {tool_name}"

def main():
    """运行自定义工具示例"""
    client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    print("=== Claude Agent SDK - 自定义工具示例 ===\n")

    # 用户查询
    user_message = "请帮我查询北京的天气，然后计算 25 乘以 4 等于多少。"
    print(f"用户: {user_message}\n")

    # 消息历史
    messages = [{"role": "user", "content": user_message}]

    # Agent循环
    while True:
        # 调用Claude API
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2048,
            tools=TOOLS,
            messages=messages
        )

        print(f"Stop Reason: {response.stop_reason}")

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

                    print(f"\n🔧 调用工具: {tool_name}")
                    print(f"   参数: {tool_input}")

                    # 执行工具
                    result = process_tool_call(tool_name, tool_input)
                    print(f"   结果: {result}")

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": content_block.id,
                        "content": str(result)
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

    print(f"\n使用的tokens: {response.usage.input_tokens} 输入, {response.usage.output_tokens} 输出")

if __name__ == "__main__":
    main()
