from applications import create_app
import argparse
import sys
import os
import subprocess
import json

def check_database_initialized(app):
    """
    检查数据库是否已经初始化
    """
    try:
        from applications.extensions import db
        from sqlalchemy import inspect
        # 使用应用上下文
        with app.app_context():
            # 尝试连接数据库
            db.engine.connect()
            
            # 获取数据库表名（兼容SQLAlchemy 1.x和2.x）
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            
            # 判断是否存在admin_user表
            if 'admin_user' not in tables:
                return False
            
            return True
    except Exception as e:
        # 连接失败或表不存在，说明数据库未初始化
        print(f"📋 数据库检查信息: {e}")
        return False

def init_database():
    """
    初始化数据库
    """
    print("🗄️  初始化数据库...")
    
    try:
        # 执行flask db init
        print("\n📋 执行 flask db init...")
        result = subprocess.run(
            [sys.executable, '-m', 'flask', 'db', 'init'],
            capture_output=True,
            text=True
        )
        print(f"输出: {result.stdout}")
        if result.stderr:
            print(f"错误: {result.stderr}")
        if result.returncode != 0:
            raise subprocess.CalledProcessError(result.returncode, 'flask db init')
        print("✅ flask db init 执行成功")
        
        # 执行flask db migrate
        print("\n📋 执行 flask db migrate...")
        result = subprocess.run(
            [sys.executable, '-m', 'flask', 'db', 'migrate'],
            capture_output=True,
            text=True
        )
        print(f"输出: {result.stdout}")
        if result.stderr:
            print(f"错误: {result.stderr}")
        if result.returncode != 0:
            raise subprocess.CalledProcessError(result.returncode, 'flask db migrate')
        print("✅ flask db migrate 执行成功")
        
        # 执行flask db upgrade
        print("\n📋 执行 flask db upgrade...")
        result = subprocess.run(
            [sys.executable, '-m', 'flask', 'db', 'upgrade'],
            capture_output=True,
            text=True
        )
        print(f"输出: {result.stdout}")
        if result.stderr:
            print(f"错误: {result.stderr}")
        if result.returncode != 0:
            raise subprocess.CalledProcessError(result.returncode, 'flask db upgrade')
        print("✅ flask db upgrade 执行成功")
        
        # 执行flask admin init
        print("\n📋 执行 flask admin init...")
        result = subprocess.run(
            [sys.executable, '-m', 'flask', 'admin', 'init'],
            capture_output=True,
            text=True
        )
        print(f"输出: {result.stdout}")
        if result.stderr:
            print(f"错误: {result.stderr}")
        if result.returncode != 0:
            raise subprocess.CalledProcessError(result.returncode, 'flask admin init')
        print("✅ flask admin init 执行成功")
        
        print("\n🎉 数据库初始化完成")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ 数据库初始化失败: {e.cmd}")
        print("\n💡 建议：")
        print("1. 检查数据库配置是否正确")
        print("2. 确保数据库服务正在运行")
        print("3. 检查app.py是否存在")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 初始化过程中发生未知错误: {e}")
        sys.exit(1)

def remove_config_file():
    """
    删除配置文件
    """
    config_file = 'applications/config.json'
    if os.path.exists(config_file): # 检查配置文件是否存在，存在则删除
        try:
            os.remove(config_file)
            print(f"🗑️  已删除配置文件: {config_file}")
        except Exception as e:
            print(f"❌ 删除配置文件失败 {config_file}: {e}")
    else:
        print(f"⚠️ 配置文件不存在: {config_file}")

def remove_directory(path):
    """
    删除目录及其内容
    """
    if os.path.exists(path):
        import shutil
        try:
            shutil.rmtree(path)
            print(f"🗑️  已删除目录: {path}")
        except Exception as e:
            print(f"❌ 删除目录失败 {path}: {e}")

def remove_file(path):
    """
    删除文件
    """
    if os.path.exists(path):
        try:
            os.remove(path)
            print(f"🗑️  已删除文件: {path}")
        except Exception as e:
            print(f"❌ 删除文件失败 {path}: {e}")

def reset_application():
    """
    重置应用：删除数据库文件和生成的目录
    """
    # 确认用户是否要重置应用
    confirm = input("⚠️ 确认要重置应用吗？这将删除所有数据库文件和生成的目录。(y/n): ")
    if confirm.lower() != 'y':
        print("操作已取消")
        sys.exit(0)
    
    print("🔄 正在重置应用...")
    
    
    # 检查数据库URI是否为sqlite数据库
    # 从配置文件中获取数据库URI
    config_file = 'applications/config.json'
    def load_json_config(): # 加载JSON配置文件
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"加载JSON配置文件失败: {e}")
        return {}
    config = load_json_config() # 加载JSON配置文件

  

    SQLALCHEMY_DATABASE_URI = config.get('SQLALCHEMY_DATABASE_URI', 'sqlite:///../pear.db') # 从配置文件中获取数据库URI，默认值为sqlite数据库
    # 如果为sqlite数据库，删除数据库文件,mysql数据库不删除(提示用户手动删除)
    if 'sqlite' in SQLALCHEMY_DATABASE_URI:
        db_file = SQLALCHEMY_DATABASE_URI.split('///.')[-1] # 从数据库URI中提取数据库文件存储路径
        db_dir = os.path.dirname(db_file) # 提取数据库文件所在目录
        if db_dir and os.path.exists(db_dir): # 检查数据库文件所在目录是否存在
            remove_file(db_file) # 删除数据库文件
        else:
            print(f"⚠️ 数据库文件所在目录不存在: {db_dir}")
    else:
        print("⚠️ 非sqlite数据库，不建议删除数据库文件！请手动删除。")
    
    # 删除生成的目录
    directories = [
        'instance',
        'flask_session',
        'migrations'
    ]
    
    for directory in directories: # 删除指定目录
        remove_directory(directory)
    
    # 删除配置文件
    remove_config_file() # 删除配置文件
    
    print("✅ 应用重置完成！")
    sys.exit(0)

def main():
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='Pear Admin Flask 启动脚本')
    
    # 添加命令行参数
    parser.add_argument('--host', default='127.0.0.1', type=str, help='指定主机地址，默认 127.0.0.1')
    parser.add_argument('-p', '--port', default=5000, type=int, help='指定端口号，默认 5000')
    parser.add_argument('-d', '--debug', action='store_true', help='启用调试模式')
    parser.add_argument('--reload', action='store_true', help='启用自动重载')
    parser.add_argument('--skip-db-check', action='store_true', help='跳过数据库初始化检查')
    parser.add_argument('--reset', action='store_true', help='重置应用：删除数据库文件和生成的目录')
    
    # 解析命令行参数
    args = parser.parse_args()
    
    # 检查是否需要重置应用
    if args.reset:
        reset_application()
    
    # 输出启动信息
    print(f"🚀 Pear Admin Flask 应用启动中...")
    
    # 创建应用
    app = create_app()
    
    # 安全检查：生产环境禁用调试模式
    if not args.debug and os.environ.get('FLASK_ENV') == 'production':
        app.config['DEBUG'] = False
    else:
        app.config['DEBUG'] = args.debug
    
    # 数据库初始化检查
    if not args.skip_db_check:
        if not check_database_initialized(app):
            print("\n⚠️  检测到数据库未初始化！")
            print("\n请先执行以下命令初始化数据库：")
            print("\n1. 初始化迁移仓库：")
            print(f"   {sys.executable} -m flask db init")
            print("\n2. 生成迁移脚本：")
            print(f"   {sys.executable} -m flask db migrate")
            print("\n3. 执行迁移（创建表）：")
            print(f"   {sys.executable} -m flask db upgrade")
            print("\n4. 初始化管理员数据：")
            print(f"   {sys.executable} -m flask admin init")
            
            # 询问用户是否立即执行初始化
            while True:
                choice = input("\n是否立即执行数据库初始化？(y/n): ").strip().lower()
                if choice in ['y', 'yes']:
                    init_database()
                    break
                elif choice in ['n', 'no']:
                    print("\n请手动执行数据库初始化命令后再启动应用！")
                    sys.exit(0)
                else:
                    print("请输入 y 或 n！")
    
    # 输出启动信息
    print(f"\n📦 环境: {'开发环境' if app.config['DEBUG'] else '生产环境'}")
    print(f"🌐 访问地址: http://{args.host}:{args.port}")
    print(f"🔄 自动重载: {'已启用' if args.reload else '已禁用'}")
    print(f"\n按 Ctrl+C 停止服务器\n")
    
    try:
        # 启动应用
        app.run(
            host=args.host,
            port=args.port,
            debug=app.config['DEBUG'],
            use_reloader=args.reload
        )
    except KeyboardInterrupt:
        print(f"\n✅ 服务器已成功停止")
        sys.exit(0)
    except Exception as e:
        print(f"❌ 服务器启动失败: {str(e)}")
        print("💡 提示: 请检查端口是否被占用或主机地址是否正确")
        sys.exit(1)

if __name__ == '__main__':
    main()
