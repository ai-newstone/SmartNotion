import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class Task(BaseModel):
    title: str = Field(description="任务标题")
    description: Optional[str] = Field(description="任务描述")
    priority: str = Field(description="任务优先级: high, medium, low")
    due_date: Optional[str] = Field(description="任务截止日期")

class InputAnalysis(BaseModel):
    tasks: List[Task] = Field(description="从用户输入中提取的任务列表")
    notes: str = Field(description="对用户输入的额外备注或分析")

class IntentAnalysis(BaseModel):
    intent: str = Field(description="用户意图，如: add_task, complete_task, check_tasks, get_summary, greet, help")
    target: Optional[str] = Field(description="意图的目标，如任务名称、电影名称等")
    context: Optional[Dict[str, Any]] = Field(description="额外的上下文信息")

class TaskAgent:
    def __init__(self):
        # 检查API密钥是否有效
        api_key = os.getenv('OPENAI_API_KEY')
        self.use_mock = not api_key or api_key == 'your-openai-api-key-here'
        
        if not self.use_mock:
            try:
                self.llm = ChatOpenAI(model="gpt-4o", temperature=0.3)
            except Exception as e:
                print(f"初始化OpenAI失败，切换到模拟模式: {e}")
                self.use_mock = True
        
        self.input_analysis_prompt = ChatPromptTemplate.from_template("""
        你是一个智能任务分析助手，负责从用户输入中提取任务信息。
        
        用户输入: {user_input}
        
        请分析用户输入，提取所有任务，并按照以下格式返回:
        1. 任务列表: 包含任务标题、描述、优先级和截止日期
        2. 备注: 对用户输入的额外分析或建议
        
        请确保提取的任务信息准确完整，优先级合理。
        """)
        
        self.intent_analysis_prompt = ChatPromptTemplate.from_template("""
        你是一个智能意图分析助手，负责识别用户的意图。
        
        用户输入: {user_input}
        对话历史: {conversation_history}
        
        请分析用户输入，识别其意图，并按照以下格式返回:
        1. 意图: 如 add_task, complete_task, check_tasks, get_summary, greet, help 等
        2. 目标: 意图的目标，如任务名称、电影名称、会议名称等
        3. 上下文: 额外的上下文信息
        
        特别注意:
        - 当用户提到"看完了"、"结束了"、"完成了"等表示完成的词汇时，意图应该是 complete_task
        - 当用户提到"电影"、"会议"、"医院"、"上学"等具体活动时，目标应该是这些活动的名称
        - 请根据对话历史理解用户的语境
        """)
        
        self.summary_prompt = ChatPromptTemplate.from_template("""
        你是一个智能任务总结助手，负责生成每日任务总结。
        
        任务列表: {tasks}
        
        请根据任务列表生成一份详细的每日总结，包括:
        1. 任务完成情况
        2. 优先级任务提醒
        3. 任务关联分析
        4. 明日工作计划建议
        
        总结应该清晰、有条理，帮助用户了解当天的任务状态。
        """)
        
        self.parser = JsonOutputParser(pydantic_object=InputAnalysis)
        self.intent_parser = JsonOutputParser(pydantic_object=IntentAnalysis)
    
    def analyze_input(self, user_input):
        """分析用户输入并提取任务"""
        if self.use_mock:
            # 模拟分析结果 - 从用户输入中提取简单任务
            return self._mock_analyze(user_input)
        else:
            try:
                chain = self.input_analysis_prompt | self.llm | self.parser
                result = chain.invoke({"user_input": user_input})
                # 检查 result 是否有 dict 方法
                if hasattr(result, 'dict'):
                    return result.dict()
                else:
                    # 如果没有 dict 方法，直接返回 result
                    return result
            except Exception as e:
                print(f"分析输入失败，切换到模拟模式: {e}")
                return self._mock_analyze(user_input)
    
    def _mock_analyze(self, user_input):
        """模拟分析用户输入"""
        # 简单的关键词提取
        tasks = []
        
        # 检查是否包含任务相关关键词
        if '任务' in user_input or '完成' in user_input or '做' in user_input:
            # 尝试提取任务
            if '会议' in user_input:
                tasks.append({
                    'title': '参加会议',
                    'description': '团队会议',
                    'priority': 'medium',
                    'due_date': '2026-03-29'
                })
            
            if '报告' in user_input:
                tasks.append({
                    'title': '完成项目报告',
                    'description': '需要完成的项目报告',
                    'priority': 'high',
                    'due_date': '2026-03-29'
                })
            
            if '礼物' in user_input:
                tasks.append({
                    'title': '购买生日礼物',
                    'description': '为朋友购买生日礼物',
                    'priority': 'low',
                    'due_date': '2026-03-29'
                })
        
        # 如果没有提取到任务，创建一个默认任务
        if not tasks:
            tasks.append({
                'title': '处理待办事项',
                'description': user_input[:50] + '...' if len(user_input) > 50 else user_input,
                'priority': 'medium',
                'due_date': '2026-03-29'
            })
        
        return {
            'tasks': tasks,
            'notes': f'这是模拟模式下的分析结果，从输入中提取了 {len(tasks)} 个任务'
        }
    
    def analyze_intent(self, user_input, conversation_history=""):
        """分析用户意图"""
        if self.use_mock:
            # 模拟意图分析结果
            return self._mock_analyze_intent(user_input)
        else:
            try:
                chain = self.intent_analysis_prompt | self.llm | self.intent_parser
                result = chain.invoke({"user_input": user_input, "conversation_history": conversation_history})
                # 检查 result 是否有 dict 方法
                if hasattr(result, 'dict'):
                    return result.dict()
                elif isinstance(result, dict):
                    # 如果已经是字典，直接返回
                    return result
                else:
                    # 如果不是字典，返回默认的意图
                    print(f"分析意图结果不是字典，返回默认意图: {result}")
                    return {
                        'intent': 'add_task',
                        'target': user_input,
                        'context': {}
                    }
            except Exception as e:
                print(f"分析意图失败，切换到模拟模式: {e}")
                return self._mock_analyze_intent(user_input)
    
    def _mock_analyze_intent(self, user_input):
        """模拟分析用户意图"""
        user_input = user_input.lower()
        
        # 识别意图
        if any(keyword in user_input for keyword in ['添加任务', '创建任务', '新建任务']):
            return {
                'intent': 'add_task',
                'target': user_input.replace('添加任务', '').replace('创建任务', '').replace('新建任务', '').strip(),
                'context': {}
            }
        elif any(keyword in user_input for keyword in ['完成任务', '标记完成']):
            return {
                'intent': 'complete_task',
                'target': None,
                'context': {}
            }
        elif any(keyword in user_input for keyword in ['任务列表', '查看任务', '所有任务']):
            return {
                'intent': 'check_tasks',
                'target': None,
                'context': {}
            }
        elif any(keyword in user_input for keyword in ['每日总结', '总结', '今天的任务']):
            return {
                'intent': 'get_summary',
                'target': None,
                'context': {}
            }
        elif any(keyword in user_input for keyword in ['你好', 'hi', 'hello', '您好']):
            return {
                'intent': 'greet',
                'target': None,
                'context': {}
            }
        elif any(keyword in user_input for keyword in ['帮助', '功能', '使用']):
            return {
                'intent': 'help',
                'target': None,
                'context': {}
            }
        elif any(keyword in user_input for keyword in ['结束', '圆满结束', '完成', '结束了', '完成了', '看完了', '看完', '看过了', '看过', '回来了', '回来', '出差回来', '做好了', '搞定了', '弄完了', '做完了', '完成啦', '结束啦', '做好啦', '搞定啦']):
            # 提取目标
            target = None
            if '电影' in user_input:
                import re
                movie_match = re.search(r'电影《([^》]+)》', user_input) or re.search(r'影片《([^》]+)》', user_input)
                if movie_match:
                    target = movie_match.group(1)
            elif '会议' in user_input:
                target = '会议'
            elif '医院' in user_input:
                target = '医院'
            elif '上学' in user_input:
                target = '上学'
            elif '散步' in user_input:
                # 提取散步相关的目标
                import re
                walk_match = re.search(r'(\d+千米|\d+公里|\d+米)?\s*散步', user_input)
                if walk_match:
                    target = walk_match.group(0)
                else:
                    target = '散步'
            elif '出差' in user_input:
                # 提取出差相关的目标
                import re
                business_match = re.search(r'(\d+天|\d+日)?\s*出差', user_input)
                if business_match:
                    target = business_match.group(0)
                else:
                    target = '出差'
            else:
                # 尝试提取其他活动
                import re
                # 匹配数字+单位+活动的模式
                activity_match = re.search(r'(\d+\s*[千米公里米天日]*)?\s*([\u4e00-\u9fa5]+)', user_input)
                if activity_match:
                    target = activity_match.group(0)
                # 尝试提取活动关键词
                elif re.search(r'[\u4e00-\u9fa5]+', user_input):
                    # 提取中文关键词
                    keywords = re.findall(r'[\u4e00-\u9fa5]+', user_input)
                    if keywords:
                        target = keywords[0]
            
            return {
                'intent': 'complete_task',
                'target': target,
                'context': {}
            }
        else:
            # 默认意图为添加任务
            return {
                'intent': 'add_task',
                'target': user_input,
                'context': {}
            }
    
    def generate_summary(self, tasks):
        """生成任务总结"""
        if self.use_mock:
            # 模拟总结结果
            completed = sum(1 for t in tasks if t.get('completed', False))
            total = len(tasks)
            high_priority = sum(1 for t in tasks if t.get('priority') == 'high' and not t.get('completed', False))
            
            summary = f"""这是模拟模式下的每日总结

1. 任务完成情况：共{total}个任务，{completed}个完成
2. 优先级任务提醒：有{high_priority}个高优先级任务待完成
3. 任务关联分析：无关联任务
4. 明日工作计划建议：完成剩余任务"""
            
            return summary
        else:
            chain = self.summary_prompt | self.llm
            result = chain.invoke({"tasks": str(tasks)})
            return result.content