from flask import Blueprint, render_template, request, send_from_directory, send_file, template_rendered, Response
from applications import logger
from applications.common.utils import http
from applications.extensions import db


class Generator:
    table_name = ""
    table_columns = ""
    power_code = ""

    def __init__(self, table_name, table_comment, table_columns, power_code):
        self.table_name = table_name
        self.table_comment = table_comment
        self.table_columns = table_columns
        self.power_code = power_code

    def generator_head(self):
        head_func = f'from applications.models import {self.table_name.title()}\n'
        head_func = head_func + f'from flask import Blueprint\n'
        head_func = head_func + f'from applications.common.utils import http\n'
        head_func = head_func + f'from applications import logger\n'
        head_func = head_func + f"bp = Blueprint('{self.table_name}', __name__, url_prefix='/{self.table_name}')\n"
        return head_func

    def generator_index(self):
        index_func = '@bp.get("/")\ndef index():\n\tfilters = []\n'
        table_columns = self.table_columns.split(',')
        module_name = ''.join(x.title() for x in self.table_name.split("_"))
        for column in table_columns:
            if column in ['id', 'created_at', 'updated_at']:
                continue
            column = column.strip()
            index_func = index_func + f'\t{column} = request.args.get("{column}")\n'
            index_func = index_func + f'\tif {column}:\n\t\tfilters.append({module_name}.{column}.contains({column}))\n'
        index_func = index_func + f'\t{self.table_name}s = {module_name}.query.filter(*filters).layui_paginate()\n'
        index_func = index_func + f'\treturn http.render_or_api("{self.table_name}/index.html", msg="查询成功",'
        index_func = index_func + f'\n\t\tcount={self.table_name}s.total,'
        index_func = index_func + f'\n\t\tdata=['
        index_func = index_func + f'\n\t\t\t{{'
        for column in table_columns:
            index_func = index_func + f'\n\t\t\t"{column}": {self.table_name}.{column},'
        index_func = index_func + f'\n\t\t\t}} for {self.table_name} in {self.table_name}s.items'
        index_func = index_func + f'\n\t\t\t])'
        logger.info(index_func)
        return index_func

    def generator_view(self):
        head_func = self.generator_head()
        index_func = self.generator_index()
        return head_func + index_func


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


if __name__ == '__main__':
    unittest.main()
