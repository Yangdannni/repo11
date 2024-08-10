from flask import Blueprint, Flask
from applications.view.comic.admin.comic import bp as comic
from applications.view.comic.admin.chapter import bp as chapter
from applications.view.comic.admin.image import bp as image

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def register_admin_bps(app: Flask):
    comic.register_blueprint(chapter)
    admin_bp.register_blueprint(comic)

    app.register_blueprint(admin_bp)
    app.register_blueprint(image)
