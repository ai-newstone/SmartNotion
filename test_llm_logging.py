from agent import TaskAgent

# 创建TaskAgent实例
agent = TaskAgent()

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
