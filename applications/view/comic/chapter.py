import os

from flask import Blueprint, render_template, request, send_from_directory, current_app, url_for, send_file
from sqlalchemy import desc

from applications.common.utils import http
from applications.common.utils.rights import authorize
from applications.models.comic import ChapterImage, Chapter, Image
from applications.extensions import db
from applications.view.comic import get_comic

chapter_bp = Blueprint('chapter', __name__)


@chapter_bp.get("/<int:chapter_id>")
@authorize("comics:chapter:index")
def index(chapter_id):
    if (
            images := ChapterImage.query.filter_by(
                chapter_id=chapter_id
            ).order_by(
                ChapterImage.order_id
            ).all()
    ):
        return render_template("comic/show.html", chapterImages=images)
    return render_template("errors/404.html")


@chapter_bp.get("/<int:comic_id>/chapters")
@authorize("comics:chapter:index")
def chapter(comic_id):
    # print(f"comic_id ==============={comic_id}")
    chapters = Chapter.query \
        .filter_by(comic_id=comic_id) \
        .order_by(Chapter.chapter_number).all()
    comic = get_comic(comic_id)
    name = comic.name if comic else None
    # print(f"chapters ============== [{chapters}]")
    return render_template(
        "comic/chapter.html",
        chapters=[{
            'id': chapterItem.chapter_number,
            'comicId': chapterItem.comic_id,
            'name': chapterItem.name,
            'chapterNumber': chapterItem.chapter_number,
            'releaseDate': chapterItem.release_date,
            'imageUrl': chapterItem.image_url
        } for chapterItem in chapters],
        comic={
            'name': name,
            'id': comic_id
        })


@chapter_bp.get("<int:comic_id>/chapters/<int:chapter_id>")
@authorize("comics:chapter:index")
def show(comic_id, chapter_id):
    comic_name = comic.name if (comic := get_comic(comic_id)) else None
    chapter_name = chapter.name if (chapter := Chapter.query.filter_by(chapter_number=chapter_id).first()) else None
    last_chapter_id, next_chapter_id, count = nextPage(comic_id, chapter_id)
    return render_template(
        "comic/show.html",
        chapter={
            "comicId": comic_id,
            "chapterId": chapter_id,
            "comicName": comic_name,
            "chapterName": chapter_name,
            "nextChapterId": next_chapter_id,
            "lastChapterId": last_chapter_id,
            "total": count
        })


@chapter_bp.get("<int:comic_id>/chapters/<int:chapter_id>/next")
@authorize("comics:chapter:index")
def next(comic_id, chapter_id):
    filters = []
    if comic_id:
        filters.append(ChapterImage.comic_id == comic_id)
    if comic_id:
        filters.append(ChapterImage.chapter_id == chapter_id)
    chapterImages = db.session.query(
        ChapterImage,
        Image
    ).filter(
        *filters
    ).outerjoin(
        Image, Image.id == ChapterImage.image_id
    ).order_by(
        ChapterImage.order_id
    ).layui_paginate()
    last_chapter_id, next_chapter_id, count = nextPage(comic_id, chapter_id)
    return http.table_api(
        data=[{
            'comicId': chapterImage.comic_id,
            'chapterId': chapterImage.chapter_id,
            'imageId': chapterImage.image_id,
            'orderId': chapterImage.order_id,
            'url': get_url(image),
            'md5': image.md5 + ".jpg" if image else None,
            'nextChapterId': next_chapter_id,
            'lastChapterId': last_chapter_id
        } for chapterImage, image in chapterImages.items],
        count=chapterImages.total, limit=chapterImages.per_page)


def get_url(image: Image):
    if image and image.is_local == 1:
        return image.md5 + ".jpg"
    elif image:
        return image.url
    return None


def nextPage(comic_id, chapter_id):
    # 下一页
    next_chapter = Chapter.query \
        .filter_by(comic_id=comic_id) \
        .filter(Chapter.chapter_number > chapter_id).first()
    # 上一页
    last_chapter = Chapter.query \
        .filter_by(comic_id=comic_id) \
        .filter(Chapter.chapter_number < chapter_id).order_by(desc(Chapter.chapter_number)).first()
    count = Chapter.query \
        .filter_by(comic_id=comic_id).count()
    last_chapter_id = chapter_id
    next_chapter_id = chapter_id
    if last_chapter:
        last_chapter_id = last_chapter.chapter_number
    if next_chapter:
        next_chapter_id = next_chapter.chapter_number
    print(f"================next_chapter: {next_chapter_id} last_chapter: {last_chapter_id} count:{count} =========")
    return last_chapter_id, next_chapter_id, count
