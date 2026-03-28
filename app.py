from flask import Flask, render_template, request, jsonify
from main import SmartNotion

app = Flask(__name__)
smart_notion = SmartNotion()

@app.route('/')
def index():
    tasks = smart_notion.get_all_tasks()
    return render_template('index.html', tasks=tasks)

@app.route('/process', methods=['POST'])
def process():
    user_input = request.form.get('user_input')
    if not user_input:
        return jsonify({'error': '请输入任务需求'})
    
    result = smart_notion.process_input(user_input)
    return jsonify(result)

@app.route('/summary')
def summary():
    summary = smart_notion.get_daily_summary()
    return jsonify({'summary': summary})

@app.route('/complete/<int:task_id>', methods=['POST'])
def complete_task(task_id):
    result = smart_notion.complete_task(task_id)
    if result:
        return jsonify({'success': True, 'task': result})
    else:
        return jsonify({'error': '任务不存在'})

@app.route('/tasks')
def get_tasks():
    tasks = smart_notion.get_all_tasks()
    return jsonify(tasks)

@app.route('/chat', methods=['POST'])
def chat():
    message = request.form.get('message')
    if not message:
        return jsonify({'response': '请输入消息'})
    
    # 处理聊天消息
    response, reload_tasks = handle_chat_message(message)
    
    return jsonify({'response': response, 'reload_tasks': reload_tasks})

def handle_chat_message(message):
    """处理聊天消息，识别意图并执行相应操作"""
    message = message.lower()
    reload_tasks = False
    
    # 识别意图
    if any(keyword in message for keyword in ['添加任务', '创建任务', '新建任务']):
        # 提取任务内容
        task_content = message.replace('添加任务', '').replace('创建任务', '').replace('新建任务', '').strip()
        if task_content:
            result = smart_notion.process_input(task_content)
            reload_tasks = True
            return f"已添加 {result['tasks_created']} 个任务", reload_tasks
        else:
            return "请告诉我具体的任务内容", False
    
    elif any(keyword in message for keyword in ['完成任务', '标记完成']):
        # 提取任务ID
        import re
        task_id_match = re.search(r'\d+', message)
        if task_id_match:
            task_id = int(task_id_match.group())
            result = smart_notion.complete_task(task_id)
            if result:
                reload_tasks = True
                return f"已完成任务: {result['title']}", reload_tasks
            else:
                return "任务不存在", False
        else:
            return "请告诉我要完成的任务ID", False
    
    elif any(keyword in message for keyword in ['任务列表', '查看任务', '所有任务']):
        tasks = smart_notion.get_all_tasks()
        if not tasks:
            return "暂无任务", False
        
        task_list = "当前任务列表：\n"
        for task in tasks:
            status = "完成" if task['completed'] else "未完成"
            task_list += f"- [{status}] {task['title']} (优先级: {task['priority']})\n"
        return task_list, False
    
    elif any(keyword in message for keyword in ['每日总结', '总结', '今天的任务']):
        summary = smart_notion.get_daily_summary()
        return summary, False
    
    elif any(keyword in message for keyword in ['你好', 'hi', 'hello', '您好']):
        return "你好！我是 SmartNotion 智能助手，有什么可以帮你的吗？", False
    
    elif any(keyword in message for keyword in ['帮助', '功能', '使用']):
        help_text = "我可以帮助你管理任务，支持以下操作：\n"
        help_text += "1. 添加任务：例如 '添加任务 明天下午3点参加会议'\n"
        help_text += "2. 完成任务：例如 '完成任务 1'\n"
        help_text += "3. 查看任务：例如 '任务列表'\n"
        help_text += "4. 每日总结：例如 '每日总结'\n"
        return help_text, False
    
    elif any(keyword in message for keyword in ['结束', '圆满结束', '完成', '结束了', '完成了']):
        # 识别会议结束相关消息
        reload_tasks = False
        if any(keyword in message for keyword in ['会议', '大会', '技术大会', '会议结束']):
            # 查找相关的会议任务
            tasks = smart_notion.get_all_tasks()
            meeting_tasks = [task for task in tasks if not task['completed'] and ('会议' in task['title'] or 'meeting' in task['title'].lower())]
            
            if meeting_tasks:
                # 完成第一个找到的会议任务
                task = meeting_tasks[0]
                result = smart_notion.complete_task(task['id'])
                if result:
                    reload_tasks = True
                    return f"已将会议任务 '{task['title']}' 标记为完成", reload_tasks
            else:
                return "没有找到未完成的会议任务", False
        return "我需要更多信息来理解你的请求", False
    
    else:
        # 尝试作为任务输入处理
        result = smart_notion.process_input(message)
        if result['tasks_created'] > 0:
            reload_tasks = True
            return f"已添加 {result['tasks_created']} 个任务", reload_tasks
        else:
            return "抱歉，我不太理解你的意思。你可以尝试说 '帮助' 来了解我能做什么。", False

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)