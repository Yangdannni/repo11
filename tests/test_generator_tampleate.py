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
        self.assertIn('from applications import logger', result)
        self.assertIn("bp = Blueprint('test_table', __name__, url_prefix='/test_table')", result)

    def test_generator_new(self):
        # 测试生成新增方法代码的方法
        generator = Generator(self.table_name, self.table_comment, self.table_columns, self.power_code)
        new_func = generator.generator_new()
        # 由于new_func的输出很长，这里只检查是否包含特定的字符串
        self.assertIn('@bp.post("/")', new_func)
        self.assertIn('request.get_json(force=True)', new_func)
        self.assertIn('db.session.add', new_func)
        self.assertIn('db.session.commit()', new_func)
        self.assertIn('success_api(msg="增加成功")', new_func)

    def test_generator_update(self):
        # 测试生成更新方法代码的方法
        generator = Generator(self.table_name, self.table_comment, self.table_columns, self.power_code)
        update_func = generator.generator_update()
        # 由于update_func的输出很长，这里只检查是否包含特定的字符串
        self.assertIn('@bp.patch("/<int:id>")', update_func)
        self.assertIn('request.get_json(force=True)', update_func)
        self.assertIn('TestTable.query.filter_by', update_func)
        self.assertIn('db.session.commit()', update_func)
        self.assertIn('success_api(msg="修改成功")', update_func)
        self.assertIn('fail_api(msg="修改失败")', update_func)

    @patch('applications.common.template.logger')
    def test_generator_delete(self, mock_logger):
        # 设置待测对象的属性
        generator = Generator(self.table_name, self.table_comment, self.table_columns, self.power_code)

        # 调用待测方法
        delete_func = generator.generator_delete()

        # 验证生成的函数字符串是否符合预期
        expected_delete_func = (
            '@bp.delete("/<int:id>")\n'
            '@authorize("test_table:delete")\ndef delete(id):\n'
            '\ttest_table = test_table.query.filter_by(id=id).delete()\n'
            '\tdb.session.commit()\n'
            '\tif test_table is None:\n'
            '\t\treturn fail_api(msg="删除失败")\n'      
            '\treturn success_api(msg="删除成功")'
        )
        assert delete_func == expected_delete_func

        # 验证 logger.info 是否被调用
        mock_logger.info.assert_called_once_with(delete_func)

    def test_generator_view(self):
        generator = Generator(self.table_name, self.table_comment, self.table_columns, self.power_code)
        view_func = generator.generator_view()
        # Here we just check if the view function contains both head and index parts
        self.assertIn(generator.generator_head(), view_func)
        self.assertIn(generator.generator_index(), view_func)
        self.assertIn(generator.generator_new(), view_func)
        self.assertIn(generator.generator_update(), view_func)
        self.assertIn(generator.generator_delete(), view_func)

    # 测试生成模型模板的函数
    def test_generator_model(self):
        # 创建 Generator 实例
        generator = Generator(self.table_name, self.table_comment, self.table_columns, self.power_code)
        # 设置实例属性
        generator.table_name = "user_info"
        generator.table_columns = "username,password,age"

        # 调用 generator_model 函数
        model_template = generator.generator_model()

        # 定义期望的模板字符串
        expected_template = (
            "import datetime\n"
            "from applications.extensions import db\n\n\n"
            "class UserInfo(db.Model):\n"
            "    __tablename__ = 'user_info'\n"
            "    id = db.Column(db.Integer, primary_key=True, comment='ID')\n"
            "    username = db.Column(db.String(256), comment='username')\n"
            "    password = db.Column(db.String(256), comment='password')\n"
            "    age = db.Column(db.String(256), comment='age')\n"
            "    created_at = db.Column(db.DateTime, default=datetime.datetime.now, comment='创建时间')\n"
            "    updated_at = db.Column(db.DateTime, default=datetime.datetime.now, "
            "onupdate=datetime.datetime.now, comment='更新时间')\n"
        )

        # 断言生成的模板与期望的模板一致
        assert model_template == expected_template



from applications.common.template import snake_to_pascal, lowercase_first


class TestTemplateFunctions(unittest.TestCase):

    def test_snake_to_pascal(self):
        # 测试空字符串
        self.assertEqual(snake_to_pascal(''), '')
        # 测试没有下划线的字符串
        self.assertEqual(snake_to_pascal('hello'), 'Hello')
        # 测试含有下划线的字符串
        self.assertEqual(snake_to_pascal('hello_world'), 'HelloWorld')
        # 测试自定义分隔符
        self.assertEqual(snake_to_pascal('hello-world', split_char='-'), 'HelloWorld')
        # 测试多个连续分隔符
        self.assertEqual(snake_to_pascal('hello___world'), 'HelloWorld')

    def test_lowercase_first(self):
        # 测试空字符串
        self.assertEqual(lowercase_first(''), '')
        # 测试没有下划线的字符串
        self.assertEqual(lowercase_first('Hello'), 'hello')
        # 测试含有下划线的字符串
        self.assertEqual(lowercase_first('Hello_World'), 'helloWorld')
        # 测试自定义分隔符
        self.assertEqual(lowercase_first('Hello-World', split_char='-'), 'helloWorld')
        # 测试多个连续分隔符
        self.assertEqual(lowercase_first('Hello___World'), 'helloWorld')


if __name__ == '__main__':
    unittest.main()
