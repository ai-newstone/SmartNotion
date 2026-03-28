# 测试Flask应用
print("=== 测试Flask应用 ===")

try:
    from app import app
    print("Flask应用导入成功")
    
    # 测试应用是否能正常初始化
    with app.test_client() as client:
        # 测试根路径
        response = client.get('/')
        print(f"根路径状态码: {response.status_code}")
        
        # 测试获取任务列表
        response = client.get('/tasks')
        print(f"获取任务列表状态码: {response.status_code}")
        print(f"任务列表响应: {response.json}")
    
    print("Flask应用测试通过!")
except Exception as e:
    print(f"测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n=== 测试完成 ===")