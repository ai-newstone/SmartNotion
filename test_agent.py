import traceback

print("=== 测试 TaskAgent.analyze_intent 方法 ===")
try:
    # 导入必要的模块
    import os
    from dotenv import load_dotenv
    
    # 加载环境变量
    load_dotenv()
    print("环境变量加载成功")
    
    # 导入 TaskAgent
    from agent import TaskAgent
    print("TaskAgent 导入成功")
    
    # 创建 TaskAgent 实例
    agent = TaskAgent()
    print("TaskAgent 实例创建成功")
    
    # 测试 analyze_intent 方法
    print("\n测试 analyze_intent 方法...")
    user_input = "我明天10点要去参加比赛"
    context = ""
    
    result = agent.analyze_intent(user_input, context)
    print(f"分析结果类型: {type(result)}")
    print(f"分析结果: {result}")
    
    # 检查结果是否是字典
    if isinstance(result, dict):
        print("分析结果是字典，包含以下键:")
        for key, value in result.items():
            print(f"  {key}: {value}")
    else:
        print("错误: 分析结果不是字典！")
    
    print("\n测试通过！")
    
except Exception as e:
    print('错误:', e)
    traceback.print_exc()
