from flask import Blueprint, render_template, redirect, url_for, current_app
from flask_login import login_required, current_user

bp = Blueprint('index', __name__, url_prefix='/')


# 首页
@bp.get('/')
@login_required
def index():
    user = current_user
    return render_template('system/index.html', user=user)

# 这个首页会被替换
# @bp.get('/')
# @login_required
# def comic_index():
#     user = current_user
#     return render_template('system/index.html', user=user)

