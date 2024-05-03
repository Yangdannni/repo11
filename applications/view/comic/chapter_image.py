from flask import Blueprint, current_app, url_for, send_file, render_template

from flask import Blueprint, current_app, url_for, send_file
from applications.common import logger
from applications.models.comic import Image, ChapterImage

image_bp = Blueprint('images', __name__, url_prefix="/images")


@image_bp.get("/<int:image_id>")
def index(image_id):
    image = Image.query.get(image_id)
    if image and image.is_local == 1:
        logger.info(f" uploda filePath : [{current_app.config['UPLOAD_FOLDER']+ image.url}]")
        return send_file(current_app.config['UPLOAD_FOLDER'] + image.url)
    return image.url


@image_bp.get("/<int:chapter_id>/<image_name>")
def md5(chapter_id, image_name):
    logger.info("get Image chapter_id : {}, file md5 : {}",chapter_id,image_name)
    if image_name.endswith(".jpg"):
        _md5 = image_name[:-4]
    else:
        default = url_for('static', filename="default.webp")
        return default

    # count = ChapterImage.query.filter(ChapterImage.chapter_id == chapter_id).count()
    # logger.warning("count: {}", count)
    # if count == 0:
    #     return render_template("errors/404.html")

    image = Image.query.filter(Image.md5 == _md5).first()
    if image and image.is_local == 1:
        logger.info(f" image url : [{current_app.config['UPLOAD_FOLDER'] + image.url}]")
        return send_file(current_app.config['UPLOAD_FOLDER'] + image.url)
    return image.url if image else None
