from flask import Blueprint, render_template
from applications.common.utils import http
from applications.models.comic import ChapterImage, Chapter, Image
from applications.extensions import db
from applications.view.comic import get_comic

chapter_bp = Blueprint('chapter', __name__)




@chapter_bp.get("/<int:chapter_id>")
def index(chapter_id):
    if (
        images := ChapterImage.query.filter_by(chapter_id=chapter_id)
        .order_by(ChapterImage.order_id)
        .all()
    ):
        return render_template("comic/show.html", chapterImages=images)
    return render_template("errors/404.html")


@chapter_bp.get("/<int:comic_id>/chapters")
def chapter(comic_id):
    print(f"comic_id ==============={comic_id}")
    chapters =  Chapter.query\
        .filter_by(comic_id=comic_id)\
        .order_by(Chapter.chapter_number).all()
        
    print(f"chapters ============== [{chapters}]")
    return render_template(
            "comic/chapter.html",
            chapters=[{
                'id': chapter.id,
                'comicId':chapter.comic_id,
                'name': chapter.name,
                'chapterNumber': chapter.chapter_number,
                'releaseDate': chapter.release_date,
                'imageUrl':chapter.image_url
            } for chapter in chapters])
    
@chapter_bp.get("<int:comic_id>/chapters/<int:chapter_id>")
def show(comic_id,chapter_id):
    comic_name = comic.name if (comic := get_comic(comic_id)) else None
    chapter_name = chapter.name if (chapter:= Chapter.query.filter_by(id=chapter_id).first()) else None
    return render_template(
        "comic/show.html",
        chapter={
                "comicId":comic_id,
                "chapterId":chapter_id,
                "comicName":comic_name,
                "chapterName":chapter_name
            })

@chapter_bp.get("<int:comic_id>/chapters/<int:chapter_id>/next")
def next(comic_id,chapter_id):
    chapterImages = db.session.query(
            ChapterImage,
            Image
        ).filter_by(
            ChapterImage.comic_id==comic_id,
            ChapterImage.chapter_id==chapter_id,
        ).outerjoin(
            Image,Image.id==ChapterImage.image_id
        ).order_by(
            ChapterImage.order_id
        ).layui_paginate()
    print("=============================")
    print(chapterImages.total)
    print("=============================")
    return http.table_api(
        data=[{
                'comic_id': chapterImage.comic_id,
                'chapter_id': chapterImage.chapter_id,
                'image_id': chapterImage.image_id,
                'order_id': chapterImage.order_id,
                'url': image.url,
                'md5': image.md5
            }for chapterImage, image in chapterImages],
        count=chapterImages.total)