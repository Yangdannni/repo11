from applications.extensions import ma
from marshmallow import fields


class PhotoOutSchema(ma.Schema):
    id = fields.Integer()
    name = fields.Str()
    href = fields.Str()
    mime = fields.Str()
    size = fields.Str()
    ext = fields.Str()
    create_time = fields.DateTime()


class FileGroupOutSchema(ma.Schema):
    id = fields.Integer()
    parentId = fields.Integer(attribute="parent_id")
    name = fields.Str()
    groupType = fields.Method('group_type_dict')

    def group_type_dict(self, obj):
        type_dict = {
            1: '图片',
            2: '视频',
            3: '文件'
        }
        return {
            'value': obj.group_type,
            'desc': type_dict[obj.group_type],
            'dict': type_dict
        }
