import traceback

print("=== 调试 Flask Web 服务 ===")

# 逐步测试各个模块
try:
    print("1. 测试基本导入...")
    import os
    from dotenv import load_dotenv
    print("基本导入成功")
    
    print("2. 加载环境变量...")
    load_dotenv()
    print("环境变量加载成功")
    
    print("3. 测试 main 模块导入...")
    from main import SmartNotion
    print("main 模块导入成功")
    
    print("4. 测试 SmartNotion 实例创建...")
    smart_notion = SmartNotion()
    print("SmartNotion 实例创建成功")
    
    print("5. 测试 Flask 导入...")
    from flask import Flask
    print("Flask 导入成功")
    
    print("6. 测试 Flask 应用创建...")
    app = Flask(__name__)
    print("Flask 应用创建成功")
    
    print("7. 测试路由定义...")
    @app.route('/')
    def index():
        return 'Hello, World!'
    print("路由定义成功")
    
    print("8. 测试模板渲染...")
    from flask import render_template
    # 测试模板路径
    import os
    template_dir = os.path.join(os.path.dirname(__file__), 'templates')
    print(f"模板目录: {template_dir}")
    print(f"模板目录存在: {os.path.exists(template_dir)}")
    print(f"index.html 存在: {os.path.exists(os.path.join(template_dir, 'index.html'))}")
    
    print("\n所有测试通过！Flask 服务应该可以正常启动")
    
except Exception as e:
    print('错误:', e)
    traceback.print_exc()
