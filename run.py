#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SmartNotion 智能任务管家启动脚本
"""

import traceback
import sys

def main():
    print("=== SmartNotion 智能任务管家 ===")
    print("正在启动...")
    
    try:
        # 导入必要的模块
        import os
        from dotenv import load_dotenv
        
        # 加载环境变量
        load_dotenv()
        print("环境变量加载成功")
        
        # 测试环境变量
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            print("OpenAI API Key: 已设置")
        else:
            print("OpenAI API Key: 未设置，将使用模拟模式")
        
        # 导入 SmartNotion
        from main import SmartNotion
        print("SmartNotion 导入成功")
        
        # 创建实例
        app = SmartNotion()
        print("SmartNotion 实例创建成功")
        
        # 进入交互式模式
        print("\n=== 交互式模式 ===")
        print("输入您的任务需求，或输入 'summary' 获取每日总结")
        print("输入 'exit' 退出程序")
        
        while True:
            try:
                user_input = input("\n请输入: ")
                
                if user_input.lower() == 'exit':
                    print("程序已退出")
                    break
                elif user_input.lower() == 'summary':
                    print("\n=== 每日总结 ===")
                    summary = app.get_daily_summary()
                    print(summary)
                else:
                    result = app.process_input(user_input)
                    print(f"\n已创建 {result['tasks_created']} 个任务")
                    if result['notes']:
                        print(f"备注: {result['notes']}")
                    print("\n当前任务列表:")
                    for task in result['all_tasks']:
                        status = "完成" if task['completed'] else "未完成"
                        print(f"- [{status}] {task['title']} (优先级: {task['priority']})")
                        if task['description']:
                            print(f"  描述: {task['description']}")
                        if task['due_date']:
                            print(f"  截止日期: {task['due_date']}")
            except EOFError:
                # 处理非交互式环境中的 EOFError
                print("\n程序已退出")
                break
            except KeyboardInterrupt:
                # 处理 Ctrl+C 中断
                print("\n程序已退出")
                break
                
    except Exception as e:
        print('启动失败:', e)
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
