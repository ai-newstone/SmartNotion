from flask import Flask, render_template, request, jsonify
from agent import TaskAgent
from task_manager import TaskManager

app = Flask(__name__)

# 初始化组件
agent = TaskAgent()
task_manager = TaskManager()

@app.route('/')
def index():
    tasks = task_manager.get_all_tasks()
    return render_template('index.html', tasks=tasks)

@app.route('/chat', methods=['POST'])
def chat():
    try:
        message = request.form.get('message')
        if not message:
            return jsonify({'response': '请输入消息'})
        
        # 使用AI进行意图识别，而不是硬编码的关键词判断
        intent_analysis = agent.analyze_intent(message)
        intent = intent_analysis.get('intent', 'add_task')
        target = intent_analysis.get('target', message)
        
        print(f"AI 分析意图: {intent}, 目标: {target}")
        
        # 如果目标为空，使用原始消息作为目标
        if not target:
            target = message
        
        if intent == 'add_task':
            # 直接使用用户输入作为任务标题，不使用 agent.analyze_input
            # 这样可以确保任务标题是用户输入的实际内容
            task = task_manager.add_task(
                title=target,
                description=target,
                priority='medium',
                due_date=None
            )
            
            return jsonify({
                'response': f"已添加 1 个任务: {target}",
                'reload_tasks': True
            })
        elif intent == 'complete_task':
            # 完成任务
            try:
                completed = False
                task_id = None
                
                print(f"处理 complete_task 意图，target: {target}")
                
                # 尝试根据目标查找任务
                print(f"尝试根据目标查找任务")
                tasks = task_manager.get_all_tasks()
                print(f"当前任务列表: {tasks}")
                
                # 查找包含目标的未完成任务
                related_tasks = []
                if target:
                    # 移除目标中的时间信息，只保留核心内容
                    import re
                    # 移除时间格式，如 "9点"、"10:30" 等
                    target_no_time = re.sub(r'\d+[:：]?\d*[点分]?', '', target).strip()
                    # 移除日期信息，如 "明天"、"后天" 等
                    target_no_date = re.sub(r'[明后昨]天', '', target_no_time).strip()
                    # 移除修饰词，如 "第一天"、"今天" 等
                    target_no_modifier = re.sub(r'第[一二三四五六七八九十]+天', '', target_no_date).strip()
                    # 移除语气词和虚词，如 "已经"、"非常"、"很"、"的" 等
                    target_no_function_words = re.sub(r'[已经非常很的了，。！？]+', '', target_no_modifier).strip()
                    print(f"移除时间、日期、修饰词和虚词后的目标: {target_no_function_words}")
                    
                    # 提取核心关键词
                    # 提取所有中文词
                    all_chinese_words = re.findall(r'[\u4e00-\u9fa5]+', target_no_function_words)
                    print(f"所有中文词: {all_chinese_words}")
                    
                    # 提取核心名词和动词
                    core_keywords = []
                    if all_chinese_words:
                        # 常见的核心词汇
                        common_core_words = ['早饭', '早餐', '午饭', '午餐', '晚饭', '晚餐', '报告', '文档', '会议', '工作', '任务', '学习', '考试', '运动', '锻炼', '购物', '买东西', '打扫', '清洁', '做饭', '做菜', '上班', '下班', '上学', '放学', '出差', '旅行', '看电影', '看剧', '读书', '看书']
                        
                        # 提取目标中的核心词汇
                        for word in all_chinese_words:
                            if word in common_core_words:
                                core_keywords.append(word)
                        
                        # 如果没有找到常见核心词汇，使用所有中文词
                        if not core_keywords:
                            core_keywords = all_chinese_words
                    
                    print(f"核心关键词: {core_keywords}")
                    
                    # 查找匹配的任务
                    for task in tasks:
                        if not task['completed']:
                            task_title = task['title']
                            task_desc = task.get('description', '')
                            task_text = task_title + ' ' + task_desc
                            
                            # 检查完整匹配
                            if target in task_title or target in task_desc:
                                related_tasks.append(task)
                            # 检查移除时间后的匹配
                            elif target_no_time and (target_no_time in task_title or target_no_time in task_desc):
                                related_tasks.append(task)
                            # 检查移除时间和日期后的匹配
                            elif target_no_date and (target_no_date in task_title or target_no_date in task_desc):
                                related_tasks.append(task)
                            # 检查移除时间、日期和修饰词后的匹配
                            elif target_no_modifier and (target_no_modifier in task_title or target_no_modifier in task_desc):
                                related_tasks.append(task)
                            # 检查移除时间、日期、修饰词和虚词后的匹配
                            elif target_no_function_words and (target_no_function_words in task_title or target_no_function_words in task_desc):
                                related_tasks.append(task)
                            # 检查核心关键词匹配
                            elif core_keywords:
                                # 检查任务文本是否包含任何核心关键词
                                if any(keyword in task_text for keyword in core_keywords):
                                    related_tasks.append(task)
                            # 检查所有中文词匹配
                            elif all_chinese_words:
                                # 检查任务文本是否包含大部分中文词
                                matched_words = sum(1 for word in all_chinese_words if word in task_text)
                                if matched_words >= len(all_chinese_words) * 0.3:  # 至少匹配30%的词
                                    related_tasks.append(task)
                    
                    print(f"根据目标 '{target}' 找到的任务: {related_tasks}")
                
                # 如果没有找到匹配，尝试更宽松的匹配
                if not related_tasks and target:
                    print("没有找到精确匹配，尝试宽松匹配")
                    import re
                    
                    # 提取目标中的核心词汇
                    target_core = re.sub(r'[已经非常很的了，。！？]+', '', target).strip()
                    target_core_words = set(re.findall(r'[\u4e00-\u9fa5]+', target_core))
                    
                    # 提取任务标题中的核心词汇
                    for task in tasks:
                        if not task['completed']:
                            task_title = task['title']
                            task_core = re.sub(r'[已经非常很的了，。！？]+', '', task_title).strip()
                            task_core_words = set(re.findall(r'[\u4e00-\u9fa5]+', task_core))
                            
                            # 检查是否有共同的关键词
                            common_words = task_core_words.intersection(target_core_words)
                            print(f"任务词: {task_core_words}, 目标词: {target_core_words}, 共同词: {common_words}")
                            
                            # 如果有共同词，或者目标词是任务词的子集
                            if common_words or target_core_words.issubset(task_core_words):
                                related_tasks.append(task)
                                break
                            
                            # 特殊处理：检查是否包含常见核心词汇
                            common_core_words = ['早饭', '早餐', '午饭', '午餐', '晚饭', '晚餐', '报告', '文档', '会议', '工作', '任务', '学习', '考试', '运动', '锻炼', '购物', '买东西', '打扫', '清洁', '做饭', '做菜', '上班', '下班', '上学', '放学', '出差', '旅行', '看电影', '看剧', '读书', '看书']
                            task_has_core = any(keyword in task_title for keyword in common_core_words)
                            target_has_core = any(keyword in target for keyword in common_core_words)
                            
                            if task_has_core and target_has_core:
                                # 检查是否有相同的核心词汇
                                task_core_matches = [kw for kw in common_core_words if kw in task_title]
                                target_core_matches = [kw for kw in common_core_words if kw in target]
                                if set(task_core_matches).intersection(set(target_core_matches)):
                                    related_tasks.append(task)
                                    break
                    
                    print(f"宽松匹配找到的任务: {related_tasks}")
                
                if related_tasks:
                    # 完成找到的任务
                    task = related_tasks[0]
                    print(f"完成任务: {task}")
                    result = task_manager.complete_task(task['id'])
                    if result:
                        completed = True
                        return jsonify({
                            'response': f"已将任务 '{task['title']}' 标记为完成！",
                            'reload_tasks': True
                        })
                
                if not completed:
                    return jsonify({
                        'response': f"没有找到与 '{target if target else '指定内容'}' 相关的未完成任务",
                        'reload_tasks': False
                    })
            except Exception as e:
                print(f"处理 complete_task 意图时出错: {e}")
                return jsonify({
                    'response': f"处理完成任务时出现错误: {str(e)}",
                    'reload_tasks': False
                })
        else:
            return jsonify({
                'response': f"意图: {intent}, 目标: {target}",
                'reload_tasks': False
            })
    except Exception as e:
        print(f"错误: {e}")
        return jsonify({
            'response': f"处理消息时出现错误: {str(e)}",
            'reload_tasks': False
        })

@app.route('/tasks')
def get_tasks():
    tasks = task_manager.get_all_tasks()
    return jsonify(tasks)

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
