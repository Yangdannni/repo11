import unittest
from unittest.mock import patch, MagicMock
from applications.common.template import Generator


# Mock Flask's request object
class MockRequest:
    def args(self):
        return {}


# Mock http module's render_or_api function
def mock_render_or_api(*args, **kwargs):
    return 'rendered_content'


# Mock Logger
class MockLogger:
    def info(self, msg):
        pass


class TestGenerator(unittest.TestCase):

    @patch('flask.request', new=MockRequest())
    @patch('applications.common.utils.http.render_or_api', new=mock_render_or_api)
    @patch('applications.common.template.logger', new=MockLogger())
    def setUp(self):
        # 设置测试用的参数
        self.table_name = 'test_table'
        self.table_comment = 'Test Table Comment'
        self.table_columns = 'id,name,created_at,updated_at'
        self.power_code = '123456'

        # 创建Generator实例
        self.generator = Generator(self.table_name, self.table_comment, self.table_columns, self.power_code)

    def test_generator_index(self):
        # 调用待测试方法
        result = self.generator.generator_index()

        # 验证返回结果是否为字符串
        self.assertIsInstance(result, str)

        # 进一步验证字符串中是否包含期望的片段
        self.assertIn('test_table', result)
        self.assertIn('name', result)  # name列应该在生成的代码中
        self.assertIn('query.filter', result)  # 确认过滤逻辑存在
        self.assertIn('layui_paginate', result)  # 确认分页函数存在
        self.assertIn('render_or_api', result)  # 确认渲染函数被调用
    def test_generator_head(self):
        result = self.generator.generator_head()
        self.assertIsInstance(result, str)
        self.assertIn('from flask import Blueprint', result)
        self.assertIn('from applications.models.test_table import TestTable', result)
        self.assertIn('from applications.common.utils import http', result)
        self.assertIn('from applications import logger',result)
        self.assertIn("bp = Blueprint('test_table', __name__, url_prefix='/test_table')",result)
        
        

if __name__ == '__main__':
    unittest.main()