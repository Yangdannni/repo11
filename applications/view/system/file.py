import os
from flask import Blueprint, request, render_template, jsonify, current_app

from applications.common.curd import model_to_dicts
from applications.common.utils.http import fail_api, success_api, table_api
from applications.common.utils.rights import authorize
from applications.extensions import db, logger
from applications.models import Photo, Image
from applications.common.utils import upload as upload_curd
from applications.models.admin_photo import FileGroup
from applications.schemas.admin_photo import FileGroupOutSchema

bp = Blueprint('adminFile', __name__, url_prefix='/file')


#  图片管理
@bp.get('/')
@authorize("system:file:main")
def index():
    return render_template('system/photo/photo.html')


#  图片数据
@bp.get('/table')
@authorize("system:file:main")
def table():
    page = request.args.get('page', type=int)
    limit = request.args.get('limit', type=int)
    data, count = upload_curd.get_photo(page=page, limit=limit)
    return table_api(data=data, count=count)


#   上传
@bp.get('/upload')
@authorize("system:file:add", log=True)
def upload():
    return render_template('system/photo/photo_add.html')


#   上传接口
@bp.post('/upload')
@authorize("system:file:add", log=True)
def upload_api():
    if 'file' in request.files:
        photo = request.files['file']
        mime = request.files['file'].content_type

        file_url = upload_curd.upload_one(photo=photo, mime=mime)
        res = {
            "msg": "上传成功",
            "code": 0,
            "success": True,
            "data":
                {"src": file_url}
        }
        return jsonify(res)
    return fail_api()


#    图片删除
@bp.route('/delete', methods=['GET', 'POST'])
@authorize("system:file:delete", log=True)
def delete():
    _id = request.form.get('id')
    res = upload_curd.delete_photo_by_id(_id)
    if res:
        return success_api(msg="删除成功")
    else:
        return fail_api(msg="删除失败")


# 图片批量删除
@bp.route('/batchRemove', methods=['GET', 'POST'])
@authorize("system:file:delete", log=True)
def batch_remove():
    ids = request.form.getlist('ids[]')
    photo_name = Photo.query.filter(Photo.id.in_(ids)).all()
    upload_url = current_app.config.get("UPLOADED_PHOTOS_DEST")
    for p in photo_name:
        os.remove(upload_url + '/' + p.name)
    photo = Photo.query.filter(Photo.id.in_(ids)).delete(synchronize_session=False)
    db.session.commit()
    if photo:
        return success_api(msg="删除成功")
    else:
        return fail_api(msg="删除失败")


@bp.get("/add")
def add():
    return render_template("system/photo/add.html")


@bp.get("/group")
def group():
    filters = []
    group_id = request.args.get("groupId")
    if group_id:
        filters.append(FileGroup.id == group_id)
    group_type = request.args.get("groupType")
    if group_type:
        filters.append(FileGroup.group_type == group_type)
    file_group = FileGroup.query.filter(*filters).order_by(FileGroup.id.asc()).layui_paginate()
    tree_data = build_tree(model_to_dicts(schema=FileGroupOutSchema, data=file_group.items))
    return table_api(data=tree_data, count=file_group.total)


@bp.post("/group")
def new_group():
    req_json = request.get_json(force=True)
    logger.info("req_json:{}", req_json)
    name = req_json.get("name")
    if not name: return fail_api(msg="分组名称不能为空")
    parent_id = req_json.get("parentId", int)
    if parent_id is None:
        return fail_api(msg="父级分组不能为空")
    group_type = req_json.get("groupType")
    if not group_type: return fail_api(msg="分组类型不能为空")
    first = FileGroup.query.filter(FileGroup.name == name, FileGroup.parent_id == parent_id,
                                   FileGroup.group_type == group_type).count()
    if first > 0:
        return fail_api(msg="分组已存在")
    file_group = FileGroup(name=name, parent_id=parent_id, group_type=group_type)
    db.session.add(file_group)
    db.session.commit()
    return table_api(msg="新增成功", data=FileGroupOutSchema().dump(file_group))


@bp.delete("/group/<int:group_id>")
def delete_group(group_id):
    if FileGroup.query.filter(FileGroup.parent_id == group_id).count() > 0:
        return fail_api(msg="分组下有子分组，无法删除")
    if Image.query.filter(Image.group_id == group_id).count() > 0:
        return fail_api(msg="分组下有图片，无法删除")
    file_group = FileGroup.query.filter(FileGroup.id == group_id).first_or_404()
    db.session.delete(file_group)
    db.session.commit()
    return success_api(msg="删除成功")


@bp.patch("/group/<int:group_id>")
def update_group(group_id):
    req_json = request.get_json(force=True)
    name = req_json.get("name")
    parent_id = req_json.get("parentId")
    group_type = req_json.get("groupType")
    file_group = FileGroup.query.filter(FileGroup.id == group_id).first_or_404()
    # 判断有值再更新 否则不更新
    if name: file_group.name = name
    if parent_id: file_group.parent_id = parent_id
    if group_type: file_group.group_type = group_type
    if not name and not parent_id and not group_type:
        return fail_api(msg="修改内容不能为空")
    db.session.commit()
    return table_api(msg="修改成功", data=FileGroupOutSchema().dump(file_group))


def build_tree(data):
    # 构建映射表
    node_map = {node['id']: node for node in data}
    root_nodes = []

    # 构建树形结构
    for node in data:
        parent_id = node['parentId']
        if parent_id == 0:
            root_nodes.append(node)
        else:
            if parent_id not in node_map:
                print(f"Warning: Parent ID {parent_id} not found")
                continue
            if 'children' not in node_map[parent_id]:
                node_map[parent_id]['children'] = []
            node_map[parent_id]['children'].append(node)

    return root_nodes
