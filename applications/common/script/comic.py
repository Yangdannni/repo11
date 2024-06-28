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
    )
]


@comic_cli.command("init")
def init_db():
    print("加载系漫画数据开始")
    db.session.add_all(powerdata)
    db.session.commit()
    print("加载系漫画数据完成")
