import io
import zipfile

from flask import Blueprint, render_template, request, send_from_directory, send_file, template_rendered, Response
from applications import logger
from applications.common.utils import http
from applications.extensions import db
from applications.models import DictType
from applications.models.admin_generator import Generator
from applications.common import template
import re

bp = Blueprint('generator', __name__, url_prefix='/generator')

TEMPLATE_INDEX = "system/common/template_index.html"
TEMPLATE_ADD = "system/common/template_add.html"
TEMPLATE_EDIT = "system/common/template_edit.html"


@bp.get("/")
def index():
    filters = []
    table_name = request.args.get("tableName")
    table_comment = request.args.get("tableComment")
    menu_name = request.args.get("menuName")
    if table_name:
        filters.append(Generator.table_name.contains(table_name))
    if table_comment:
        filters.append(Generator.table_comment.contains(table_comment))
    if menu_name:
        filters.append(Generator.menu_name.contains(menu_name))
    filters.append(Generator.is_deleted == 1)
    generators = Generator.query.filter(*filters).layui_paginate()
    return http.render_or_api("system/generator/index.html", msg="查询成功",
                              count=generators.total,
                              data=[
                                  {
                                      "id": generator.id,
                                      "tableName": generator.table_name,
                                      "tableComment": generator.table_comment,
                                      "tableColumns": get_dict_type_list(generator.table_columns.split(',')),
                                      "powerCode": generator.power_code,
                                      "powerUrl": generator.power_url,
                                      "menuName": generator.menu_name,
                                      "createdAt": generator.created_at,
                                      "updatedAt": generator.updated_at,
                                  } for generator in generators.items
                              ])


@bp.get("/add")
def add():
    return http.render_or_api("system/generator/add.html")


@bp.get("/<int:id>/edit")
def edit(id):
    generator = Generator.query.filter_by(id=id, is_deleted=1).first()
    return render_template("system/generator/edit.html", item={
        "id": generator.id,
        "tableName": generator.table_name,
        "tableComment": generator.table_comment,
        "tableColumns": generator.table_columns,
        "powerCode": generator.power_code,
        "powerUrl": generator.power_url,
        "menuName": generator.menu_name,
        "createdAt": generator.created_at,
        "updatedAt": generator.updated_at,
    })


@bp.put("/<int:id>")
def put(id):
    logger.info("id:{}", id)
    return http.success_api("修改成功" + str(id))


@bp.post("/")
def new():
    req_json = request.get_json(force=True)
    logger.info("req_json:[{}]", req_json)
    table_name = req_json.get("tableName")
    if not re.match('^[a-z][a-z_]*[a-z]$', table_name):
        return http.fail_api(msg="表名不符合规范")
    table_comment = req_json.get("tableComment")
    table_columns = req_json.get("tableColumns")
    power_code = req_json.get("powerCode")
    power_url = req_json.get("powerUrl")
    # model 0-页面和实体类，1-实体，2-页面
    model = req_json.get("model")
    menu_name = req_json.get("menuName")
    generator = Generator(table_name=table_name, table_comment=table_comment,
                          table_columns=table_columns,
                          power_code=power_code,
                          power_url=power_url,
                          menu_name=menu_name)
    db.session.add(generator)
    db.session.commit()
    if generator.id is None:
        return http.fail_api(msg="增加失败")
    return http.success_api(msg="增加成功")


@bp.delete("/")
def delete():
    ids = request.args.get("ids")
    logger.info("generator_id:{}", ids)
    if ids is None:
        return http.fail_api(msg="请选择要删除数据")
    row = Generator.query.filter(Generator.id.in_(ids.split(","))).update({"is_deleted": 0})
    if row:
        db.session.commit()
        return http.success_api(msg="删除成功")
    return http.fail_api(msg="数据不存在")


def generate_view_template(generator: Generator):
    table_name = generator.table_name
    table_comment = generator.table_comment
    table_columns = generator.table_columns
    power_code = generator.power_code
    generator = template.Generator(table_name, table_comment, table_columns, power_code)
    return generator.generator_view()


@bp.get("/<int:id>/download")
def download(id):
    generator = Generator.query.filter_by(id=id).first()
    if generator is None:
        return http.fail_api(msg="数据不存在")
    item = {
        "tableName": generator.table_name,
        "tableComment": generator.table_comment,
        "tableColumns": [
            {
                'title': get_dict_type(column)['typeName'],
                'field': column,
                'width': 100
            } for column in generator.table_columns.split(',')
        ],
        "powerCode": generator.power_code,
        "powerUrl": generator.power_url,
        "menuName": generator.menu_name,
        "createdAt": generator.created_at,
        "updatedAt": generator.updated_at,
    }
    # 渲染模板
    template_index = render_template(TEMPLATE_INDEX, item=item)
    template_add = render_template(TEMPLATE_ADD, item=item)
    template_edit = render_template(TEMPLATE_EDIT, item=item)
    # 生成类模板
    class_template = generate_model_template(generator)
    # 视图模板
    view_template = generate_view_template(generator)
    # 压缩模板用于下载
    filename = f"{generator.table_name}.zip"
    memory_file = io.BytesIO()
    dir_name = generator.table_name
    with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"{dir_name}/index.html", template_index.encode('utf-8'))
        zf.writestr(f"{dir_name}/add.html", template_add.encode('utf-8'))
        zf.writestr(f"{dir_name}/edit.html", template_edit.encode('utf-8'))
        zf.writestr(f"model/{generator.table_name}.py", class_template.encode('utf-8'))
        zf.writestr(f"view/{dir_name}/{generator.table_name}.py", view_template.encode('utf-8'))

    return send_file(memory_file, mimetype='text/html',
                     as_attachment=True,
                     download_name=filename)


@bp.get("/<int:id>/template")
def add_template(id):
    template = request.args.get("template")
    generator = Generator.query.filter_by(id=id).first()

    template_name = "system/common/template_index.html"
    power_url = f"/system/generator/{id}/template?template=add"
    if template == "add":
        template_name = "system/common/template_add.html"
    return render_template(template_name,
                           show=True,  # 是否是展示
                           item={
                               "tableName": generator.table_name,
                               "tableComment": generator.table_comment,
                               "tableColumns": [{
                                   'title': get_dict_type(column)['typeName'],
                                   'field': column,
                                   'width': 100
                               } for column in generator.table_columns.split(',')],
                               "powerCode": generator.power_code,
                               "powerUrl": power_url,
                               "menuName": generator.menu_name,
                               "createdAt": generator.created_at,
                               "updatedAt": generator.updated_at,
                           })


def get_dict_type_list(type_codes):
    logger.info("type_codes:{}", type_codes)
    dict_type_list = DictType.query.filter(DictType.type_code.in_(type_codes)).all()
    return [
        {
            "typeName": dict_type.type_name,
            "typeCode": dict_type.type_code,
        } for dict_type in dict_type_list]


def get_dict_type(type_code):
    dict_type = DictType.query.filter_by(type_code=type_code).first()
    return {
        "typeName": dict_type.type_name,
        "typeCode": dict_type.type_code,
    }


def generate_model_template(generator: Generator) -> str:
    table_name = generator.table_name
    components = table_name.split('_')
    class_name = ''.join(''.join(x.title() for x in components))
    header = "import datetime\n"
    header += "from applications.extensions import db\n\n\n"
    class_template = f"{header}class {class_name}(db.Model):\n"
    class_template += f"    __tablename__ = '{table_name}'\n"
    class_template += "    id = db.Column(db.Integer, primary_key=True, comment='ID')\n"

    for column in generator.table_columns.split(','):
        if column in ['id', 'created_at', 'updated_at']:
            continue
        class_template += f"    {column} = db.Column(db.String(256), comment='{get_dict_type(column)['typeName']}')\n"
    class_template += "    created_at = db.Column(db.DateTime, default=datetime.datetime.now, comment='创建时间')\n"
    class_template += ("    updated_at = db.Column(db.DateTime, default=datetime.datetime.now, "
                       "onupdate=datetime.datetime.now, comment='更新时间')\n")

    logger.info("class_template: {}", class_template)
    return class_template
