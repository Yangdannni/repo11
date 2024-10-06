import io
import os
import datetime

from flask import current_app
from sqlalchemy import desc
from werkzeug.datastructures import FileStorage

from applications.extensions import db
from applications.extensions.init_upload import photos, images
from applications.models import Photo, Image
from applications.schemas import PhotoOutSchema
from applications.common.curd import model_to_dicts


def get_photo(page, limit):
    photo = Photo.query.order_by(desc(Photo.create_time)).paginate(page=page, per_page=limit, error_out=False)
    count = Photo.query.count()
    data = model_to_dicts(schema=PhotoOutSchema, data=photo.items)
    return data, count


def upload_one(photo, mime):
    filename = photos.save(photo)
    file_url = '/_uploads/photos/' + filename
    # file_url = photos.url(filename)
    upload_url = current_app.config.get("UPLOADED_PHOTOS_DEST")
    size = os.path.getsize(upload_url + '/' + filename)
    photo = Photo(name=filename, href=file_url, mime=mime, size=size)
    db.session.add(photo)
    db.session.commit()
    return file_url


def delete_photo_by_id(_id):
    photo_name = Photo.query.filter_by(id=_id).first().name
    photo = Photo.query.filter_by(id=_id).delete()
    db.session.commit()
    upload_url = current_app.config.get("UPLOADED_PHOTOS_DEST")
    os.remove(upload_url + '/' + photo_name)
    return photo


def save_image(file, mime) -> Image:
    import hashlib
    hash_md5 = hashlib.md5()
    # 从图像文件中读取数据并更新 MD5 哈希
    while True:
        chunk = file.stream.read(1892)
        if not chunk:
            break
        hash_md5.update(chunk)
    md5_str = hash_md5.hexdigest()
    folder = datetime.datetime.now().strftime('%Y/%m/%d')
    name = md5_str + '.' + mime.split('/')[-1]
    file.seek(0)
    filename = images.save(file, folder=folder, name=name)
    # 生成缩略图
    thumbnail_img, thumbnail_name = generator_thumbnail(file, 200, 300, name)
    thumbnail_file = FileStorage(
        stream=thumbnail_img,
        filename=thumbnail_name,
        name=thumbnail_name,
        content_type='image/webp'
    )
    thumbnail_url = images.save(thumbnail_file, folder=folder, name=thumbnail_name)
    base_path = '/_uploads/images/'
    file_url = base_path + filename
    thumbnail_url = base_path + thumbnail_url
    size = os.path.getsize(images.config.destination + '/' + filename)

    image = Image(org_name=file.filename,
                  filename=filename,
                  md5=md5_str,
                  url=file_url,
                  thumbnail_url=thumbnail_url,
                  is_local=1,
                  mime=mime,
                  size=size)
    return image


def generator_thumbnail(image, width, height, name):
    from PIL import Image as PILImage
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


def delete_image_by_id(_id):
    filename = Image.query.filter_by(id=_id).first().filename
    image = Image.query.filter_by(id=_id).delete()
    db.session.commit()
    upload_url = current_app.config.get("UPLOADED_IMAGES_DEST")
    try:
        os.remove(upload_url + '/' + filename)
    except FileNotFoundError:
        pass
    return image
