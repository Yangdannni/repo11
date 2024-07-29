import datetime
from applications.extensions import db


class Blog(db.Model):
    __tablename__ = 'blog'
    id = db.Column(db.Integer, primary_key=True, comment='博客ID')
    name = db.Column(db.String(255), comment='博客名称')
    author_id = db.Column(db.Integer, comment='博客作者ID')
    description = db.Column(db.String(255), comment='内容')
    cover_image = db.Column(db.String(255), comment='封面')
    release_date = db.Column(db.DateTime, comment='发布日期')
    is_deleted = db.Column(db.Integer, default=1, comment='是否删除：0-删除，1-正常')
    created_at = db.Column(db.DateTime, default=datetime.datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now, comment='更新时间')
    def to_json(self):
        return {
            'id': self.id,
            'name': self.name,
            'author_id': self.author_id,
            'description': self.description,
            'cover_image': self.cover_image,
            'release_date': self.release_date,
            'is_deleted': self.is_deleted,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }