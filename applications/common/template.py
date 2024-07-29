from flask import Blueprint, render_template, request, send_from_directory, send_file, template_rendered, Response
from applications import logger
from applications.common.utils import http
from applications.extensions import db
from functools import partial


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
        head_func = f'from flask import Blueprint\n'
        head_func = head_func + f'from applications.models.{self.table_name} import {"".join(s.title() for s in self.table_name.split("_"))}\n'
        head_func = head_func + f'from applications.common.utils import http\n'
        head_func = head_func + f'from applications import logger\n'
        head_func = head_func + f"bp = Blueprint('{self.table_name}', __name__, url_prefix='/{self.table_name}')\n"
        return head_func

    def generator_index(self):
        index_func = '@bp.get("/")\ndef index():\n\tfilters = []\n'
        table_columns = self.table_columns.split(',')
        module_name = snake_to_pascal(self.table_name)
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
            index_func = index_func + f'\n\t\t\t\t"{column}": {self.table_name}.{column},'
        index_func = index_func + f'\n\t\t\t}} for {self.table_name} in {self.table_name}s.items'
        index_func = index_func + f'\n\t\t\t])'
        logger.info(index_func)
        return index_func

    def generator_new(self):
        new_func = f'@bp.post("/")\n@authorize("{self.table_name}:add")\ndef new():\n\treq_json = request.get_json(force=True)'
        for column in self.table_columns.split(','):
            if column in ['id', 'created_at', 'updated_at']:
                continue
            column = column.strip()
            new_func = new_func + f'\n\t{column} = req_json.get("{lowercase_first(column)}")'
        module_name = snake_to_pascal(self.table_name)
        new_func = new_func + f'\n\t{self.table_name} = {module_name}('
        for column in self.table_columns.split(','):
            if column in ['id', 'created_at', 'updated_at']:
                continue
            column = column.strip()
            new_func = new_func + f'\n\t\t\t{column}={column},'
        new_func.rstrip(',')
        new_func = new_func + f'\n\t)'
        new_func = new_func + f'\n\tdb.session.add({self.table_name})'
        new_func = new_func + f'\n\tdb.session.commit()'
        new_func = new_func + f'\n\treturn success_api(msg="增加成功")'
        logger.info(new_func)
        return new_func

    def generator_update(self):
        update_func = f'@bp.patch("/<int:id>")\n@authorize("{self.table_name}:edit")\ndef update(id):\n\treq_json = request.get_json(force=True)'
        for column in self.table_columns.split(','):
            if column in ['id', 'created_at', 'updated_at']:
                continue
            column = column.strip()
            update_func = update_func + f'\n\t{column} = req_json.get("{lowercase_first(column)}")'
        module_name = snake_to_pascal(self.table_name)
        update_func = update_func + f'\n\t{self.table_name} = {module_name}.query.filter_by(id=id)'
        update_func = update_func + f'\n\tif comic is None:'
        update_func = update_func + f'\n\t\treturn fail_api(msg="数据不存在")'
        update_func = update_func + f'\n\tcount = {self.table_name}.update(dict('
        for column in self.table_columns.split(','):
            if column in ['id', 'created_at', 'updated_at']:
                continue
            column = column.strip()
            update_func = update_func + f'\n\t\t{column}={column},'
        update_func.rstrip(',')
        update_func = update_func + f'\n\t)'
        update_func = update_func + f'\n\tdb.session.commit()'
        update_func = update_func + f'\n\tif count > 0:'
        update_func = update_func + f'\n\t\treturn success_api(msg="修改成功")'
        update_func = update_func + f'\n\treturn fail_api(msg="修改失败")'
        logger.info(update_func)
        return update_func

    def generator_delete(self):
        delete_func = f'@bp.delete("/<int:id>")\n@authorize("{self.table_name}:delete")\ndef delete(id):'
        delete_func = delete_func + f'\n\t{self.table_name} = {self.table_name}.query.filter_by(id=id).delete()'
        delete_func = delete_func + f'\n\tdb.session.commit()'
        delete_func = delete_func + f'\n\tif {self.table_name} is None:'
        delete_func = delete_func + f'\n\t\treturn fail_api(msg="删除失败")'
        delete_func = delete_func + f'\n\treturn success_api(msg="删除成功")'
        logger.info(delete_func)
        return delete_func

    def generator_view(self):
        head_func = self.generator_head()
        index_func = self.generator_index()
        new_func = self.generator_new()
        update_func = self.generator_update()
        delete_func = self.generator_delete()
        return head_func + "\n\n\n" + index_func + "\n\n\n" + new_func + "\n\n\n" + update_func + "\n\n\n" + delete_func

    def generator_model(self):
        table_name = self.table_name
        components = table_name.split('_')
        class_name = ''.join(''.join(x.title() for x in components))
        header = "import datetime\n"
        header += "from applications.extensions import db\n\n\n"
        class_template = f"{header}class {class_name}(db.Model):\n"
        class_template += f"    __tablename__ = '{table_name}'\n"
        class_template += "    id = db.Column(db.Integer, primary_key=True, comment='ID')\n"

        for column in self.table_columns.split(','):
            if column in ['id', 'created_at', 'updated_at']:
                continue
            class_template += f"    {column} = db.Column(db.String(256), comment='{column}')\n"
        class_template += "    created_at = db.Column(db.DateTime, default=datetime.datetime.now, comment='创建时间')\n"
        class_template += ("    updated_at = db.Column(db.DateTime, default=datetime.datetime.now, "
                           "onupdate=datetime.datetime.now, comment='更新时间')\n")

        logger.info("class_template: {}", class_template)
        return class_template


def snake_to_pascal(src_str, split_char='_'):
    return ''.join(x.title() for x in src_str.split(split_char))


def lowercase_first(src_str, split_char='_'):
    if src_str is None or len(src_str) == 0:
        return src_str
    s = snake_to_pascal(src_str, split_char)
    return partial(str.lower)(s[0]) + s[1:]
