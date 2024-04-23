from flask import Blueprint, Flask
from applications.view.comic.admin.comic import bp as comic

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def register_admin_bps(app: Flask):
    admin_bp.register_blueprint(comic)

    app.register_blueprint(admin_bp)
