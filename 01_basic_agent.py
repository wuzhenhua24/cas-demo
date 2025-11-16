"""
基础Agent示例
演示如何创建一个简单的Claude Agent并进行对话
"""
import os
from anthropic import Anthropic
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def main():
    """运行基础Agent示例"""
    # 初始化Anthropic客户端
    client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    print("=== Claude Agent SDK - 基础示例 ===\n")

    # 创建一个简单的消息
    user_message = "你好！请简单介绍一下你自己，以及你能做什么。"
    print(f"用户: {user_message}\n")

    # 调用Claude API
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[
            {"role": "user", "content": user_message}
        ]
    )

    # 输出响应
    print(f"Claude: {response.content[0].text}\n")
    print(f"使用的tokens: {response.usage.input_tokens} 输入, {response.usage.output_tokens} 输出")

if __name__ == "__main__":
    main()
