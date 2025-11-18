"""Blueprint 数据模型定义"""

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class FieldDefinition(BaseModel):
    """字段定义"""

    name: str = Field(..., description="字段名称")
    type: str = Field(..., description="字段类型")
    description: Optional[str] = Field(None, description="字段描述")
    required: bool = Field(True, description="是否必填")


class RequestDefinition(BaseModel):
    """请求定义"""

    fields: List[FieldDefinition] = Field(default_factory=list, description="请求字段列表")


class ResponseDefinition(BaseModel):
    """响应定义"""

    fields: List[FieldDefinition] = Field(default_factory=list, description="响应字段列表")


class APIDefinition(BaseModel):
    """API 接口定义"""

    name: str = Field(..., description="接口名称")
    description: str = Field(..., description="接口描述")
    module: str = Field(..., description="所属模块")
    method: Literal["GET", "POST", "PUT", "DELETE", "PATCH"] = Field(..., description="HTTP方法")
    path: str = Field(..., description="接口路径")
    request: Optional[RequestDefinition] = Field(None, description="请求定义")
    response: Optional[ResponseDefinition] = Field(None, description="响应定义")


class EntityDefinition(BaseModel):
    """实体定义"""

    name: str = Field(..., description="实体名称")
    description: Optional[str] = Field(None, description="实体描述")
    fields: List[FieldDefinition] = Field(default_factory=list, description="实体字段列表")


class ModuleDefinition(BaseModel):
    """模块定义"""

    name: str = Field(..., description="模块名称")
    description: str = Field(..., description="模块描述")


class SchemaModel(BaseModel):
    """Schema 模型定义"""

    request: Optional[str] = Field(None, description="请求 Schema 类名")
    response: Optional[str] = Field(None, description="响应 Schema 类名")


class EntitySchemaDefinition(BaseModel):
    """实体 Schema 定义"""

    module: str = Field(..., description="Schema 所在模块路径")
    base: Optional[str] = Field(None, description="基础 Schema 类名")
    create: Optional[SchemaModel] = Field(None, description="创建操作的 Schema")
    update: Optional[SchemaModel] = Field(None, description="更新操作的 Schema")
    read: Optional[str] = Field(None, description="读取操作的 Schema 类名")
    list: Optional[SchemaModel] = Field(None, description="列表操作的 Schema")
    delete: Optional[SchemaModel] = Field(None, description="删除操作的 Schema")


class SchemaConventions(BaseModel):
    """Schema 命名约定"""

    entities: Dict[str, EntitySchemaDefinition] = Field(
        default_factory=dict,
        description="实体的 Schema 定义映射"
    )
    request_suffix: str = Field("Request", description="请求类后缀（如不使用，设为空字符串）")
    response_suffix: str = Field("Response", description="响应类后缀（如不使用，设为空字符串）")
    use_suffix: bool = Field(False, description="是否使用后缀命名（如 TaskCreateRequest）")


class AppEntry(BaseModel):
    """应用入口规范"""

    pattern: Literal["factory", "instance"] = Field(
        "factory", description="入口模式：factory=工厂函数，instance=直接实例"
    )
    factory_name: Optional[str] = Field("create_app", description="工厂函数名称")
    entry_file: str = Field("app/main.py", description="入口文件路径")
    app_variable: str = Field("app", description="应用实例变量名")


class Conventions(BaseModel):
    """技术规范和约定"""

    api_style: str = Field("rest", description="API风格")
    error_wrapper: str = Field("standard_result", description="错误包装方式")
    logging: str = Field("json_structured", description="日志格式")
    test_framework: str = Field("pytest", description="测试框架")
    app_entry: AppEntry = Field(default_factory=AppEntry, description="应用入口规范")
    schemas: SchemaConventions = Field(default_factory=SchemaConventions, description="Schema 命名约定")


class ProjectInfo(BaseModel):
    """项目信息"""

    name: str = Field(..., description="项目名称")
    display_name: str = Field(..., description="项目显示名称")
    language: str = Field(..., description="编程语言")
    framework: str = Field(..., description="使用的框架")
    description: Optional[str] = Field(None, description="项目描述")


class Blueprint(BaseModel):
    """Blueprint 完整定义"""

    project: ProjectInfo = Field(..., description="项目信息")
    modules: List[ModuleDefinition] = Field(default_factory=list, description="模块列表")
    apis: List[APIDefinition] = Field(default_factory=list, description="API列表")
    entities: List[EntityDefinition] = Field(default_factory=list, description="实体列表")
    conventions: Conventions = Field(default_factory=Conventions, description="技术规范")

    def get_api_by_name(self, name: str) -> Optional[APIDefinition]:
        """根据名称获取API定义"""
        for api in self.apis:
            if api.name == name:
                return api
        return None

    def get_entity_by_name(self, name: str) -> Optional[EntityDefinition]:
        """根据名称获取实体定义"""
        for entity in self.entities:
            if entity.name == name:
                return entity
        return None

    def get_module_by_name(self, name: str) -> Optional[ModuleDefinition]:
        """根据名称获取模块定义"""
        for module in self.modules:
            if module.name == name:
                return module
        return None


class BlueprintRefs(BaseModel):
    """Blueprint 引用"""

    apis: List[str] = Field(default_factory=list, description="引用的API名称列表")
    entities: List[str] = Field(default_factory=list, description="引用的实体名称列表")
    modules: List[str] = Field(default_factory=list, description="引用的模块名称列表")


class ContextRequirement(BaseModel):
    """任务所需的上下文"""
    
    blueprint_sections: List[str] = Field(
        default_factory=list,
        description="需要的 Blueprint 章节 (如: 'project_info', 'api_list', 'entity_definitions')"
    )
    dependency_files: List[str] = Field(
        default_factory=list,
        description="需要完整内容的依赖文件"
    )
    related_apis: List[str] = Field(
        default_factory=list,
        description="相关的 API 名称列表"
    )
    related_entities: List[str] = Field(
        default_factory=list,
        description="相关的实体名称列表"
    )
    related_modules: List[str] = Field(
        default_factory=list,
        description="相关的模块名称列表"
    )
    context_summary: str = Field(
        "",
        description="上下文需求的简要说明"
    )


class Task(BaseModel):
    """单个任务定义"""

    task_id: str = Field(..., description="任务ID")
    type: Literal["create_or_update_file", "delete_file"] = Field(
        ..., description="任务类型"
    )
    file_path: str = Field(..., description="文件路径")
    purpose: str = Field(..., description="任务目的")
    blueprint_refs: BlueprintRefs = Field(
        default_factory=BlueprintRefs, description="引用的Blueprint片段"
    )
    dependencies: List[str] = Field(default_factory=list, description="依赖的文件路径列表")
    context_requirements: Optional[ContextRequirement] = Field(
        None, description="任务所需的精确上下文"
    )


class Plan(BaseModel):
    """任务规划"""

    plan_id: str = Field(..., description="计划ID")
    summary: str = Field(..., description="计划摘要")
    tasks: List[Task] = Field(default_factory=list, description="任务列表")


class CodePatch(BaseModel):
    """代码补丁"""

    task_id: str = Field(..., description="任务ID")
    file_path: str = Field(..., description="文件路径")
    operation: Literal["create", "update", "delete"] = Field(..., description="操作类型")
    patch_type: Literal["unified_diff", "full_content"] = Field(..., description="补丁类型")
    patch: Optional[str] = Field(None, description="diff格式的补丁内容")
    new_content: Optional[str] = Field(None, description="完整的新文件内容")


class IntegrationResult(BaseModel):
    """集成结果"""

    task_id: str = Field(..., description="任务ID")
    success: bool = Field(..., description="是否成功")
    updated_files: List[str] = Field(default_factory=list, description="更新的文件列表")
    lint_passed: bool = Field(True, description="代码检查是否通过")
    tests_passed: bool = Field(True, description="测试是否通过")
    errors: List[str] = Field(default_factory=list, description="错误信息列表")

