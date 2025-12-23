import logging
import json
import os
from datetime import timedelta

# 配置文件路径
CONFIG_FILE_PATH = 'applications/config.json'

# 读取JSON配置文件
def load_json_config():
    try:
        if os.path.exists(CONFIG_FILE_PATH):
            with open(CONFIG_FILE_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"加载JSON配置文件失败: {e}")
    return {}


class BaseConfig:
    # 超级管理员账号
    SUPERADMIN = 'admin'

    # 系统名称
    SYSTEM_NAME = 'Pear Admin'

    # 主题面板的链接列表配置
    SYSTEM_PANEL_LINKS = [
        {
            "icon": "layui-icon layui-icon-auz",
            "title": "官方网站",
            "href": "http://www.pearadmin.com"
        },
        {
            "icon": "layui-icon layui-icon-auz",
            "title": "开发文档",
            "href": "http://www.pearadmin.com"
        },
        {
            "icon": "layui-icon layui-icon-auz",
            "title": "开源地址",
            "href": "https://gitee.com/Jmysy/Pear-Admin-Layui"
        }
    ]

    # 上传图片目标文件夹
    UPLOADED_PHOTOS_DEST = 'static/upload'
    UPLOADED_FILES_ALLOW = ['gif', 'jpg', 'jpeg', 'png', 'webp']
    UPLOADS_AUTOSERVE = True

    # JSON 配置
    JSON_AS_ASCII = False

    # 数据库的配置信息
    # 数据库URI，默认使用SQLite数据库，文件路径为项目根目录下的pear.db
    # 默认地址：SQLALCHEMY_DATABASE_URI = 'sqlite:///../pear.db'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///../pear.db'
    # MySQL链接
    # SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://username:password@localhost:3306/pear_admin?charset=utf8mb4'

    # 默认日志等级
    LOG_LEVEL = logging.WARN

    # 发信设置
    MAIL_SERVER = 'smtp.qq.com'
    MAIL_USE_TLS = False
    MAIL_USE_SSL = True
    MAIL_PORT = 465
    MAIL_USERNAME = '123@qq.com'
    MAIL_PASSWORD = 'XXXXX'  # 生成的授权码
    MAIL_DEFAULT_SENDER = MAIL_USERNAME

    # 插件配置，填写插件的文件名名称，默认不启用插件。
    PLUGIN_ENABLE_FOLDERS = []

    # Session 设置
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    SESSION_TYPE = "filesystem"  # 默认使用文件系统来保存会话
    SESSION_PERMANENT = False  # 会话是否持久化
    SESSION_USE_SIGNER = True  # 是否对发送到浏览器上 session 的 cookie 值进行加密

    SECRET_KEY = "pear-system-flask"
    
    # 从JSON配置文件加载配置，并覆盖默认配置
    def __init__(self):
        json_config = load_json_config()
        for key, value in json_config.items():
            if hasattr(self, key):
                # 特殊处理PERMANENT_SESSION_LIFETIME，转换为timedelta对象
                if key == 'PERMANENT_SESSION_LIFETIME':
                    setattr(self, key, timedelta(days=value))
                else:
                    setattr(self, key, value)

# 实例化BaseConfig，这样其他地方导入时就能使用更新后的配置
BaseConfig = BaseConfig()
