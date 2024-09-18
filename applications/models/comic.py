import datetime
from applications.extensions import db


class Comic(db.Model):
    __tablename__ = 'comic'
    id = db.Column(db.Integer, primary_key=True, comment='漫画ID')
    name = db.Column(db.String(255), comment='漫画名称')
    author_id = db.Column(db.Integer, comment='漫画作者ID')
    description = db.Column(db.String(255), comment='描述')
    cover_image = db.Column(db.String(255), comment='封面')
    release_date = db.Column(db.DateTime, comment='发布日期')
    status = db.Column(db.Integer, default=0, comment='状态：0-连载中，1-已完结')
    is_deleted = db.Column(db.Integer, default=1, comment='是否删除：0-删除，1-正常')
    created_at = db.Column(db.DateTime, default=datetime.datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now,
                           comment='更新时间')


class Chapter(db.Model):
    __tablename__ = 'chapter'
    id = db.Column(db.Integer, primary_key=True, comment='章节id')
    comic_id = db.Column(db.Integer, comment='漫画ID')
    name = db.Column(db.String(255), comment='章节名称')
    chapter_number = db.Column(db.Integer, comment='章节编号')
    release_date = db.Column(db.DateTime, comment='发布日期')
    cover_url = db.Column(db.String(255), comment='章节封面')
    image_urls = db.Column(db.JSON, comment='章节图片')
    created_at = db.Column(db.DateTime, default=datetime.datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now,
                           comment='更新时间')


class ChapterImage(db.Model):
    __tablename__ = 'chapter_image'
    id = db.Column(db.Integer, primary_key=True, comment='章节图片id')
    comic_id = db.Column(db.Integer, comment='漫画id')
    chapter_id = db.Column(db.Integer, comment='章节id')
    image_id = db.Column(db.Integer, comment='图片id')
    order_id = db.Column(db.Integer, comment='排序')


class Image(db.Model):
    __tablename__ = 'image'
    id = db.Column(db.Integer, primary_key=True, comment='图片id')
    md5 = db.Column(db.String(32), comment='图片md5')
    mime = db.Column(db.String(32), comment='图片类型')
    size = db.Column(db.Integer, comment='大小')
    url = db.Column(db.String(255), comment='图片URL')
    thumbnail_url = db.Column(db.String(255), comment='缩略图URL')
    filename = db.Column(db.String(255), comment='图片文件名')
    org_name = db.Column(db.String(255), comment='源图片文件名')
    is_local = db.Column(db.Integer, default=1, comment="是否本地资源 0-否 1-是")
    group_id = db.Column(db.Integer, default=1,comment='分组ID')
    is_deleted = db.Column(db.Integer, default=1, comment='是否删除：0-删除，1-正常')
    created_at = db.Column(db.DateTime, default=datetime.datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now,
                           comment='更新时间')

    def to_json(self):
        return {
            'id': self.id,
            'md5': self.md5,
            'mime': self.mime,
            'size': self.size,
            'url': self.url,
            'thumbnail_url': self.thumbnail_url,
            'filename': self.filename,
            'org_name': self.org_name,
            'is_local': self.is_local
        }
