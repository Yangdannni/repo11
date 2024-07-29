import os
from flask import Flask
from applications.common.script import init_script
from applications.config import BaseConfig
from applications.extensions import init_plugs, logger
from applications.view import init_bps


def create_app(test_config=None):
    logger.info("开始初始化启动服务...")
    app = Flask(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    if test_config:
        app.config.from_mapping(test_config)
    else:
        # 引入配置
        app.config.from_object(BaseConfig)

    # 注册flask组件
    init_plugs(app)

    # 注册蓝图
    init_bps(app)

    # 注册命令
    init_script(app)

    return app
