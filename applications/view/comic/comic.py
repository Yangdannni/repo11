from flask import Blueprint, render_template, request

from applications.common.utils.http import table_api
from applications.common.utils.validate import str_escape
from applications.extensions import db
from applications.models import Comic, User, Chapter

comic_bp = Blueprint('comics', __name__, url_prefix='/comics')


@comic_bp.get('/')
def index():
    return render_template("index.html")


@comic_bp.get('/data')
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


@comic_bp.get("/<int:comic_id>/chapter")
def chapter(comic_id):
    chapters = Chapter.query\
        .filter_by(comic_id=comic_id)\
        .order_by(Chapter.chapter_number).all()
    if chapters:
        return render_template(
            "comic/chapter.html",
            chapters=[{
                'id': chapter.id,
                'name': chapter.name,
                'chapterNumber': chapter.chapter_number,
                'releaseDate': chapter.release_date,
                'imageUrl':chapter.image_url
            } for chapter in chapters])
    return render_template("errors/404.html")


def date_format(date, format_str='%Y-%m-%d %H:%M:%S'):
    return date.strftime(format_str) if date else None
