import json
import os
from datetime import datetime

class TaskManager:
    def __init__(self, storage_file='tasks.json'):
        self.storage_file = storage_file
        self.tasks = self._load_tasks()
    
    def _load_tasks(self):
        """从文件加载任务"""
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def _save_tasks(self):
        """保存任务到文件"""
        with open(self.storage_file, 'w', encoding='utf-8') as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=2)
    
    def add_task(self, title, description='', priority='medium', due_date=None):
        """添加新任务"""
        task = {
            'id': len(self.tasks) + 1,
            'title': title,
            'description': description,
            'priority': priority,
            'due_date': due_date,
            'completed': False,
            'created_at': datetime.now().isoformat()
        }
        self.tasks.append(task)
        self._save_tasks()
        return task
    
    def get_all_tasks(self):
        """获取所有任务"""
        return self.tasks
    
    def get_task(self, task_id):
        """根据ID获取任务"""
        for task in self.tasks:
            if task['id'] == task_id:
                return task
        return None
    
    def update_task(self, task_id, **updates):
        """更新任务"""
        task = self.get_task(task_id)
        if task:
            task.update(updates)
            self._save_tasks()
            return task
        return None
    
    def complete_task(self, task_id):
        """完成任务"""
        return self.update_task(task_id, completed=True, completed_at=datetime.now().isoformat())
    
    def delete_task(self, task_id):
        """删除任务"""
        self.tasks = [task for task in self.tasks if task['id'] != task_id]
        self._save_tasks()
        return True