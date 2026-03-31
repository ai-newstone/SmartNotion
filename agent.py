import os
import logging
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        # 输出到文件，每次重启覆盖
        logging.FileHandler('llm_interaction.log', mode='w'),
        # 输出到终端
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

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
        请严格返回JSON格式的文字内容，不要返回任何整数值或其他非文字内容。
        """)
        
        self.intent_analysis_prompt = ChatPromptTemplate.from_template("""
        你是一个智能意图分析助手，负责识别用户的意图。
        
        用户输入: {user_input}
        对话历史: {conversation_history}
        
        请分析用户输入，识别其意图，并按照以下格式返回:
        1. 意图: 如 add_task, complete_task, check_tasks, get_summary（总结一日或一周或一个月的任务集合）, greet（用户聊天类的，返回跟用户继续聊天的内容）, help（用户需求帮助的，除了查询天气类的帮助，其他的一律拒绝） 等
        2. 目标: 意图的目标，如任务名称、电影名称、会议名称等
        3. 上下文: 额外的上下文信息
        
        特别注意:
        - 首先要判断用户的输入是跟任务有关系的，还是聊天，或做总结或需帮助的分类
        - 其次在看到用户是跟做任务相关的，要判断清楚他是要去做，还是已经做完了，要去做的话就是add_task, 动作已经完成了那就是complete_task
        - 当用户提到"看完了"、"结束了"、"完成了"等表示完成的词汇时，意图应该是 complete_task
        - 当用户提到"电影"、"会议"、"医院"、"上学"等具体活动时，目标应该是这些活动的名称
        - 请根据对话历史理解用户的语境
        请严格返回JSON格式的文字内容，不要返回任何整数值或其他非文字内容。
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
        请严格返回文字内容，不要返回任何整数值或其他非文字内容。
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
                # 打印请求信息
                logger.info("\n=== LLM 交互 - 分析输入 ===")
                logger.info(f"用户输入: {user_input}")
                logger.info(f"提示词模板: {self.input_analysis_prompt.messages[0].prompt.template}")
                logger.info(f"调用参数: {{\"user_input\": \"{user_input}\"}}")
                
                chain = self.input_analysis_prompt | self.llm | self.parser
                # 打印chain的详细信息
                logger.info(f"Chain 类型: {type(chain).__name__}")
                logger.info(f"Chain 组成: 提示词 -> LLM -> 解析器")
                logger.info(f"提示词模板: {self.input_analysis_prompt.messages[0].prompt.template}")
                logger.info(f"LLM 模型: {self.llm.model_name}")
                logger.info(f"解析器类型: {type(self.parser).__name__}")
                logger.info(f"调用参数: {{\"user_input\": \"{user_input}\"}}")
                
                # 捕获解析错误
                try:
                    result = chain.invoke({"user_input": user_input})
                    
                    # 打印响应信息
                    logger.info(f"LLM 响应: {result}")
                    logger.info(f"响应类型: {type(result).__name__}")
                    
                    # 检查响应是否为整数或其他非预期类型
                    if isinstance(result, (int, float)):
                        logger.warning(f"响应是数字类型: {result}，转换为文字")
                        # 返回默认值
                        return {
                            'tasks': [{
                                'title': '处理待办事项',
                                'description': user_input[:50] + '...' if len(user_input) > 50 else user_input,
                                'priority': 'medium',
                                'due_date': '2026-03-29'
                            }],
                            'notes': f'LLM返回了数字类型: {result}，使用默认值'
                        }
                    
                    # 检查 result 是否有 dict 方法
                    if hasattr(result, 'dict'):
                        result_dict = result.dict()
                        logger.info(f"转换为字典: {result_dict}")
                        return result_dict
                    else:
                        # 如果没有 dict 方法，直接返回 result
                        logger.info(f"直接返回响应: {result}")
                        return result
                except Exception as e:
                    logger.error(f"解析LLM响应失败: {e}")
                    # 返回默认值
                    return {
                        'tasks': [{
                            'title': '处理待办事项',
                            'description': user_input[:50] + '...' if len(user_input) > 50 else user_input,
                            'priority': 'medium',
                            'due_date': '2026-03-29'
                        }],
                        'notes': f'解析LLM响应失败，使用默认值: {str(e)}'
                    }
                finally:
                    logger.info("=== LLM 交互结束 ===\n")
            except Exception as e:
                logger.error(f"分析输入失败，切换到模拟模式: {e}")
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
                # 打印请求信息
                logger.info("\n=== LLM 交互 - 分析意图 ===")
                logger.info(f"用户输入: {user_input}")
                logger.info(f"对话历史: {conversation_history}")
                logger.info(f"提示词模板: {self.intent_analysis_prompt.messages[0].prompt.template}")
                logger.info(f"调用参数: {{\"user_input\": \"{user_input}\", \"conversation_history\": \"{conversation_history}\"}}")
                
                chain = self.intent_analysis_prompt | self.llm | self.intent_parser
                # 打印chain的详细信息
                logger.info(f"Chain 类型: {type(chain).__name__}")
                logger.info(f"Chain 组成: 提示词 -> LLM -> 解析器")
                logger.info(f"提示词模板: {self.intent_analysis_prompt.messages[0].prompt.template}")
                logger.info(f"LLM 模型: {self.llm.model_name}")
                logger.info(f"解析器类型: {type(self.intent_parser).__name__}")
                logger.info(f"调用参数: {{\"user_input\": \"{user_input}\", \"conversation_history\": \"{conversation_history}\"}}")
                
                # 捕获解析错误
                try:
                    result = chain.invoke({"user_input": user_input, "conversation_history": conversation_history})
                    
                    # 打印响应信息
                    logger.info(f"LLM 响应: {result}")
                    logger.info(f"响应类型: {type(result).__name__}")
                    
                    # 检查响应是否为整数或其他非预期类型
                    if isinstance(result, (int, float)):
                        logger.warning(f"响应是数字类型: {result}，转换为文字")
                        # 返回默认值
                        return {
                            'intent': 'add_task',
                            'target': user_input,
                            'context': {}
                        }
                    
                    # 检查 result 是否有 dict 方法
                    if hasattr(result, 'dict'):
                        result_dict = result.dict()
                        logger.info(f"转换为字典: {result_dict}")
                        return result_dict
                    elif isinstance(result, dict):
                        # 检查是否是中文键名，如果是则转换为英文键名
                        if '意图' in result:
                            logger.info("检测到中文键名，转换为英文键名")
                            # 转换中文键名为英文键名
                            result_dict = {
                                'intent': result.get('意图', 'add_task'),
                                'target': result.get('目标', user_input),
                                'context': result.get('上下文', {})
                            }
                            logger.info(f"转换后字典: {result_dict}")
                            return result_dict
                        else:
                            # 如果已经是英文键名，直接返回
                            logger.info(f"直接返回字典: {result}")
                            return result
                    else:
                        # 如果不是字典，返回默认的意图
                        logger.warning(f"分析意图结果不是字典，返回默认意图: {result}")
                        return {
                            'intent': 'add_task',
                            'target': user_input,
                            'context': {}
                        }
                except Exception as e:
                    logger.error(f"解析LLM响应失败: {e}")
                    # 返回默认值
                    return {
                        'intent': 'add_task',
                        'target': user_input,
                        'context': {}
                    }
                finally:
                    logger.info("=== LLM 交互结束 ===\n")
            except Exception as e:
                logger.error(f"分析意图失败，切换到模拟模式: {e}")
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
            # 打印请求信息
            logger.info("\n=== LLM 交互 - 生成总结 ===")
            logger.info(f"任务列表: {tasks}")
            logger.info(f"提示词模板: {self.summary_prompt.messages[0].prompt.template}")
            logger.info(f"调用参数: {{\"tasks\": \"{tasks}\"}}")
            
            chain = self.summary_prompt | self.llm
            # 打印chain的详细信息
            logger.info(f"Chain 类型: {type(chain).__name__}")
            logger.info(f"Chain 组成: 提示词 -> LLM")
            logger.info(f"提示词模板: {self.summary_prompt.messages[0].prompt.template}")
            logger.info(f"LLM 模型: {self.llm.model_name}")
            logger.info(f"调用参数: {{\"tasks\": \"{tasks}\"}}")
            
            # 捕获解析错误
            try:
                result = chain.invoke({"tasks": str(tasks)})
                
                # 打印响应信息
                logger.info(f"LLM 响应: {result}")
                logger.info(f"响应类型: {type(result).__name__}")
                
                # 检查响应是否为整数或其他非预期类型
                if isinstance(result, (int, float)):
                    logger.warning(f"响应是数字类型: {result}，转换为文字")
                    # 模拟模式下的总结
                    completed = sum(1 for t in tasks if t.get('completed', False))
                    total = len(tasks)
                    high_priority = sum(1 for t in tasks if t.get('priority') == 'high' and not t.get('completed', False))
                    
                    summary = f"""这是数字响应模式下的每日总结

1. 任务完成情况：共{total}个任务，{completed}个完成
2. 优先级任务提醒：有{high_priority}个高优先级任务待完成
3. 任务关联分析：无关联任务
4. 明日工作计划建议：完成剩余任务

注意: LLM返回了数字类型: {result}，已转换为文字总结"""
                    return summary
                
                # 检查result是否有content属性
                if hasattr(result, 'content'):
                    # 检查content是否为整数或其他非预期类型
                    if isinstance(result.content, (int, float)):
                        logger.warning(f"响应内容是数字类型: {result.content}，转换为文字")
                        # 模拟模式下的总结
                        completed = sum(1 for t in tasks if t.get('completed', False))
                        total = len(tasks)
                        high_priority = sum(1 for t in tasks if t.get('priority') == 'high' and not t.get('completed', False))
                        
                        summary = f"""这是数字内容模式下的每日总结

1. 任务完成情况：共{total}个任务，{completed}个完成
2. 优先级任务提醒：有{high_priority}个高优先级任务待完成
3. 任务关联分析：无关联任务
4. 明日工作计划建议：完成剩余任务

注意: LLM返回了数字内容: {result.content}，已转换为文字总结"""
                        return summary
                    
                    logger.info(f"响应内容: {result.content}")
                    return result.content
                else:
                    # 如果没有content属性，返回默认值
                    logger.warning(f"响应没有content属性: {result}")
                    # 模拟模式下的总结
                    completed = sum(1 for t in tasks if t.get('completed', False))
                    total = len(tasks)
                    high_priority = sum(1 for t in tasks if t.get('priority') == 'high' and not t.get('completed', False))
                    
                    summary = f"""这是默认模式下的每日总结

1. 任务完成情况：共{total}个任务，{completed}个完成
2. 优先级任务提醒：有{high_priority}个高优先级任务待完成
3. 任务关联分析：无关联任务
4. 明日工作计划建议：完成剩余任务"""
                    return summary
            except Exception as e:
                logger.error(f"解析LLM响应失败: {e}")
                # 返回默认值
                completed = sum(1 for t in tasks if t.get('completed', False))
                total = len(tasks)
                high_priority = sum(1 for t in tasks if t.get('priority') == 'high' and not t.get('completed', False))
                
                summary = f"""这是错误模式下的每日总结

1. 任务完成情况：共{total}个任务，{completed}个完成
2. 优先级任务提醒：有{high_priority}个高优先级任务待完成
3. 任务关联分析：无关联任务
4. 明日工作计划建议：完成剩余任务

错误信息: {str(e)}"""
                return summary
            finally:
                logger.info("=== LLM 交互结束 ===\n")

if __name__ == "__main__":
    # 测试日志输出
    logger.info("=== 测试LLM交互日志输出 ===")
    
    # 使用模拟模式测试
    agent = TaskAgent()
    logger.info(f"是否使用模拟模式: {agent.use_mock}")
    
    # 测试分析输入
    logger.info("\n=== 测试分析输入 ===")
    user_input = "我明天要去参加会议"
    result = agent.analyze_input(user_input)
    logger.info(f"分析结果: {result}")
    
    # 测试分析意图
    logger.info("\n=== 测试分析意图 ===")
    result = agent.analyze_intent(user_input)
    logger.info(f"意图分析结果: {result}")
    
    # 测试生成总结
    logger.info("\n=== 测试生成总结 ===")
    tasks = [
        {"title": "参加会议", "completed": False, "priority": "high"},
        {"title": "完成报告", "completed": True, "priority": "medium"}
    ]
    result = agent.generate_summary(tasks)
    logger.info(f"总结结果: {result}")
    
    # 模拟测试chain详细信息打印
    logger.info("\n=== 模拟测试Chain详细信息 ===")
    try:
        # 尝试初始化LLM
        from langchain_openai import ChatOpenAI
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_core.output_parsers import JsonOutputParser
        
        # 创建一个测试chain
        test_prompt = ChatPromptTemplate.from_template("测试提示词: {input}")
        test_llm = ChatOpenAI(model="gpt-4o", temperature=0.3)
        test_parser = JsonOutputParser()
        test_chain = test_prompt | test_llm | test_parser
        
        # 打印chain详细信息
        logger.info(f"Chain 类型: {type(test_chain).__name__}")
        logger.info(f"Chain 组成: 提示词 -> LLM -> 解析器")
        logger.info(f"提示词模板: {test_prompt.messages[0].prompt.template}")
        logger.info(f"LLM 模型: {test_llm.model_name}")
        logger.info(f"解析器类型: {type(test_parser).__name__}")
        logger.info("Chain详细信息打印测试成功!")
    except Exception as e:
        logger.error(f"模拟测试失败: {e}")
        logger.info("Chain详细信息打印功能已添加，但需要有效的API密钥才能完全测试")