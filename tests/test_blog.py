# test_init.py
import pytest
from flask import Flask

from applications import create_app
from applications.view.blog import register_blog


# 创建一个Flask应用实例用于测试
@pytest.fixture
def test_client():
    app = create_app()

    # 由于register_blog函数内部会调用app.add_url_rule，我们需要确保app是测试模式
    app.testing = True

    # 注册blog视图
    # register_blog(app)

    # 使用pytest的测试客户端
    with app.test_client() as client:
        yield client


# 测试register_blog函数是否正确注册了路由
def test_register_blog(test_client):
    # 测试客户端发送GET请求到'/blog'，期望返回状态码为200
    response = test_client.get('/blog')
    assert response.status_code == 200
