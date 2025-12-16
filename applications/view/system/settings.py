from flask import Blueprint, render_template, request
from flask_login import login_required
import json
import os

from applications.common.utils.http import success_api, fail_api
from applications.common.utils.rights import authorize
from applications.models.admin_power import Power
from applications.extensions import db
from applications.schemas import PowerOutSchema
from applications.config import BaseConfig

# 配置文件路径
CONFIG_FILE_PATH = 'applications/config.json'

# 创建蓝图，显式指定模板文件夹
bp = Blueprint('settings', __name__, url_prefix='/settings', template_folder='templates')



# 确保配置文件目录存在
def ensure_config_file_exists():
    if not os.path.exists(CONFIG_FILE_PATH):
        # 从BaseConfig初始化配置
        initial_config = {
            'SYSTEM_NAME': BaseConfig.SYSTEM_NAME,
            'SUPERADMIN': BaseConfig.SUPERADMIN,
            'UPLOADED_PHOTOS_DEST': BaseConfig.UPLOADED_PHOTOS_DEST,
            'UPLOADED_FILES_ALLOW': BaseConfig.UPLOADED_FILES_ALLOW,
            'LOG_LEVEL': BaseConfig.LOG_LEVEL,
            'MAIL_SERVER': BaseConfig.MAIL_SERVER,
            'MAIL_USE_TLS': BaseConfig.MAIL_USE_TLS,
            'MAIL_USE_SSL': BaseConfig.MAIL_USE_SSL,
            'MAIL_PORT': BaseConfig.MAIL_PORT,
            'MAIL_USERNAME': BaseConfig.MAIL_USERNAME,
            'MAIL_PASSWORD': BaseConfig.MAIL_PASSWORD,
            'PLUGIN_ENABLE_FOLDERS': BaseConfig.PLUGIN_ENABLE_FOLDERS,
            'SECRET_KEY': BaseConfig.SECRET_KEY,
            # 新增配置项
            'SQLALCHEMY_DATABASE_URI': BaseConfig.SQLALCHEMY_DATABASE_URI,
            'PERMANENT_SESSION_LIFETIME': BaseConfig.PERMANENT_SESSION_LIFETIME.days,  # 存储天数
            'SESSION_TYPE': BaseConfig.SESSION_TYPE,
            'SESSION_PERMANENT': BaseConfig.SESSION_PERMANENT,
            'SESSION_USE_SIGNER': BaseConfig.SESSION_USE_SIGNER,
            'SYSTEM_PANEL_LINKS': BaseConfig.SYSTEM_PANEL_LINKS
        }
        # 创建配置文件
        with open(CONFIG_FILE_PATH, 'w', encoding='utf-8') as f:
            json.dump(initial_config, f, ensure_ascii=False, indent=2)

# 读取配置文件
def read_config():
    ensure_config_file_exists()
    with open(CONFIG_FILE_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

# 写入配置文件
def write_config(config_data):
    with open(CONFIG_FILE_PATH, 'w', encoding='utf-8') as f:
        json.dump(config_data, f, ensure_ascii=False, indent=2)

# 系统设置页面
@bp.get('/')
@login_required
@authorize("system:settings:main")
def main():
    # 读取配置文件
    config_data = read_config()
    
    # 处理列表类型的配置，转换为字符串方便表单显示
    if isinstance(config_data.get('UPLOADED_FILES_ALLOW'), list):
        config_data['UPLOADED_FILES_ALLOW'] = ','.join(config_data['UPLOADED_FILES_ALLOW'])
    
    if isinstance(config_data.get('PLUGIN_ENABLE_FOLDERS'), list):
        config_data['PLUGIN_ENABLE_FOLDERS'] = ','.join(config_data['PLUGIN_ENABLE_FOLDERS'])
    
    # 确保所有必要的配置项都存在
    required_configs = {
        'PERMANENT_SESSION_LIFETIME': 7,
        'SESSION_TYPE': 'filesystem',
        'SESSION_PERMANENT': False,
        'SESSION_USE_SIGNER': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///../pear.db'
    }
    
    for key, default_value in required_configs.items():
        if key not in config_data:
            config_data[key] = default_value
    
    # 使用正确的相对模板路径，不需要前导斜杠
    return render_template('system/settings/settings.html', config=config_data)


# 更新系统设置
@bp.post('/update')
@login_required
@authorize("system:settings:update")
def update():
    try:
        # 获取表单数据
        data = request.form
        
        # 读取当前配置
        current_config = read_config()
        
        # 更新配置
        for key, value in data.items():
            # 处理布尔类型的配置
            if key in ['MAIL_USE_TLS', 'MAIL_USE_SSL', 'SESSION_PERMANENT', 'SESSION_USE_SIGNER']:
                current_config[key] = value == 'on'
            # 处理整数类型的配置
            elif key in ['MAIL_PORT', 'LOG_LEVEL', 'PERMANENT_SESSION_LIFETIME']:
                current_config[key] = int(value)
            # 处理列表类型的配置
            elif key in ['UPLOADED_FILES_ALLOW', 'PLUGIN_ENABLE_FOLDERS']:
                current_config[key] = [item.strip() for item in value.split(',') if item.strip()]
            # 其他配置直接更新
            else:
                current_config[key] = value
        
        # 写入配置文件
        write_config(current_config)
        
        return success_api(msg="更新成功")
    except Exception as e:
        return fail_api(msg=f"更新失败：{str(e)}")
