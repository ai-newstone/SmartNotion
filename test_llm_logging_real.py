import os
from agent import TaskAgent

# 检查当前的API密钥设置
print(f"当前OPENAI_API_KEY: {os.getenv('OPENAI_API_KEY')}")

# 测试原始的TaskAgent
agent = TaskAgent()
print(f"是否使用模拟模式: {agent.use_mock}")

# 测试分析输入
print("\n=== 测试分析输入 ===")
user_input = "我明天要去参加会议"
result = agent.analyze_input(user_input)
print(f"分析结果: {result}")

# 测试分析意图
print("\n=== 测试分析意图 ===")
result = agent.analyze_intent(user_input)
print(f"意图分析结果: {result}")

# 测试生成总结
print("\n=== 测试生成总结 ===")
tasks = [
    {"title": "参加会议", "completed": False, "priority": "high"},
    {"title": "完成报告", "completed": True, "priority": "medium"}
]
result = agent.generate_summary(tasks)
print(f"总结结果: {result}")
