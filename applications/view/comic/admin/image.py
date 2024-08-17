import datetime
import io
import os
from hashlib import md5

from flask import Blueprint, request, current_app, url_for
from applications.common.utils import upload as image_upload
from werkzeug.datastructures import FileStorage

from applications import logger
from applications.common.utils import http
from applications.common.utils.rights import authorize
from applications.extensions import db
from applications.extensions.init_upload import images
from applications.models import Image

bp = Blueprint('images', __name__, url_prefix='/images')


@bp.get("/")
def get():
    return http.success_api("images注册成功!")


@bp.post("/")
@authorize("system:image:add", log=True)
def upload():
    if 'file' in request.files:
        file = request.files['file']
        mime = request.files['file'].content_type
        if "image" not in mime.lower():
            return http.fail_api(msg="不支持的文件类型")
        image = image_upload.save_image(file, mime)
        db.session.add(image)
        db.session.commit()
        data = {
            "id": image.id,
            "org_name": image.org_name,
            "filename": image.filename,
            "url": image.url,
            "thumbnail_url": image.thumbnail_url,
            "mime": image.mime,
            "size": image.size
        }
        return http.table_api(msg="上传成功", data=data)


@bp.post("/<int:image_id>")
@authorize("system:image:edit", log=True)
def edit(image_id):
    if 'file' in request.files:
        file = request.files['file']
        mime = request.files['file'].content_type
        if "image" not in mime.lower():
            return http.fail_api(msg="不支持的文件类型")
        image = image_upload.save_image(file, mime)
        old_image = Image.query.filter_by(id=image_id).first()
        if old_image:
            count = Image.query.filter_by(id=image_id).update({
                "org_name": image.org_name,
                "filename": image.filename,
                "url": image.url,
                "thumbnail_url": image.thumbnail_url,
                "mime": image.mime,
                "size": image.size
            })
            db.session.commit()
            if count == 0:
                return http.fail_api(msg="上传失败")
        else:
            db.session.add(image)
            db.session.commit()
            if image.id is None:
                return http.fail_api(msg="上传失败")

        return http.table_api(msg="上传成功", data={
            "id": image_id,
            "org_name": image.filename,
            "filename": image.filename,
            "url": image.url,
            "thumbnail_url": image.thumbnail_url,
            "mime": image.mime,
            "size": image.size
        })


@bp.delete("/<int:image_id>")
@authorize("system:image:delete", log=True)
def delete(image_id):
    image = image_upload.delete_image_by_id(image_id)
    return http.success_api(msg="删除成功")
