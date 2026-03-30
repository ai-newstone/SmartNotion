import traceback

print("=== 测试意图识别和任务完成逻辑 ===")
try:
    # 导入必要的模块
    import os
    from dotenv import load_dotenv
    
    # 加载环境变量
    load_dotenv()
    print("环境变量加载成功")
    
    # 导入 TaskAgent 和 TaskManager
    from agent import TaskAgent
    from task_manager import TaskManager
    print("模块导入成功")
    
    # 创建实例
    agent = TaskAgent()
    task_manager = TaskManager()
    print("实例创建成功")
    
    # 测试1：添加任务
    print("\n测试1：添加任务")
    task_input = "明天9点去新公司上班"
    print(f"输入: {task_input}")
    
    # 分析输入
    analysis_result = agent.analyze_input(task_input)
    tasks = analysis_result.get('tasks', [])
    
    # 创建任务
    for task in tasks:
        task_manager.add_task(
            title=task.get('title'),
            description=task.get('description'),
            priority=task.get('priority', 'medium'),
            due_date=task.get('due_date')
        )
    
    print(f"已添加 {len(tasks)} 个任务")
    print(f"当前任务列表: {task_manager.get_all_tasks()}")
    
    # 测试2：完成任务
    print("\n测试2：完成任务")
    complete_input = "第一天新公司上班完成了"
    print(f"输入: {complete_input}")
    
    # 分析意图
    intent_result = agent.analyze_intent(complete_input, "")
    print(f"意图分析结果: {intent_result}")
    print(f"结果类型: {type(intent_result)}")
    
    # 确保 intent_result 是字典
    if not isinstance(intent_result, dict):
        # 简单的意图识别逻辑
        user_input_lower = complete_input.lower()
        if any(keyword in user_input_lower for keyword in ['完成', '结束', '完成了', '结束了', '看完了', '看过了', '回来了']):
            intent_result = {
                'intent': 'complete_task',
                'target': complete_input,
                'context': {}
            }
        else:
            intent_result = {
                'intent': 'add_task',
                'target': complete_input,
                'context': {}
            }
    
    # 再次检查，如果意图是 add_task 但包含完成关键词，重新设置为 complete_task
    user_input_lower = complete_input.lower()
    if intent_result.get('intent') == 'add_task' and any(keyword in user_input_lower for keyword in ['完成', '结束', '完成了', '结束了', '看完了', '看过了', '回来了']):
        intent_result['intent'] = 'complete_task'
    
    intent = intent_result.get('intent', 'add_task')
    target = intent_result.get('target')
    
    print(f"最终意图: {intent}, 目标: {target}")
    
    if intent == 'complete_task':
        # 尝试根据目标查找任务
        tasks = task_manager.get_all_tasks()
        print(f"当前任务列表: {tasks}")
        
        # 提取关键词
        import re
        keywords = re.findall(r'[\u4e00-\u9fa5]+', complete_input)
        print(f"提取的关键词: {keywords}")
        
        # 查找包含任意关键词的未完成任务
        related_tasks = []
        for keyword in keywords:
            related_tasks = [task for task in tasks if not task['completed'] and keyword in task['title']]
            print(f"根据关键词 '{keyword}' 找到的任务: {related_tasks}")
            if related_tasks:
                break
        
        if related_tasks:
            # 完成找到的任务
            task = related_tasks[0]
            print(f"完成任务: {task}")
            result = task_manager.complete_task(task['id'])
            if result:
                print(f"已完成任务: {result['title']}")
            else:
                print("完成任务失败")
        else:
            print("没有找到相关的未完成任务")
    else:
        print(f"意图不是 complete_task，而是 {intent}")
    
    # 测试3：再次完成任务
    print("\n测试3：再次完成任务")
    complete_input2 = "9点去新公司上班 完成了"
    print(f"输入: {complete_input2}")
    
    # 分析意图
    intent_result2 = agent.analyze_intent(complete_input2, "")
    print(f"意图分析结果: {intent_result2}")
    
    # 确保 intent_result 是字典
    if not isinstance(intent_result2, dict):
        # 简单的意图识别逻辑
        user_input_lower2 = complete_input2.lower()
        if any(keyword in user_input_lower2 for keyword in ['完成', '结束', '完成了', '结束了', '看完了', '看过了', '回来了']):
            intent_result2 = {
                'intent': 'complete_task',
                'target': complete_input2,
                'context': {}
            }
        else:
            intent_result2 = {
                'intent': 'add_task',
                'target': complete_input2,
                'context': {}
            }
    
    # 再次检查，如果意图是 add_task 但包含完成关键词，重新设置为 complete_task
    user_input_lower2 = complete_input2.lower()
    if intent_result2.get('intent') == 'add_task' and any(keyword in user_input_lower2 for keyword in ['完成', '结束', '完成了', '结束了', '看完了', '看过了', '回来了']):
        intent_result2['intent'] = 'complete_task'
    
    intent2 = intent_result2.get('intent', 'add_task')
    target2 = intent_result2.get('target')
    
    print(f"最终意图: {intent2}, 目标: {target2}")
    
    if intent2 == 'complete_task':
        # 尝试根据目标查找任务
        tasks = task_manager.get_all_tasks()
        print(f"当前任务列表: {tasks}")
        
        # 提取关键词
        keywords = re.findall(r'[\u4e00-\u9fa5]+', complete_input2)
        print(f"提取的关键词: {keywords}")
        
        # 查找包含任意关键词的未完成任务
        related_tasks = []
        for keyword in keywords:
            related_tasks = [task for task in tasks if not task['completed'] and keyword in task['title']]
            print(f"根据关键词 '{keyword}' 找到的任务: {related_tasks}")
            if related_tasks:
                break
        
        if related_tasks:
            # 完成找到的任务
            task = related_tasks[0]
            print(f"完成任务: {task}")
            result = task_manager.complete_task(task['id'])
            if result:
                print(f"已完成任务: {result['title']}")
            else:
                print("完成任务失败")
        else:
            print("没有找到相关的未完成任务")
    else:
        print(f"意图不是 complete_task，而是 {intent2}")
    
    print("\n所有测试完成！")
    
    # 查看最终任务列表
    print("\n最终任务列表:")
    for task in task_manager.get_all_tasks():
        status = "完成" if task['completed'] else "未完成"
        print(f"- [{status}] {task['title']} (优先级: {task['priority']})")

except Exception as e:
    print('错误:', e)
    traceback.print_exc()
