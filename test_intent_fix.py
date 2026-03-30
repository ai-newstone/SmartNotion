#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试意图识别逻辑，特别是完成任务的意图识别
"""

from app_simple2 import app
import json
import requests

# 测试消息
messages = [
    "明天9点去新公司上班",
    "第一天新公司上班完成了",
    "9点去新公司上班 完成了"
]

def test_intent_recognition():
    """测试意图识别逻辑"""
    print("测试意图识别逻辑...")
    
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
    test_intent_recognition()
