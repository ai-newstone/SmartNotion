import traceback

print("=== 测试聊天功能 ===")
try:
    # 导入必要的模块
    import os
    from dotenv import load_dotenv
    
    # 加载环境变量
    load_dotenv()
    print("环境变量加载成功")
    
    # 导入 app 模块
    import app
    print("app 模块导入成功")
    
    # 测试 handle_chat_message 函数
    print("\n测试 handle_chat_message 函数...")
    message = "我明天10点要去参加比赛"
    context = ""
    
    response, reload_tasks = app.handle_chat_message(message, context)
    print(f"响应: {response}")
    print(f"是否需要重新加载任务: {reload_tasks}")
    
    print("\n测试通过！")
    
except Exception as e:
    print('错误:', e)
    traceback.print_exc()
