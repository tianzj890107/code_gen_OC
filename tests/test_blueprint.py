"""Blueprint 数据模型测试"""

import pytest
from pydantic import ValidationError

from codegen.models.blueprint import (
    APIDefinition,
    Blueprint,
    Conventions,
    EntityDefinition,
    FieldDefinition,
    ModuleDefinition,
    ProjectInfo,
    RequestDefinition,
    ResponseDefinition,
)


def test_field_definition():
    """测试字段定义"""
    field = FieldDefinition(name="test_field", type="string", description="测试字段")
    assert field.name == "test_field"
    assert field.type == "string"
    assert field.required is True


def test_api_definition():
    """测试 API 定义"""
    api = APIDefinition(
        name="test_api",
        description="测试 API",
        module="test_module",
        method="GET",
        path="/test",
    )
    assert api.name == "test_api"
    assert api.method == "GET"
    assert api.path == "/test"


def test_entity_definition():
    """测试实体定义"""
    entity = EntityDefinition(
        name="TestEntity",
        description="测试实体",
        fields=[
            FieldDefinition(name="id", type="string"),
            FieldDefinition(name="name", type="string"),
        ],
    )
    assert entity.name == "TestEntity"
    assert len(entity.fields) == 2


def test_blueprint():
    """测试完整的 Blueprint"""
    blueprint = Blueprint(
        project=ProjectInfo(
            name="test-project",
            display_name="测试项目",
            language="python",
            framework="fastapi",
        ),
        modules=[ModuleDefinition(name="test_module", description="测试模块")],
        apis=[
            APIDefinition(
                name="test_api",
                description="测试 API",
                module="test_module",
                method="GET",
                path="/test",
            )
        ],
        entities=[EntityDefinition(name="TestEntity", fields=[])],
        conventions=Conventions(),
    )

    assert blueprint.project.name == "test-project"
    assert len(blueprint.modules) == 1
    assert len(blueprint.apis) == 1
    assert len(blueprint.entities) == 1


def test_blueprint_get_api_by_name():
    """测试根据名称获取 API"""
    blueprint = Blueprint(
        project=ProjectInfo(
            name="test-project",
            display_name="测试项目",
            language="python",
            framework="fastapi",
        ),
        apis=[
            APIDefinition(
                name="test_api",
                description="测试 API",
                module="test_module",
                method="GET",
                path="/test",
            )
        ],
    )

    api = blueprint.get_api_by_name("test_api")
    assert api is not None
    assert api.name == "test_api"

    api = blueprint.get_api_by_name("non_existent")
    assert api is None

