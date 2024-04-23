from flask import Blueprint, render_template
from applications.models.comic import ChapterImage

chapter_bp = Blueprint('chapter', __name__, url_prefix='/chapter')


@chapter_bp.get("/<int:chapter_id>")
def index(chapter_id):
    images = ChapterImage.query.filter_by(chapter_id=chapter_id).order_by(ChapterImage.order).all()
    if images:
        return render_template("comic/show.html", chapterImages=images)
    return render_template("errors/404.html")