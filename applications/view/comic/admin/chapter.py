from flask import Blueprint, abort, request

from applications.common.utils import http
from applications.common.utils.rights import authorize
from applications.models import Chapter, Comic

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
        "comic/admin/chapter/index.html",msg="查询成功",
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
