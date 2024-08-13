from applications.extensions import ma
from marshmallow import fields


class ComicSchema(ma.Schema):
    id = fields.Integer
    name = fields.Str()
    author_id = fields.Str()
    description = fields.Str()
    cover_image = fields.Str()
    release_date = fields.DateTime()
    status = fields.Integer
    create_at = fields.DateTime()
    update_at = fields.DateTime()


class ChapterSchema(ma.Schema):
    id = fields.Integer
    comic_id = fields.Str()
    name = fields.Str()
    chapter_number = fields.Str()
    release_date = fields.DateTime()
    cover_url = fields.Str()
    create_at = fields.DateTime()
    update_at = fields.DateTime()
