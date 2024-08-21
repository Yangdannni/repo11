from datetime import datetime

from flask.cli import AppGroup

from applications.extensions import db
from applications.models import Power

comic_cli = AppGroup("comic")
now_time = datetime.now()
powerdata = [
    Power(
        id=60,
        name="后台管理",
        type="0",
        code=None,
        url=None,
        open_type=None,
        parent_id=0,
        icon="layui-icon layui-icon layui-icon-template-1",
        sort=3,
        create_time=now_time,
        update_time=now_time,
        enable=1
    ),
    Power(
        id=61,
        name="漫画管理",
        type="1",
        code="admin:comic:index",
        url="admin/comics",
        open_type="_iframe",
        parent_id=60,
        icon="layui-icon layui-icon layui-icon-template",
        sort=1,
        create_time=now_time,
        update_time=now_time,
        enable=1
    ),
    Power(
        id=62,
        name="前端展示",
        type="0",
        code=None,
        url=None,
        open_type=None,
        parent_id=0,
        icon="layui-icon layui-icon-app",
        sort=4,
        create_time=now_time,
        update_time=now_time,
        enable=1
    ),
    Power(
        id=63,
        name="插件测试",
        type="1",
        code="system:plugins:index",
        url="/helloworld",
        open_type="_iframe",
        parent_id=62,
        icon="layui-icon layui-icon-spread-left",
        sort=1,
        create_time=now_time,
        update_time=now_time,
        enable=1
    ),
    Power(
        id=64,
        name="漫画新增",
        type="2",
        code="admin:comic:add",
        url=None,
        open_type=None,
        parent_id=61,
        icon="layui-icon layui-icon layui-icon-add-1",
        sort=1,
        create_time=now_time,
        update_time=now_time,
        enable=1
    ),
    Power(
        id=65,
        name="漫画首页",
        type="1",
        code="comic:index",
        url="/comics",
        open_type="_blank",
        parent_id=62,
        icon="layui-icon layui-icon layui-icon layui-icon layui-icon layui-icon-cellphone",
        sort=2,
        create_time=now_time,
        update_time=now_time,
        enable=1
    ),
    Power(
        id=66,
        name="漫画章节",
        type="2",
        code="comic:chapter:index",
        url=None,
        open_type=None,
        parent_id=65,
        icon="layui-icon layui-icon layui-icon-link",
        sort=1,
        create_time=now_time,
        update_time=now_time,
        enable=1
    ),
    Power(
        id=67,
        name="章节内容",
        type="2",
        code="comic:chapter:show",
        url=None,
        open_type=None,
        parent_id=65,
        icon="layui-icon layui-icon layui-icon-template-1",
        sort=1,
        create_time=now_time,
        update_time=now_time,
        enable=1
    ),
    Power(
        id=71,
        name="漫画首页",
        type="1",
        code="admin:comic:index",
        url="/admin/comics",
        open_type="_iframe",
        parent_id=61,
        icon="layui-icon layui-icon layui-icon-note",
        sort=0,
        create_time=now_time,
        update_time=now_time,
        enable=True
    ),
    Power(
        id=72,
        name="漫画编辑",
        type="2",
        code="admin:comic:edit",
        url=None,
        open_type=None,
        parent_id=61,
        icon="layui-icon layui-icon-edit",
        sort=3,
        create_time=now_time,
        update_time=now_time,
        enable=True
    ),
    Power(
        id=73,
        name="漫画删除",
        type="2",
        code="admin:comic:delete",
        url=None,
        open_type=None,
        parent_id=61,
        icon="layui-icon layui-icon-delete",
        sort=4,
        create_time=now_time,
        update_time=now_time,
        enable=True
    ),
    Power(
        id=74,
        name="章节管理",
        type="2",
        code="admin:chapter:index",
        url=None,
        open_type=None,
        parent_id=60,
        icon="layui-icon layui-icon layui-icon layui-icon layui-icon-component",
        sort=2,
        create_time=now_time,
        update_time=now_time,
        enable=True
    ),
    Power(
        id=75,
        name="新增章节",
        type="2",
        code="admin:chapter:add",
        url=None,
        open_type=None,
        parent_id=74,
        icon="layui-icon layui-icon layui-icon layui-icon layui-icon-add-circle",
        sort=0,
        create_time=now_time,
        update_time=now_time,
        enable=True
    ),
    Power(
        id=76,
        name="修改章节",
        type="2",
        code="admin:chapter:edit",
        url=None,
        open_type=None,
        parent_id=74,
        icon="layui-icon layui-icon-edit",
        sort=1,
        create_time=now_time,
        update_time=now_time,
        enable=True
    ),
    Power(
        id=77,
        name="删除章节",
        type="2",
        code="admin:chapter:delete",
        url=None,
        open_type=None,
        parent_id=74,
        icon="layui-icon layui-icon-delete",
        sort=3,
        create_time=now_time,
        update_time=now_time,
        enable=True
    ),
    Power(
        id=78,
        name="图片管理",
        type="2",
        code="admin:image:index",
        url="",
        open_type="",
        parent_id=60,
        icon="layui-icon layui-icon-app",
        sort=3,
        create_time=now_time,
        update_time=now_time,
        enable=1
    ),
    Power(
        id=79,
        name="新增图片",
        type="2",
        code="admin:image:add",
        url="",
        open_type="",
        parent_id=78,
        icon="layui-icon layui-icon-add-1",
        sort=2,
        create_time=now_time,
        update_time=now_time,
        enable=1
    ),
    Power(
        id=80,
        name="编辑图片",
        type="2",
        code="admin:image:edit",
        url="",
        open_type="",
        parent_id=78,
        icon="layui-icon layui-icon-edit",
        sort=3,
        create_time=now_time,
        update_time=now_time,
        enable=1
    ),
    Power(
        id=81,
        name="删除图片",
        type="2",
        code="admin:image:delete",
        url="",
        open_type="",
        parent_id=78,
        icon="layui-icon layui-icon-delete",
        sort=3,
        create_time=now_time,
        update_time=now_time,
        enable=1
    )
]


@comic_cli.command("init")
def init_db():
    print("加载系漫画数据开始")
    db.session.add_all(powerdata)
    db.session.commit()
    print("加载系漫画数据完成")
