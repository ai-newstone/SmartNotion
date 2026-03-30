import os
from dotenv import load_dotenv
from task_manager import TaskManager
from agent import TaskAgent
from workflow import create_task_workflow

# 加载环境变量
load_dotenv()

class SmartNotion:
    def __init__(self):
        self.task_manager = TaskManager()
        self.agent = TaskAgent()
        self.workflow = create_task_workflow()
    
    def process_input(self, user_input):
        """处理用户输入并生成任务"""
        # 使用工作流处理输入
        initial_state = {
            "tasks": [],
            "user_input": user_input,
            "analysis_result": {},
            "current_task_index": 0,
            "is_processing": False
        }
        
        result = self.workflow.invoke(initial_state)
        
        # 提取任务信息
        tasks = result.get('tasks', [])
        notes = result.get('analysis_result', {}).get('notes', '')
        
        # 创建任务
        for task in tasks:
            self.task_manager.add_task(
                title=task.get('title'),
                description=task.get('description'),
                priority=task.get('priority', 'medium'),
                due_date=task.get('due_date')
            )
        
        return {
            'tasks_created': len(tasks),
            'notes': notes,
            'all_tasks': self.task_manager.get_all_tasks()
        }
    
    def get_daily_summary(self):
        """生成每日任务总结"""
        tasks = self.task_manager.get_all_tasks()
        summary = self.agent.generate_summary(tasks)
        return summary
    
    def update_task(self, task_id, **updates):
        """更新任务"""
        return self.task_manager.update_task(task_id, **updates)
    
    def complete_task(self, task_id):
        """完成任务"""
        return self.task_manager.complete_task(task_id)
    
    def get_all_tasks(self):
        """获取所有任务"""
        return self.task_manager.get_all_tasks()

if __name__ == "__main__":
    app = SmartNotion()
    
    # 示例使用
    print("=== SmartNotion 智能任务管家 ===")
    print("输入您的任务需求，或输入 'summary' 获取每日总结")
    print("输入 'exit' 退出程序")
    
    # 测试模式：自动执行一些测试
    print("\n=== 测试模式 ===")
    print("正在测试任务处理功能...")
    
    # 测试1：添加任务
    test_input = "明天早上9点开会，准备PPT"
    print(f"\n测试输入: {test_input}")
    result = app.process_input(test_input)
    print(f"已创建 {result['tasks_created']} 个任务")
    if result['notes']:
        print(f"备注: {result['notes']}")
    
    # 测试2：获取每日总结
    print("\n=== 每日总结 ===")
    summary = app.get_daily_summary()
    print(summary)
    
    print("\n测试完成！程序将进入交互式模式...")
    print("输入 'exit' 退出程序")
    
    # 交互式模式
    while True:
        try:
            user_input = input("\n请输入: ")
            
            if user_input.lower() == 'exit':
                break
            elif user_input.lower() == 'summary':
                summary = app.get_daily_summary()
                print("\n=== 每日总结 ===")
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