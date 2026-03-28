# 简单测试脚本
print("=== 测试开始 ===")

# 测试任务管理器
print("\n测试 TaskManager:")
try:
    from task_manager import TaskManager
    tm = TaskManager()
    # 添加测试任务
    task = tm.add_task(
        title="测试任务",
        description="这是一个测试任务",
        priority="high",
        due_date="2026-03-29"
    )
    print(f"添加任务成功: {task['title']}")
    
    # 获取所有任务
    tasks = tm.get_all_tasks()
    print(f"当前任务数量: {len(tasks)}")
    
    # 完成任务
    if tasks:
        task_id = tasks[0]['id']
        completed_task = tm.complete_task(task_id)
        print(f"完成任务成功: {completed_task['title']}")
    
    print("TaskManager 测试通过!")
except Exception as e:
    print(f"TaskManager 测试失败: {e}")

# 测试智能代理
print("\n测试 TaskAgent:")
try:
    from agent import TaskAgent
    agent = TaskAgent()
    
    # 测试输入分析
    analysis = agent.analyze_input("我需要完成以下任务：1. 明天下午3点参加团队会议 2. 完成项目报告，优先级高")
    print(f"分析结果: {analysis}")
    
    # 测试总结生成
    summary = agent.generate_summary([])
    print(f"总结结果: {summary}")
    
    print("TaskAgent 测试通过!")
except Exception as e:
    print(f"TaskAgent 测试失败: {e}")

print("\n=== 测试完成 ===")