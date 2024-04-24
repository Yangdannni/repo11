from flask import Flask

from applications.view.comic.admin import register_admin_bps
from applications.view.comic.comic import comic_bp, get_comic
from applications.view.comic.chapter import chapter_bp
from applications.view.comic.chapter_image import image_bp


def register_comic(app: Flask):
    register_admin_bps(app)
    comic_bp.register_blueprint(chapter_bp)
    comic_bp.register_blueprint(image_bp)
    app.register_blueprint(comic_bp)
