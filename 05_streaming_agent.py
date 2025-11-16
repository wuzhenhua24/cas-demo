"""
流式响应示例
演示如何使用Claude Agent SDK进行流式对话
"""
import os
from anthropic import Anthropic
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def main():
    """运行流式响应示例"""
    client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    print("=== Claude Agent SDK - 流式响应示例 ===\n")

    # 用户消息
    user_message = "请详细解释一下什么是机器学习，以及它的主要应用领域。"
    print(f"用户: {user_message}\n")
    print("Claude: ", end="", flush=True)

    # 使用流式API
    with client.messages.stream(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        messages=[
            {"role": "user", "content": user_message}
        ]
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)

    print("\n")

    # 获取最终消息
    message = stream.get_final_message()
    print(f"\n使用的tokens: {message.usage.input_tokens} 输入, {message.usage.output_tokens} 输出")

def interactive_streaming():
    """交互式流式对话"""
    client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    print("\n=== 交互式流式对话 ===")
    print("提示: 输入 'quit' 或 'exit' 退出对话\n")

    conversation_history = []

    while True:
        user_input = input("你: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ['quit', 'exit', '退出']:
            print("\n再见！")
            break

        conversation_history.append({
            "role": "user",
            "content": user_input
        })

        print("\nClaude: ", end="", flush=True)

        try:
            with client.messages.stream(
                model="claude-sonnet-4-20250514",
                max_tokens=2048,
                messages=conversation_history
            ) as stream:
                assistant_response = ""
                for text in stream.text_stream:
                    print(text, end="", flush=True)
                    assistant_response += text

            # 添加助手回复到历史
            conversation_history.append({
                "role": "assistant",
                "content": assistant_response
            })

            print("\n")

        except Exception as e:
            print(f"\n错误: {e}\n")

if __name__ == "__main__":
    # 运行基础示例
    main()

    # 运行交互式示例
    interactive_streaming()
