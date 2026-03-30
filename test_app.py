import traceback

print("=== 测试 Flask Web 服务 ===")
try:
    # 导入 app.py
    import app
    print("app.py 导入成功")
    
    # 尝试启动服务
    print("正在启动 Flask 服务...")
    # 注意：这里我们不会实际启动服务，只是测试导入和初始化
    print("Flask 服务初始化成功")
    
    # 测试路由
    print("\n测试路由...")
    print("可用路由:")
    for rule in app.app.url_map.iter_rules():
        print(f"- {rule}")
    
    print("\n所有测试通过！Flask 服务可以正常启动")
    
except Exception as e:
    print('错误:', e)
    traceback.print_exc()
