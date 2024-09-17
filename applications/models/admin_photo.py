import datetime
from enum import Enum

from applications.extensions import db


class Photo(db.Model):
    __tablename__ = 'admin_photo'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    href = db.Column(db.String(255))
    mime = db.Column(db.CHAR(50), nullable=False)
    size = db.Column(db.CHAR(30), nullable=False)
    create_time = db.Column(db.DateTime, default=datetime.datetime.now)


class FileGroup(db.Model):
    __tablename__ = 'file_group'
    id = db.Column(db.Integer, primary_key=True, comment='图片分组id')
    name = db.Column(db.String(255), comment='分组名称')
    parent_id = db.Column(db.Integer, comment='父级分组id')
    group_type = db.Column(db.Integer, comment='分组类型：1-图片,2-视频,3-文件')
    created_at = db.Column(db.DateTime, default=datetime.datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now,
                           comment='更新时间')
