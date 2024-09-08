import datetime
import json

from flask import Blueprint, abort, render_template, request
from sqlalchemy import func

from applications import logger
from applications.common import curd
from applications.common.utils import http
from applications.common.utils.rights import authorize
from applications.extensions import db
from applications.models import Chapter, Comic
from flask_login import current_user

bp = Blueprint('chapter', __name__, url_prefix='')


@bp.get("/<int:comic_id>/chapters")
@authorize("admin:chapter:index")
def index(comic_id):
    filters = [Chapter.comic_id == comic_id]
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
            'coverUrl': chapterItem.cover_url,
            'imageUrls': chapterItem.image_urls,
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
    logger.info(f"request_json: {request_json}")
    if not request_json:
        return http.fail_api(msg="参数错误")
    comic = Comic.query.filter_by(id=comic_id).first()
    if comic is None:
        return http.fail_api(msg="漫画不存在")
    user_id = current_user.id
    if comic.author_id != user_id:
        return http.fail_api(msg="您不是漫画作者，无法添加章节")

    # 获取当前最大的章节号
    chapter_number = (
                             Chapter.query
                             .with_entities(func.max(Chapter.chapter_number))
                             .filter_by(comic_id=comic_id)
                             .scalar() or 0
                     ) + 1
    name = request_json.get('name')
    release_date = request_json.get('releaseDate')
    image_urls = request_json.get('imageUrls')
    release_date = datetime.datetime.strptime(release_date, '%Y-%m-%d') if release_date else None
    cover_url = request_json.get('coverUrl')
    chapter = Chapter(comic_id=comic_id,
                      name=name,
                      chapter_number=chapter_number,
                      release_date=release_date,
                      cover_url=cover_url,
                      image_urls=json.dumps(image_urls)
                      )
    db.session.add(chapter)
    db.session.commit()
    return http.success_api(msg="添加成功")


@bp.get("/<int:comic_id>/chapters/<int:chapter_number>")
@authorize("admin:chapter:edit")
def edit(comic_id, chapter_number):
    comic = Comic.query.filter_by(id=comic_id).first()
    chapter = Chapter.query.filter_by(comic_id=comic_id, chapter_number=chapter_number).first()
    if chapter is None or comic is None:
        abort(404)

    return render_template(
        "comic/admin/chapter/edit.html",
        chapter={
            'id': chapter.id,
            'comicId': chapter.comic_id,
            'name': chapter.name,
            'chapterNumber': chapter.chapter_number,
            'releaseDate': chapter.release_date,
            'coverUrl': chapter.cover_url or "",
            'imageUrls': json.loads(chapter.image_urls) if chapter.image_urls else []
        },
        comic={
            'name': comic.name,
            'id': comic.id
        }
    )


@bp.patch("/<int:comic_id>/chapters/<int:chapter_number>")
@authorize("admin:chapter:edit", log=True)
def update(comic_id, chapter_number):
    request_json = request.get_json(force=True)
    if not request_json:
        return http.fail_api(msg="参数错误")
    comic = Comic.query.filter_by(id=comic_id).first()
    chapter = Chapter.query.filter_by(comic_id=comic_id, chapter_number=chapter_number).first()
    if chapter is None or comic is None:
        return http.fail_api(msg="章节不存在")
    user_id = current_user.id
    if comic.author_id != user_id:
        return http.fail_api(msg="您不是漫画作者，无法修改章节"), 403
    release_date = request_json.get('releaseDate')
    imager_urls = request_json.get('imageUrls')
    if imager_urls:
        chapter.image_urls = json.dumps(imager_urls)

    chapter.release_date = datetime.datetime.strptime(release_date, '%Y-%m-%d %H:%M:%S') if release_date else None
    chapter.name = request_json.get('name')
    chapter.cover_url = request_json.get('coverUrl')
    db.session.commit()
    return http.success_api(msg="修改成功")


@bp.delete("/<int:comic_id>/chapters/<int:chapter_number>")
@authorize("admin:chapter:delete", log=True)
def delete(comic_id, chapter_number):
    chapter = Chapter.query.filter_by(comic_id=comic_id, chapter_number=chapter_number).first()
    if chapter is None:
        abort(404)
    r = curd.delete_one_by_id(Chapter, chapter.id)
    if r is None:
        return http.fail_api(msg="删除失败")
    return http.success_api(msg="删除成功")


@bp.get("/<int:comic_id>/chapters/tree")
@authorize("admin:chapter:index")
def tree(comic_id):
    comic = Comic.query.filter_by(id=comic_id).first()
    chapters = Chapter.query.filter_by(comic_id=comic_id).all()
    if chapters is None or comic is None:
        abort(404)
    return {
        "status": {"code": 200, "message": "默认"},
        "data": [{
            "name": chapter.name,
            "chapterNumber": chapter.chapter_number,
            "imageUrls": json.loads(chapter.image_urls) if chapter.image_urls else []
        } for chapter in chapters]
    }
