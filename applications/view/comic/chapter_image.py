import os

from flask import Blueprint, render_template, request, send_from_directory, current_app, url_for, send_file
from sqlalchemy import desc

from applications.common.utils import http
from applications.models.comic import ChapterImage, Chapter, Image
from applications.extensions import db
from applications.view.comic import get_comic

image_bp = Blueprint('images', __name__, url_prefix="/images")


@image_bp.get("/<int:image_id>")
def index(image_id):
    image = Image.query.get(image_id)
    if image and image.is_local == 1:
        print(f" uploda filePath : [{current_app.config['UPLOAD_FOLDER']+ image.url}]")
        return send_file(current_app.config['UPLOAD_FOLDER'] + image.url)
    return image.url

@image_bp.get("/<int:chapter_id>/<md5>")
def md5(chapter_id,md5):
    if md5.endswith(".jpg"):
        md5 = md5[:-4]
        print(f"====md5 :{md5}=======")
    image = Image.query.filter(Image.md5==md5).first()
    if image and image.is_local == 1:
        print(f" uploda filePath : [{current_app.config['UPLOAD_FOLDER']+ image.url}]")
        return send_file(current_app.config['UPLOAD_FOLDER'] + image.url)
    return image.url