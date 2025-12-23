"""
初始化任务插件
"""
import os
import datetime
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
    
    # 初始化菜单
    try:
        # 创建应用上下文
        with app.app_context():
            from applications.models import Power
            from applications.extensions import db
            
            # 检查计划任务菜单是否已存在
            task_menu = Power.query.filter_by(name='计划任务').first()
            if not task_menu:
                # 创建计划任务菜单（顶级权限，parent_id=0）
                task_menu = Power(
                    name='计划任务',
                    type='1',  # 1表示菜单
                    code='system:task:main',
                    url='/task',
                    open_type='_iframe',
                    parent_id=0,  # 顶级权限
                    icon='layui-icon layui-icon-time',
                    sort=10,
                    create_time=datetime.datetime.now(),
                    enable=1
                )
                db.session.add(task_menu)
                db.session.flush()  # 获取task_menu的id
                
                # 创建计划任务的子权限
                task_sub_powers = [
                    Power(
                        name='添加任务',
                        type='2',  # 2表示按钮
                        code='system:task:add',
                        url=None,
                        open_type=None,
                        parent_id=task_menu.id,
                        icon=None,
                        sort=1,
                        create_time=datetime.datetime.now(),
                        enable=1
                    ),
                    Power(
                        name='编辑任务',
                        type='2',  # 2表示按钮
                        code='system:task:edit',
                        url=None,
                        open_type=None,
                        parent_id=task_menu.id,
                        icon=None,
                        sort=2,
                        create_time=datetime.datetime.now(),
                        enable=1
                    ),
                    Power(
                        name='删除任务',
                        type='2',  # 2表示按钮
                        code='system:task:remove',
                        url=None,
                        open_type=None,
                        parent_id=task_menu.id,
                        icon=None,
                        sort=3,
                        create_time=datetime.datetime.now(),
                        enable=1
                    )
                ]
                
                # 添加子权限
                for power in task_sub_powers:
                    db.session.add(power)
                
                db.session.commit()
                print(f"任务插件 - 计划任务菜单及其子权限添加成功")
            else:
                print(f"任务插件 - 计划任务菜单已存在，跳过添加")
                # 确保菜单是启用状态
                if task_menu.enable != 1:
                    task_menu.enable = 1
                    db.session.commit()
                    print(f"任务插件 - 计划任务菜单已启用")
    except Exception as e:
        print(f"任务插件 - 菜单添加失败: {e}")


def event_finish(app: Flask):  # 在项目所有功能注册之后调用（插件已经加载完毕）
    print(f"任务插件 - 所有初始化完毕")


def event_context(app: Flask):  # Flask 初始化完成，等待第一个请求之前
    print(f"任务插件 - 第一个请求来之前加载")
