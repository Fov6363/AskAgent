"""任务表示和管理模块"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import uuid
import time


class TaskType(Enum):
    """任务类型枚举"""
    SIMPLE_QUERY = "simple_query"       # 简单问答
    TOOL_CALL = "tool_call"            # 工具调用
    ANALYSIS = "analysis"              # 分析任务
    MULTI_STEP = "multi_step"          # 多步骤任务
    RESEARCH = "research"              # 研究任务
    SYNTHESIS = "synthesis"            # 综合任务


class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "pending"                # 待执行
    IN_PROGRESS = "in_progress"        # 执行中
    COMPLETED = "completed"            # 已完成
    FAILED = "failed"                  # 执行失败
    SKIPPED = "skipped"                # 已跳过


@dataclass
class Task:
    """任务基础类"""
    description: str                    # 任务描述
    task_type: TaskType                # 任务类型
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    status: TaskStatus = TaskStatus.PENDING
    priority: int = 1                  # 优先级 (1-5, 1最高)
    dependencies: List[str] = field(default_factory=list)  # 依赖的任务ID
    tools_required: List[str] = field(default_factory=list)  # 所需工具
    parameters: Dict[str, Any] = field(default_factory=dict)  # 任务参数
    result: Optional[Any] = None       # 执行结果
    error_message: Optional[str] = None # 错误信息
    start_time: Optional[float] = None  # 开始时间
    end_time: Optional[float] = None   # 结束时间
    estimated_duration: Optional[float] = None  # 预估耗时（秒）
    
    def start(self):
        """开始执行任务"""
        self.status = TaskStatus.IN_PROGRESS
        self.start_time = time.time()
    
    def complete(self, result: Any = None):
        """完成任务"""
        self.status = TaskStatus.COMPLETED
        self.end_time = time.time()
        if result is not None:
            self.result = result
    
    def fail(self, error_message: str):
        """任务失败"""
        self.status = TaskStatus.FAILED
        self.end_time = time.time()
        self.error_message = error_message
    
    def skip(self, reason: str = ""):
        """跳过任务"""
        self.status = TaskStatus.SKIPPED
        self.error_message = f"跳过原因: {reason}"
    
    @property
    def duration(self) -> Optional[float]:
        """获取任务执行耗时"""
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        return None
    
    @property
    def is_completed(self) -> bool:
        """任务是否已完成"""
        return self.status == TaskStatus.COMPLETED
    
    @property
    def is_failed(self) -> bool:
        """任务是否失败"""
        return self.status == TaskStatus.FAILED
    
    @property
    def can_execute(self) -> bool:
        """任务是否可以执行（状态为pending）"""
        return self.status == TaskStatus.PENDING
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "id": self.id,
            "description": self.description,
            "task_type": self.task_type.value,
            "status": self.status.value,
            "priority": self.priority,
            "dependencies": self.dependencies,
            "tools_required": self.tools_required,
            "parameters": self.parameters,
            "result": self.result,
            "error_message": self.error_message,
            "duration": self.duration,
            "estimated_duration": self.estimated_duration
        }


@dataclass
class Plan:
    """执行计划类"""
    tasks: List[Task] = field(default_factory=list)
    plan_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: float = field(default_factory=time.time)
    description: str = ""
    
    def add_task(self, task: Task):
        """添加任务到计划"""
        self.tasks.append(task)
    
    def get_executable_tasks(self) -> List[Task]:
        """获取可执行的任务（没有未完成的依赖）"""
        completed_task_ids = {t.id for t in self.tasks if t.is_completed}
        
        executable = []
        for task in self.tasks:
            if task.can_execute:
                # 检查依赖是否都已完成
                dependencies_met = all(
                    dep_id in completed_task_ids 
                    for dep_id in task.dependencies
                )
                if dependencies_met:
                    executable.append(task)
        
        # 按优先级排序
        return sorted(executable, key=lambda t: t.priority)
    
    def get_task_by_id(self, task_id: str) -> Optional[Task]:
        """根据ID获取任务"""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None
    
    @property
    def is_completed(self) -> bool:
        """计划是否全部完成"""
        return all(
            task.is_completed or task.status == TaskStatus.SKIPPED 
            for task in self.tasks
        )
    
    @property
    def completion_rate(self) -> float:
        """完成率"""
        if not self.tasks:
            return 0.0
        completed = sum(1 for t in self.tasks if t.is_completed)
        return completed / len(self.tasks)
    
    @property
    def failed_tasks(self) -> List[Task]:
        """获取失败的任务"""
        return [t for t in self.tasks if t.is_failed]
    
    def get_summary(self) -> Dict[str, Any]:
        """获取计划摘要"""
        status_count = {}
        for status in TaskStatus:
            status_count[status.value] = sum(
                1 for t in self.tasks if t.status == status
            )
        
        return {
            "plan_id": self.plan_id,
            "description": self.description,
            "total_tasks": len(self.tasks),
            "completion_rate": self.completion_rate,
            "status_breakdown": status_count,
            "failed_tasks_count": len(self.failed_tasks),
            "created_at": self.created_at
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "plan_id": self.plan_id,
            "description": self.description,
            "created_at": self.created_at,
            "tasks": [task.to_dict() for task in self.tasks],
            "summary": self.get_summary()
        }