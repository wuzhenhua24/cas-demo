"""
交互式对话示例
演示如何创建一个可以持续对话的Agent
"""
import os
from anthropic import Anthropic
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def main():
    """运行交互式对话Agent"""
    client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    print("=== Claude Agent SDK - 交互式对话示例 ===")
    print("提示: 输入 'quit' 或 'exit' 退出对话\n")

    # 消息历史
    conversation_history = []

    # 对话循环
    while True:
        # 获取用户输入
        user_input = input("你: ").strip()

        if not user_input:
            continue

        # 检查退出命令
        if user_input.lower() in ['quit', 'exit', '退出']:
            print("\n再见！")
            break

        # 添加用户消息到历史
        conversation_history.append({
            "role": "user",
            "content": user_input
        })

        try:
            # 调用Claude API
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=2048,
                messages=conversation_history
            )

            # 获取助手回复
            assistant_message = response.content[0].text

            # 添加助手回复到历史
            conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })

            # 显示回复
            print(f"\nClaude: {assistant_message}\n")

        except Exception as e:
            print(f"\n错误: {e}\n")

if __name__ == "__main__":
    main()
