import traceback
import sys

print("=== 简单测试模式 ===")
print(f"Python 版本: {sys.version}")
try:
    # 导入必要的模块
    import os
    from dotenv import load_dotenv
    
    # 加载环境变量
    load_dotenv()
    print("环境变量加载成功")
    
    # 测试环境变量
    api_key = os.getenv('OPENAI_API_KEY')
    print(f"OpenAI API Key: {'已设置' if api_key else '未设置'}")
    
    # 导入 SmartNotion
    from main import SmartNotion
    print("SmartNotion 导入成功")
    
    # 创建实例
    app = SmartNotion()
    print("SmartNotion 实例创建成功")
    
    # 测试简单功能
    print("\n测试任务处理...")
    print("开始调用 process_input")
    test_input = "测试任务"
    result = app.process_input(test_input)
    print("process_input 调用完成")
    print(f"任务处理结果: {result}")
    
    print("\n测试每日总结...")
    summary = app.get_daily_summary()
    print(f"每日总结: {summary}")
    
    print("\n所有测试通过！")
    
except Exception as e:
    print('错误:', e)
    traceback.print_exc()
