from flask import Blueprint, render_template, request

from applications.common.utils.http import table_api
from applications.common.utils.rights import authorize
from applications.common.utils.validate import str_escape
from applications.extensions import db
from applications.models import Comic, User, Chapter

comic_bp = Blueprint('comics', __name__, url_prefix='/comics')


@comic_bp.get('/')
@authorize("comic:index")
def index():
    return render_template("comic/index.html")


@comic_bp.get('/data')
@authorize("comic:index")
def data():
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
    filters.append(Comic.is_deleted == 1)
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
            'releaseDate': date_format(comic.release_date),
        } for comic, user in query.items],
        count=query.total)


def date_format(date, format_str='%Y-%m-%d %H:%M:%S'):
    return date.strftime(format_str) if date else None


def get_comic(comic_id) -> Comic:
    return Comic.query.filter_by(id=comic_id).first()
