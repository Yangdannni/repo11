from flask import Blueprint, render_template

bp_comic = Blueprint('comics', __name__, template_folder='templates', static_folder="static", url_prefix="/comics")


@bp_comic.get('/')
def index():
    return render_template("index.html")
