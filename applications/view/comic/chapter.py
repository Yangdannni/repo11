import os

from flask import Blueprint, render_template, request, send_from_directory, current_app, url_for, send_file
from sqlalchemy import desc

from applications.common.utils import http
from applications.common.utils.rights import authorize
from applications.models.comic import ChapterImage, Chapter, Image
from applications.extensions import db
from applications.view.comic import get_comic

chapter_bp = Blueprint('chapter', __name__)


@chapter_bp.get("/<int:chapter_number>")
@authorize("comics:chapter:index")
def index(chapter_number):
    if (
            images := ChapterImage.query.filter_by(
                chapter_id=chapter_number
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


@chapter_bp.get("<int:comic_id>/chapters/<int:chapter_number>")
@authorize("comics:chapter:index")
def show(comic_id, chapter_number):
    comic_name = comic.name if (comic := get_comic(comic_id)) else None
    chapter_name = chapter.name if (chapter := Chapter.query.filter_by(chapter_number=chapter_number).first()) else None
    last_chapter_number, next_chapter_number, count = nextPage(comic_id, chapter_number)
    return render_template(
        "comic/show.html",
        chapter={
            "comicId": comic_id,
            "chapterId": chapter_number,
            "comicName": comic_name,
            "chapterName": chapter_name,
            "nextChapterId": next_chapter_number,
            "lastChapterId": last_chapter_number,
            "total": count
        })


@chapter_bp.get("<int:comic_id>/chapters/<int:chapter_number>/next")
@authorize("comics:chapter:index")
def next(comic_id, chapter_number):
    filters = []
    if comic_id:
        filters.append(ChapterImage.comic_id == comic_id)
    if comic_id:
        filters.append(ChapterImage.chapter_id == chapter_number)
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
    last_chapter_number, next_chapter_number, count = nextPage(comic_id, chapter_number)
    return http.table_api(
        data=[{
            'comicId': chapterImage.comic_id,
            'chapterId': chapterImage.chapter_id,
            'imageId': chapterImage.image_id,
            'orderId': chapterImage.order_id,
            'url': get_url(image),
            'md5': image.md5 + ".jpg" if image else None,
            'nextChapterId': next_chapter_number,
            'lastChapterId': last_chapter_number
        } for chapterImage, image in chapterImages.items],
        count=chapterImages.total, limit=chapterImages.per_page)


def get_url(image: Image):
    if image and image.is_local == 1:
        return image.md5 + ".jpg"
    elif image:
        return image.url
    return None


def nextPage(comic_id, chapter_number):
    # 下一页
    next_chapter = Chapter.query \
        .filter_by(comic_id=comic_id) \
        .filter(Chapter.chapter_number > chapter_number).order_by(Chapter.chapter_number).first()
    # 上一页
    last_chapter = Chapter.query \
        .filter_by(comic_id=comic_id) \
        .filter(Chapter.chapter_number < chapter_number).order_by(desc(Chapter.chapter_number)).first()
    count = Chapter.query \
        .filter_by(comic_id=comic_id).count()
    last_chapter_number = chapter_number
    next_chapter_number = chapter_number
    if last_chapter:
        last_chapter_number = last_chapter.chapter_number
    if next_chapter:
        next_chapter_number = next_chapter.chapter_number
    print(f"================next_chapter: {next_chapter_number} last_chapter: {last_chapter_number} count:{count} =========")
    return last_chapter_number, next_chapter_number, count
