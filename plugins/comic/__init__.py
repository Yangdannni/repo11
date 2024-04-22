import os
# 获取插件所在的目录（结尾没有分割符号）
from flask import Flask, render_template_string, url_for
from plugins.comic.index import bp_comic


dir_path = os.path.dirname(__file__).replace("\\", "/")
# 插件文件夹名称
folder_name = dir_path[dir_path.rfind("/") + 1:]


def event_init(app: Flask):
    """初始化完成时会调用这里"""
    # app.register_blueprint(bp_comic)
    # 定义新视图函数
    def new_index():
        # 规避 render_template 的做法
        with open(dir_path + "/templates/index.html", "r", encoding='utf-8') as f:
            return render_template_string(f.read())
    # Index.index 是主页的视图函数对应的名称，原视图函数位于 applications/view/index/index.py
    del app.view_functions['index.comic_index']  # 释放原视图函数
    app.view_functions['index.comic_index'] = new_index  # 替换原视图函数
