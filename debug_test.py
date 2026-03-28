# 调试测试脚本
import traceback

print("=== 调试测试 ===")

try:
    print("1. 导入 main 模块...")
    from main import SmartNotion
    print("✓ main 模块导入成功")
    
    print("2. 创建 SmartNotion 实例...")
    app = SmartNotion()
    print("✓ SmartNotion 实例创建成功")
    
    print("3. 测试处理用户输入...")
    result = app.process_input("测试任务")
    print(f"✓ 处理结果: {result}")
    
    print("4. 测试获取任务列表...")
    tasks = app.get_all_tasks()
    print(f"✓ 任务列表: {tasks}")
    
    print("\n所有测试通过!")
    
except Exception as e:
    print(f"\n✗ 测试失败: {e}")
    print("\n详细错误信息:")
    traceback.print_exc()

print("\n=== 测试完成 ===")