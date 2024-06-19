from applications.extensions import db
import datetime


class Generator(db.Model):
    __tablename__ = 'admin_generator'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='编号')
    table_name = db.Column(db.String(255), comment='表名')
    table_comment = db.Column(db.String(255), comment='表注释')
    table_columns = db.Column(db.Text, comment='表字段，注释来自词典')
    menu_name = db.Column(db.String(255), comment='菜单名称')
    power_code = db.Column(db.String(255), comment='权限标识')
    power_url = db.Column(db.String(255), comment='权限url')
    is_deleted = db.Column(db.Integer, default=1, comment='是否删除0-删除1-正常')
    created_at = db.Column(db.DateTime, default=datetime.datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now, comment='更新时间')

    def __repr__(self):
        return '<Generator %r>' % self.table_name

    def to_json(self):
        return {
            'id': self.id,
            'table_name': self.table_name,
            'table_comment': self.table_comment,
            'table_columns': self.table_columns,
            'power_code': self.power_code,
            'power_url': self.power_url,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
