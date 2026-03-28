import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Optional

class Task(BaseModel):
    title: str = Field(description="任务标题")
    description: Optional[str] = Field(description="任务描述")
    priority: str = Field(description="任务优先级: high, medium, low")
    due_date: Optional[str] = Field(description="任务截止日期")

class InputAnalysis(BaseModel):
    tasks: List[Task] = Field(description="从用户输入中提取的任务列表")
    notes: str = Field(description="对用户输入的额外备注或分析")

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
    
    def analyze_input(self, user_input):
        """分析用户输入并提取任务"""
        if self.use_mock:
            # 模拟分析结果 - 从用户输入中提取简单任务
            return self._mock_analyze(user_input)
        else:
            chain = self.input_analysis_prompt | self.llm | self.parser
            result = chain.invoke({"user_input": user_input})
            return result.dict()
    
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