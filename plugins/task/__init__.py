"""
初始化任务插件
"""
import os
from flask import Flask

# 获取插件所在的目录
dir_path = os.path.dirname(__file__).replace("\\", "/")
folder_name = dir_path[dir_path.rfind("/") + 1:]  # 插件文件夹名称


def event_begin(app: Flask):  # 在项目所有功能注册之前调用
    print(f"任务插件 - 所有功能初始化之前加载")


def event_init(app: Flask):
    """初始化完成时会调用这里"""
    print(f"任务插件 - 初始化视图")
    
    # 检查是否存在view模块
    if os.path.exists(os.path.join(dir_path, 'view.py')) or os.path.exists(os.path.join(dir_path, 'view', '__init__.py')):
        try:
            from .view import task_blueprint
            
            # 检查蓝图是否已经注册，避免重复注册
            blueprint_names = [blueprint.name for blueprint in app.blueprints.values()]
            if task_blueprint.name not in blueprint_names:
                app.register_blueprint(task_blueprint)
                print(f"任务插件 - 蓝图注册成功")
            else:
                print(f"任务插件 - 蓝图已注册，跳过重复注册")
                
        except Exception as e:
            print(f"任务插件 - 蓝图注册失败: {e}")
    else:
        print(f"任务插件 - 未找到view模块，跳过蓝图注册")


def event_finish(app: Flask):  # 在项目所有功能注册之后调用（插件已经加载完毕）
    print(f"任务插件 - 所有初始化完毕")


def event_context(app: Flask):  # Flask 初始化完成，等待第一个请求之前
    print(f"任务插件 - 第一个请求来之前加载")
