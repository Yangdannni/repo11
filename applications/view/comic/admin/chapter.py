from flask import Blueprint, abort, render_template, request
from sqlalchemy import func

from applications.common.utils import http
from applications.common.utils.rights import authorize
from applications.extensions import db
from applications.models import Chapter, Comic
from flask_login import current_user
bp = Blueprint('chapter', __name__, url_prefix='')


@bp.get("/<int:comic_id>/chapters")
@authorize("admin:chapter:index")
def index(comic_id):
    filters = []
    filters.append(Chapter.comic_id == comic_id)
    name = request.args.get('name')
    chapter_number = request.args.get('chapterNumber')
    if name:
        filters.append(Chapter.name.contains(name))
    if chapter_number:
        filters.append(Chapter.chapter_number == chapter_number)

    comic = Comic.query.filter_by(id=comic_id).first()
    if comic is None:
        abort(404)
    name = comic.name if comic else None
    chapters = Chapter.query \
        .filter(*filters) \
        .order_by(Chapter.chapter_number).layui_paginate()

    return http.render_or_api(
        "comic/admin/chapter/index.html", msg="查询成功",
        chapters=[{
            'id': chapterItem.chapter_number,
            'comicId': chapterItem.comic_id,
            'name': chapterItem.name,
            'chapterNumber': chapterItem.chapter_number,
            'releaseDate': chapterItem.release_date,
            'imageUrl': chapterItem.image_url,
            'createdAt': chapterItem.created_at,
            'updatedAt': chapterItem.updated_at,
        } for chapterItem in chapters.items],
        comic={
            'name': name,
            'id': comic_id
        }, count=chapters.total)


@bp.get("/<int:comic_id>/chapters/add")
@authorize("admin:chapter:add")
def add(comic_id):
    comic = Comic.query.filter_by(id=comic_id).first()
    if comic is None:
        abort(404)
    return render_template(
        "comic/admin/chapter/add.html",
        comic={
            'name': comic.name,
            'id': comic.id
        })

@bp.post("/<int:comic_id>/chapters")
@authorize("admin:chapter:add", log=True)
def save(comic_id):
    request_json = request.get_json(force=True)
    if not request_json:
        return http.fail_api(msg="参数错误")
    comic = Comic.query.filter_by(id=comic_id).first()
    if comic is None:
        return http.fail_api(msg="漫画不存在")
    user_id = current_user.id
    if comic.author_id != user_id:
        return http.fail_api(msg="您不是漫画作者，无法添加章节"), 403

    chapter_number = Chapter.query.with_entities(func.max(Chapter.chapter_number)).filter_by(comic_id=comic_id).scalar()
    if chapter_number is None:
        chapter_number = 1
    name = request_json.get('name')
    chapter_number = chapter_number + 1
    release_date = request_json.get('releaseDate')
    image_url = request_json.get('imageUrl')
    chapter = Chapter(comic_id=comic_id, name=name, chapter_number=chapter_number, release_date=release_date,
                      image_url=image_url)
    db.session.add(chapter)
    db.session.commit()
    return http.success_api(msg="添加成功")
