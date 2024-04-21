from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user

bp = Blueprint('index', __name__, url_prefix='/')


# 首页
@bp.get('/system')
@login_required
def index():
    user = current_user
    return render_template('system/index.html', user=user)


@bp.get('/')
def comic_index():
    return redirect(url_for('comics.index'))

