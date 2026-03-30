from flask import Flask, render_template, request, jsonify
from datetime import datetime
from agent import TaskAgent
from task_manager import TaskManager

app = Flask(__name__)
# 延迟初始化组件
agent = None
task_manager = None

def get_agent():
    global agent
    if agent is None:
        agent = TaskAgent()
    return agent

def get_task_manager():
    global task_manager
    if task_manager is None:
        task_manager = TaskManager()
    return task_manager

# 对话记忆存储
conversation_memory = {
    'short_term': [],  # 短期记忆，最近的对话
    'long_term': {
        'recent_task': None,  # 最近提到的任务
        'recent_meeting': None,  # 最近提到的会议
        'completed_meeting': None,  # 已完成的会议
        'task_context': {},  # 任务相关的上下文
        'meeting_context': {}  # 会议相关的上下文
    }    # 长期记忆，关键信息
}

# 记忆管理函数
def add_to_memory(user_message, system_response):
    """添加对话到记忆"""
    # 添加到短期记忆
    conversation_memory['short_term'].append({
        'user': user_message,
        'system': system_response,
        'timestamp': datetime.now().isoformat()
    })
    
    # 只保留最近15条对话，增加记忆容量
    if len(conversation_memory['short_term']) > 15:
        conversation_memory['short_term'] = conversation_memory['short_term'][-15:]
    
    # 提取关键信息到长期记忆
    extract_key_info(user_message, system_response)

def extract_key_info(user_message, system_response):
    """从对话中提取关键信息到长期记忆"""
    import re
    
    # 提取任务相关信息
    task_patterns = [r'任务[\s:：]+([^,，\n]+)', r'添加任务[\s:：]+([^,，\n]+)', r'创建任务[\s:：]+([^,，\n]+)']
    for pattern in task_patterns:
        matches = re.findall(pattern, user_message)
        if matches:
            conversation_memory['long_term']['recent_task'] = matches[-1]
            conversation_memory['long_term']['task_context'][matches[-1]] = {
                'timestamp': datetime.now().isoformat(),
                'context': user_message
            }
            break
    
    # 提取会议相关信息
    meeting_patterns = [r'会议[\s:：]+([^,，\n]+)', r'参加会议[\s:：]+([^,，\n]+)', r'技术大会[\s:：]+([^,，\n]+)']
    for pattern in meeting_patterns:
        matches = re.findall(pattern, user_message)
        if matches:
            conversation_memory['long_term']['recent_meeting'] = matches[-1]
            conversation_memory['long_term']['meeting_context'][matches[-1]] = {
                'timestamp': datetime.now().isoformat(),
                'context': user_message
            }
            break

def get_recent_context():
    """获取最近的对话上下文"""
    context = ""
    # 取最近8条对话，增加上下文长度
    for msg in conversation_memory['short_term'][-8:]:
        context += f"用户: {msg['user']}\n系统: {msg['system']}\n"
    return context

def get_long_term_context():
    """获取长期记忆中的关键信息"""
    context = ""
    if conversation_memory['long_term']['recent_task']:
        context += f"最近提到的任务: {conversation_memory['long_term']['recent_task']}\n"
    if conversation_memory['long_term']['recent_meeting']:
        context += f"最近提到的会议: {conversation_memory['long_term']['recent_meeting']}\n"
    if conversation_memory['long_term']['completed_meeting']:
        context += f"已完成的会议: {conversation_memory['long_term']['completed_meeting']}\n"
    return context

def get_full_context():
    """获取完整的上下文，包括短期和长期记忆"""
    context = "=== 短期记忆 ===\n"
    context += get_recent_context()
    context += "\n=== 长期记忆 ===\n"
    context += get_long_term_context()
    return context

@app.route('/')
def index():
    tasks = get_task_manager().get_all_tasks()
    return render_template('index.html', tasks=tasks)

@app.route('/process', methods=['POST'])
def process():
    user_input = request.form.get('user_input')
    if not user_input:
        return jsonify({'error': '请输入任务需求'})
    
    # 直接使用 agent 分析输入
    result = get_agent().analyze_input(user_input)
    tasks = result.get('tasks', [])
    notes = result.get('notes', '')
    
    # 创建任务
    for task in tasks:
        get_task_manager().add_task(
            title=task.get('title'),
            description=task.get('description'),
            priority=task.get('priority', 'medium'),
            due_date=task.get('due_date')
        )
    
    return jsonify({
        'tasks_created': len(tasks),
        'notes': notes,
        'all_tasks': get_task_manager().get_all_tasks()
    })

@app.route('/summary')
def summary():
    tasks = get_task_manager().get_all_tasks()
    summary = get_agent().generate_summary(tasks)
    return jsonify({'summary': summary})

@app.route('/complete/<int:task_id>', methods=['POST'])
def complete_task(task_id):
    result = get_task_manager().complete_task(task_id)
    if result:
        return jsonify({'success': True, 'task': result})
    else:
        return jsonify({'error': '任务不存在'})

@app.route('/tasks')
def get_tasks():
    tasks = get_task_manager().get_all_tasks()
    return jsonify(tasks)

@app.route('/chat', methods=['POST'])
def chat():
    message = request.form.get('message')
    if not message:
        return jsonify({'response': '请输入消息'})
    
    # 获取完整的上下文，包括短期和长期记忆
    context = get_full_context()
    
    # 处理聊天消息，传入完整上下文
    response, reload_tasks = handle_chat_message(message, context)
    
    # 添加到记忆
    add_to_memory(message, response)
    
    return jsonify({'response': response, 'reload_tasks': reload_tasks})

def handle_chat_message(message, context=""):
    """处理聊天消息，识别意图并执行相应操作"""
    original_message = message
    message = message.lower()
    reload_tasks = False
    
    # 使用Agent分析用户意图
    intent_result = get_agent().analyze_intent(original_message, context)
    intent = intent_result.get('intent', 'add_task')
    target = intent_result.get('target')
    
    # 根据意图执行相应操作
    if intent == 'add_task':
        # 提取任务内容
        task_content = target if target else original_message
        if task_content:
            # 直接使用 agent 分析输入
            result = get_agent().analyze_input(task_content)
            tasks = result.get('tasks', [])
            
            # 创建任务
            for task in tasks:
                get_task_manager().add_task(
                    title=task.get('title'),
                    description=task.get('description'),
                    priority=task.get('priority', 'medium'),
                    due_date=task.get('due_date')
                )
            
            reload_tasks = True
            return f"已添加 {len(tasks)} 个任务", reload_tasks
        else:
            return "请告诉我具体的任务内容", False
    
    elif intent == 'complete_task':
        # 提取任务ID
        import re
        task_id_match = re.search(r'\d+', message)
        if task_id_match:
            task_id = int(task_id_match.group())
            result = get_task_manager().complete_task(task_id)
            if result:
                reload_tasks = True
                return f"已完成任务: {result['title']}", reload_tasks
            else:
                return "任务不存在", False
        else:
            # 尝试根据目标查找任务
            if target:
                tasks = get_task_manager().get_all_tasks()
                # 查找包含目标的未完成任务
                related_tasks = [task for task in tasks if not task['completed'] and target in task['title']]
                
                # 如果没有找到精确匹配，尝试模糊匹配
                if not related_tasks:
                    # 提取目标中的关键词
                    import re
                    keywords = re.findall(r'[\u4e00-\u9fa5]+', target)
                    if keywords:
                        # 查找包含任意关键词的未完成任务
                        for keyword in keywords:
                            related_tasks = [task for task in tasks if not task['completed'] and keyword in task['title']]
                            if related_tasks:
                                break
                
                if related_tasks:
                    # 完成找到的任务
                    task = related_tasks[0]
                    result = get_task_manager().complete_task(task['id'])
                    if result:
                        reload_tasks = True
                        return f"已将任务 '{task['title']}' 标记为完成！", reload_tasks
                # 如果没有找到，尝试从长期记忆中获取最近的任务
                elif conversation_memory['long_term']['recent_task']:
                    # 查找与最近任务相关的未完成任务
                    related_tasks = [task for task in tasks if not task['completed'] and conversation_memory['long_term']['recent_task'] in task['title']]
                    if related_tasks:
                        # 完成找到的任务
                        task = related_tasks[0]
                        result = get_task_manager().complete_task(task['id'])
                        if result:
                            reload_tasks = True
                            return f"已将任务 '{task['title']}' 标记为完成！", reload_tasks
                return f"没有找到与 '{target if target else '指定内容'}' 相关的未完成任务", False
            else:
                # 尝试从长期记忆中获取最近的任务
                if conversation_memory['long_term']['recent_task']:
                    # 查找与最近任务相关的未完成任务
                    tasks = get_task_manager().get_all_tasks()
                    related_tasks = [task for task in tasks if not task['completed'] and conversation_memory['long_term']['recent_task'] in task['title']]
                    if related_tasks:
                        # 完成找到的任务
                        task = related_tasks[0]
                        result = get_task_manager().complete_task(task['id'])
                        if result:
                            reload_tasks = True
                            return f"已完成任务: {result['title']}", reload_tasks
                return "请告诉我要完成的任务ID或任务名称", False
    
    elif intent == 'check_tasks':
        tasks = get_task_manager().get_all_tasks()
        if not tasks:
            return "暂无任务", False
        
        task_list = "当前任务列表：\n"
        for task in tasks:
            status = "完成" if task['completed'] else "未完成"
            task_list += f"- [{status}] {task['title']} (优先级: {task['priority']})\n"
        return task_list, False
    
    elif intent == 'get_summary':
        tasks = get_task_manager().get_all_tasks()
        summary = get_agent().generate_summary(tasks)
        return summary, False
    
    elif intent == 'greet':
        # 检查是否有未完成的任务
        tasks = get_task_manager().get_all_tasks()
        pending_tasks = [task for task in tasks if not task['completed']]
        if pending_tasks:
            return f"你好！我是 SmartNotion 智能助手，你有 {len(pending_tasks)} 个未完成的任务，有什么可以帮你的吗？", False
        else:
            return "你好！我是 SmartNotion 智能助手，有什么可以帮你的吗？", False
    
    elif intent == 'help':
        help_text = "我可以帮助你管理任务，支持以下操作：\n"
        help_text += "1. 添加任务：例如 '添加任务 明天下午3点参加会议'\n"
        help_text += "2. 完成任务：例如 '完成任务 1' 或 '完成刚才提到的任务'\n"
        help_text += "3. 查看任务：例如 '任务列表'\n"
        help_text += "4. 每日总结：例如 '每日总结'\n"
        help_text += "5. 任务完成：例如 '电影《英雄》看完了'、'会议结束了'\n"
        return help_text, False
    
    elif any(keyword in message for keyword in ['是的', '对', '没错', '对的', '好的', '确定', '确认']):
        # 处理用户的确认性回复
        reload_tasks = False
        
        # 检查是否有最近提到的任务需要完成
        if conversation_memory['long_term']['recent_task']:
            # 查找与最近任务相关的未完成任务
            tasks = get_task_manager().get_all_tasks()
            related_tasks = [task for task in tasks if not task['completed'] and conversation_memory['long_term']['recent_task'] in task['title']]
            if related_tasks:
                # 完成找到的任务
                task = related_tasks[0]
                result = get_task_manager().complete_task(task['id'])
                if result:
                    reload_tasks = True
                    return f"已将任务 '{task['title']}' 标记为完成！", reload_tasks
            return f"没有找到与 '{conversation_memory['long_term']['recent_task']}' 相关的未完成任务", False
        
        # 检查是否有最近提到的会议需要完成
        elif conversation_memory['long_term']['recent_meeting']:
            # 查找与最近会议相关的未完成任务
            tasks = get_task_manager().get_all_tasks()
            meeting_tasks = [task for task in tasks if not task['completed'] and ('会议' in task['title'] or 'meeting' in task['title'].lower())]
            if meeting_tasks:
                # 完成第一个找到的会议任务
                task = meeting_tasks[0]
                result = get_task_manager().complete_task(task['id'])
                if result:
                    reload_tasks = True
                    conversation_memory['long_term']['completed_meeting'] = task['title']
                    return f"已将会议任务 '{task['title']}' 标记为完成！", reload_tasks
            return f"没有找到与 '{conversation_memory['long_term']['recent_meeting']}' 相关的未完成会议任务", False
        
        else:
            return "我需要更多信息来理解你要确认什么，你是想完成某个任务或会议吗？", False
    
    else:
        # 尝试作为任务输入处理
        result = get_agent().analyze_input(original_message)
        tasks = result.get('tasks', [])
        
        # 创建任务
        for task in tasks:
            get_task_manager().add_task(
                title=task.get('title'),
                description=task.get('description'),
                priority=task.get('priority', 'medium'),
                due_date=task.get('due_date')
            )
        
        if len(tasks) > 0:
            reload_tasks = True
            response = f"已添加 {len(tasks)} 个任务"
            # 更新长期记忆
            if len(tasks) > 0:
                conversation_memory['long_term']['recent_task'] = get_task_manager().get_all_tasks()[-1]['title']
            return response, reload_tasks
        else:
            # 根据上下文生成更有针对性的回复
            if conversation_memory['long_term']['recent_task']:
                return f"我看到你最近提到了任务 '{conversation_memory['long_term']['recent_task']}'，你想对这个任务做什么？", False
            elif conversation_memory['long_term']['recent_meeting']:
                return f"我看到你最近提到了会议 '{conversation_memory['long_term']['recent_meeting']}'，会议进行得怎么样？", False
            else:
                # 检查是否有未完成的任务
                tasks = get_task_manager().get_all_tasks()
                pending_tasks = [task for task in tasks if not task['completed']]
                if pending_tasks:
                    return f"你有 {len(pending_tasks)} 个未完成的任务，需要我帮你做什么？", False
                else:
                    return "抱歉，我不太理解你的意思。你可以尝试说 '帮助' 来了解我能做什么，或者直接告诉我你需要完成什么任务。", False

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)