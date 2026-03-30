#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试早餐任务的意图识别和完成逻辑
"""

from app_simple2 import app
import json

# 测试消息
messages = [
    "我明天要起来做早饭",
    "我明天还要9点前还要写一份报告",
    "早饭已经做好了，非常美味"
]

def test_breakfast_task():
    """测试早餐任务的意图识别和完成逻辑"""
    print("测试早餐任务的意图识别和完成逻辑...")
    
    # 确保Flask应用在测试模式下运行
    app.config['TESTING'] = True
    
    with app.test_client() as client:
        for i, message in enumerate(messages):
            print(f"\n测试消息 {i+1}: {message}")
            
            # 发送POST请求到/chat端点
            response = client.post('/chat', data={'message': message})
            
            # 解析响应
            result = json.loads(response.data)
            print(f"响应: {result['response']}")
            
            # 获取当前任务列表
            tasks_response = client.get('/tasks')
            tasks = json.loads(tasks_response.data)
            print(f"当前任务数量: {len(tasks)}")
            for task in tasks:
                print(f"  - {task['title']} (完成: {task['completed']})")

if __name__ == "__main__":
    test_breakfast_task()
