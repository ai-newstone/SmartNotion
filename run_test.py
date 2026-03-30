import traceback

try:
    # 导入 main 模块
    import main
    print("Successfully imported main module")
    
    # 尝试执行主函数逻辑
    print("\n=== Testing SmartNotion ===")
    app = main.SmartNotion()
    print("SmartNotion instance created successfully")
    
    # 测试简单的任务处理
    test_input = "明天早上9点开会，准备PPT"
    print(f"\nTesting process_input with: {test_input}")
    result = app.process_input(test_input)
    print(f"Task creation result: {result}")
    
    print("\nTest completed successfully!")
    
except Exception as e:
    print('Error:', e)
    traceback.print_exc()
