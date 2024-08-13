import datetime
import io
import os
from hashlib import md5

from flask import Blueprint, request, current_app, url_for
from PIL import Image as PILImage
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
@authorize("system:file:add", log=True)
def upload():
    if 'file' in request.files:
        image = request.files['file']
        mime = request.files['file'].content_type
        data = upload_image(image, mime)
        return http.table_api(msg="上传成功", data=data)


def upload_image(image, mime):
    hash_md5 = md5()
    # 从图像文件中读取数据并更新 MD5 哈希
    while True:
        chunk = image.stream.read(1892)
        if not chunk:
            break
        hash_md5.update(chunk)
    md5_str = hash_md5.hexdigest()
    folder = datetime.datetime.now().strftime('%Y/%m/%d')
    name = md5_str + '.' + mime.split('/')[-1]
    image.seek(0)
    filename = images.save(image, folder=folder, name=name)
    # 生成缩略图
    thumbnail_img, thumbnail_name = generator_thumbnail(image, 200, 300, name)
    thumbnail_file = FileStorage(
        stream=thumbnail_img,
        filename=thumbnail_name,
        name=thumbnail_name,
        content_type='image/webp'
    )
    thumbnail_url = images.save(thumbnail_file,folder=folder, name=thumbnail_name)
    base_path = '/_uploads/images/'
    file_url =  base_path+filename
    thumbnail_url = base_path+thumbnail_url
    size = os.path.getsize(images.config.destination + '/' + filename)

    photo = Image(org_name =image.filename,
                  filename=filename,
                  md5=md5_str,
                  url=file_url,
                  thumbnail_url=thumbnail_url,
                  is_local=1,
                  mime=mime,
                  size=size)
    db.session.add(photo)
    db.session.commit()
    data = {
        "id": photo.id,
        "md5": md5_str,
        "org_name": image.filename,
        "filename": name,
        "url": file_url,
        "thumbnail_url": thumbnail_url,
        "mime": mime,
        "size": size
    }
    return data


def generator_thumbnail(image, width, height, name):
    image.seek(0)
    # 生成缩略图
    with PILImage.open(image) as img:
        # 设置缩略图的最大尺寸
        max_size = (width, height)
        # 生成缩略图
        img.thumbnail(max_size, PILImage.LANCZOS)
        # 构建缩略图文件名
        thumbnail_name = f'{name}_thumbnail.webp'
        # 保存缩略图
        # 创建 BytesIO 对象
        thumbnail_stream = io.BytesIO()
        # 保存缩略图到 BytesIO 对象
        img.save(thumbnail_stream, format='webp')
        thumbnail_stream.seek(0)
        return thumbnail_stream, thumbnail_name
