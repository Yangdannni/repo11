import logging
from datetime import datetime

from flask import Blueprint, render_template, request,session

from applications.common.utils.http import table_api, fail_api, success_api
from applications.common.utils.rights import authorize
from applications.common.utils.validate import str_escape
from applications.extensions import db
from applications.models import Comic, User

bp = Blueprint('comics', __name__, url_prefix='/comics')


@bp.get("/")
@authorize("admin:comic:index")
def index():
    return render_template('comic/admin/index.html')


@bp.get('/add')
@authorize("admin:comic:add", log=True)
def add():
    return render_template("comic/admin/add.html")


@bp.get("/data")
@authorize("admin:comic:index")
def index_data():
    # 获取请求参数
    comic_name = str_escape(request.args.get('comicName', type=str))
    user_id = request.args.get('userId', type=int)
    author_name = request.args.get('authorName', type=str)

    filters = []
    if comic_name:
        filters.append(Comic.name.contains(comic_name))
    if author_name:
        filters.append(User.name.contains(author_name))
    if user_id:
        filters.append(Comic.author_id == user_id)

    query = db.session.query(
        Comic,
        User
    ).filter(*filters).outerjoin(User, User.id == Comic.author_id).layui_paginate()

    return table_api(
        data=[{
            'id': comic.id,
            'name': comic.name,
            'description': comic.description,
            'authorName': user.username,
            'coverImage': comic.cover_image,
            'status': comic.status,
            'releaseDate': date_format(comic.release_date),
            'createdAt': date_format(comic.created_at),
            'updatedAt': date_format(comic.updated_at),
        } for comic, user in query.items],
        count=query.total)


@bp.post('/')
@authorize("admin:comic:add")
def save():
    req_json = request.get_json(force=True)
    print(req_json)
    name = req_json.get('name')
    if name is None:
        return fail_api(msg="名称不能为空")
    author_id = session.get("_user_id")
    description = req_json.get('description')
    cover_image = req_json.get('coverImage')
    release_date = req_json.get('releaseDate') or None
    if release_date is not None and release_date != '':
        release_date = datetime.strptime(release_date, '%Y-%m-%d')
    status = req_json.get('status') or '0'
    comic = Comic(name=name,
                  author_id=author_id,
                  description=description,
                  cover_image=cover_image,
                  release_date=release_date,
                  status=status)
    db.session.add(comic)
    db.session.commit()
    return success_api(msg="增加成功")


def date_format(date, format_str='%Y-%m-%d %H:%M:%S'):
    return date.strftime(format_str) if date else None
