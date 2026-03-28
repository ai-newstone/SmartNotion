from langgraph.graph import StateGraph, START, END
from typing import Dict, List, Any, TypedDict
from agent import TaskAgent

class TaskState(TypedDict):
    tasks: List[Dict]
    user_input: str
    analysis_result: Dict
    current_task_index: int
    is_processing: bool

def create_task_workflow():
    # 创建状态图
    workflow = StateGraph(TaskState)
    
    def analyze_input(state: TaskState) -> TaskState:
        """分析用户输入"""
        agent = TaskAgent()
        result = agent.analyze_input(state["user_input"])
        return {
            "tasks": result.get("tasks", []),
            "user_input": state["user_input"],
            "analysis_result": result,
            "current_task_index": 0,
            "is_processing": len(result.get("tasks", [])) > 0
        }
    
    def process_task(state: TaskState) -> TaskState:
        """处理单个任务"""
        tasks = state["tasks"]
        index = state["current_task_index"]
        
        if index < len(tasks):
            task = tasks[index]
            print(f"处理任务: {task['title']}")
            
            # 更新状态 - 返回完整状态
            return {
                "tasks": state["tasks"],
                "user_input": state["user_input"],
                "analysis_result": state["analysis_result"],
                "current_task_index": index + 1,
                "is_processing": index + 1 < len(tasks)
            }
        else:
            return {
                "tasks": state["tasks"],
                "user_input": state["user_input"],
                "analysis_result": state["analysis_result"],
                "current_task_index": index,
                "is_processing": False
            }
    
    def finalize(state: TaskState) -> TaskState:
        """完成处理"""
        print(f"处理完成，共处理 {len(state['tasks'])} 个任务")
        return state
    
    # 添加节点
    workflow.add_node("analyze_input", analyze_input)
    workflow.add_node("process_task", process_task)
    workflow.add_node("finalize", finalize)
    
    # 定义边
    workflow.add_edge(START, "analyze_input")
    
    # 条件边：根据是否还有任务需要处理决定下一步
    def should_continue(state: TaskState) -> str:
        if state["is_processing"]:
            return "process_task"
        else:
            return "finalize"
    
    workflow.add_conditional_edges(
        "analyze_input",
        should_continue,
        {
            "process_task": "process_task",
            "finalize": "finalize"
        }
    )
    
    workflow.add_conditional_edges(
        "process_task",
        should_continue,
        {
            "process_task": "process_task",
            "finalize": "finalize"
        }
    )
    
    workflow.add_edge("finalize", END)
    
    # 编译工作流
    app = workflow.compile()
    return app