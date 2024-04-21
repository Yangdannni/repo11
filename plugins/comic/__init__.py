import os

# 获取插件所在的目录（结尾没有分割符号）
from flask import Flask
from plugins.comic.index import bp_comic
dir_path = os.path.dirname(__file__).replace("\\", "/")
# 插件文件夹名称
folder_name = dir_path[dir_path.rfind("/") + 1:]


def event_init(app: Flask):
    """初始化完成时会调用这里"""
    app.register_blueprint(bp_comic)
