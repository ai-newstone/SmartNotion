# 测试工作流集成
print("=== 测试工作流集成 ===")

try:
    from main import SmartNotion
    
    # 创建应用实例
    app = SmartNotion()
    print("SmartNotion 实例创建成功")
    
    # 测试处理用户输入
    print("\n测试处理用户输入:")
    user_input = "我需要完成以下任务：1. 明天下午3点参加团队会议 2. 完成项目报告，优先级高"
    print(f"用户输入: {user_input}")
    
    result = app.process_input(user_input)
    print(f"已创建 {result['tasks_created']} 个任务")
    if result['notes']:
        print(f"备注: {result['notes']}")
    print("当前任务列表:")
    for task in result['all_tasks']:
        status = "完成" if task['completed'] else "未完成"
        print(f"- [{status}] {task['title']} (优先级: {task['priority']})")
    
    # 测试获取每日总结
    print("\n测试获取每日总结:")
    summary = app.get_daily_summary()
    print("=== 每日总结 ===")
    print(summary)
    
    print("\n工作流集成测试通过!")
except Exception as e:
    print(f"测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n=== 测试完成 ===")