"""
任务插件视图模块
"""
from flask import Blueprint, render_template, request, jsonify
import os
import inspect
import importlib
import sys
from applications.common.utils.http import table_api, fail_api, success_api
from applications.common.utils.rights import authorize
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.date import DateTrigger
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore

# 初始化全局调度器
_scheduler = None

# 任务模块引用
_tasks = None


def get_scheduler():
    """
    获取调度器实例，配置任务持久化存储
    """
    global _scheduler
    if _scheduler is None:
        # 获取插件目录路径
        plugin_dir = os.path.dirname(__file__)
        
        # 创建SQLite数据库文件路径
        db_path = os.path.join(plugin_dir, 'jobs.sqlite')
        
        # 配置任务持久化存储
        jobstores = {
            'default': SQLAlchemyJobStore(url=f'sqlite:///{db_path}')
        }
        # mysql 数据库连接字符串
        # jobstores = {
        #     'default': SQLAlchemyJobStore(url='mysql+pymysql://root:123456@localhost:3306/apscheduler')
        # }

        # 初始化调度器
        _scheduler = BackgroundScheduler(jobstores=jobstores)
        _scheduler.start()
    return _scheduler


def reload_tasks():
    """
    重新加载tasks模块
    """
    global _tasks
    module_name = 'plugins.task.tasks.task_methods'
    if module_name in sys.modules:
        del sys.modules[module_name]
    _tasks = importlib.import_module(module_name)
    return _tasks


def job_to_dict(job):
    """
    将任务转换为字典格式
    """
    return {
        'id': job.id,
        'name': job.name,
        'func': f"{job.func.__module__}:{job.func.__name__}",
        'next_run_time': str(job.next_run_time) if job.next_run_time else None,
        'trigger': str(job.trigger),
        'args': job.args,
        'kwargs': job.kwargs,
        'status': 'running' if job.next_run_time else 'paused'
    }


def get_task_functions():
    """
    扫描tasks目录，获取所有可执行的任务函数
    """
    task_functions = []
    
    # 获取tasks目录路径
    tasks_dir = os.path.join(os.path.dirname(__file__), 'tasks')
    
    # 检查tasks目录是否存在
    if not os.path.exists(tasks_dir):
        return task_functions
    
    # 遍历tasks目录下的所有Python文件
    for file_name in os.listdir(tasks_dir):
        if file_name.endswith('.py') and not file_name.startswith('__'):
            # 导入模块
            module_name = f'plugins.task.tasks.{file_name[:-3]}'
            try:
                module = importlib.import_module(module_name)
                # 遍历模块中的所有函数
                for name, obj in inspect.getmembers(module, inspect.isfunction):
                    # 只添加用户定义的函数，排除内置函数和从其他模块导入的函数
                    if obj.__module__ == module_name:
                        task_functions.append(name)
            except Exception as e:
                print(f"扫描任务函数出错: {e}")
    
    return task_functions


def task_lists():
    """
    获取任务函数列表，兼容旧版接口
    """
    return get_task_functions()

# 创建蓝图
task_blueprint = Blueprint('task', __name__, 
                           template_folder='templates',
                           static_folder='static',
                           url_prefix='/task')


@task_blueprint.get('/')
@authorize('system:task:main', log=True)
def main():
    """任务管理主页"""
    return render_template('main.html')


@task_blueprint.get('/data')
@authorize('system:task:main', log=True)
def get_task():
    """获取任务数据"""
    scheduler = get_scheduler()
    jobs = scheduler.get_jobs()
    jobs_list = [job_to_dict(job) for job in jobs]
    return table_api(data=jobs_list, count=len(jobs_list))


@task_blueprint.get('/query')
@authorize('system:task:main', log=True)
def query():
    """查询任务"""
    selectname = request.args.get('selectname')
    scheduler = get_scheduler()
    jobs = scheduler.get_jobs()
    jobs_list = [job_to_dict(job) for job in jobs]
    
    # 模糊查找jobs_list中id、name包含selectname的元素
    if selectname:
        jobs_list = [job for job in jobs_list if selectname.lower() in job['id'].lower() or selectname.lower() in job['name'].lower()]
    
    # 返回api
    return table_api(data=jobs_list, count=len(jobs_list))


@task_blueprint.get('/add')
@authorize('system:task:add', log=True)
def add():
    """添加任务页面"""
    return render_template('add.html', task_list=task_lists())


@task_blueprint.post('/save')
@authorize('system:task:add', log=True)
def save():
    """保存任务"""
    data = request.json
    _id = data.get("id") # 任务id
    name = data.get("name") # 任务名称
    type = data.get("type") # 任务类型
    functions = data.get("functions") # 任务函数
    datetime = data.get("datetime") # 触发时间
    interval = data.get("interval") # 间隔时间
    cron = data.get("cron") # cron表达式

    # 扫描所有任务模块，查找指定的函数
    tasks_dir = os.path.join(os.path.dirname(__file__), 'tasks')
    func_module = None
    
    for file_name in os.listdir(tasks_dir):
        if file_name.endswith('.py') and not file_name.startswith('__'):
            module_name = f'plugins.task.tasks.{file_name[:-3]}'
            try:
                # 重新加载模块，确保获取最新的函数
                if module_name in sys.modules:
                    del sys.modules[module_name]
                module = importlib.import_module(module_name)
                
                # 检查模块中是否存在指定的函数
                if hasattr(module, functions):
                    func_module = module_name
                    break
            except Exception as e:
                print(f"检查任务函数出错: {e}")
    
    # Validate function existence
    if func_module is None:
        return fail_api(msg="任务函数不存在或任务模块未加载")
    
    # 使用字符串形式的函数路径，确保可以被序列化
    func_path = f"{func_module}:{functions}"
    
    # Define job parameters
    job_params = {
        'func': func_path,
        'id': _id,
        'name': name,
        'args': (_id, name),
        'replace_existing': True
    }

    if type == 'date':
        # Use DateTrigger for date type tasks
        job_params.update({
            'trigger': DateTrigger(run_date=datetime),
            'value': datetime
        })
        
    elif type == 'interval':
        if not interval:
            return fail_api(msg="缺少间隔时间参数")
        # IntervalTrigger expects numerical values for the interval
        try:
            interval_seconds = int(interval)
        except ValueError:
            return fail_api(msg="间隔时间格式错误")
        job_params.update({
            'trigger': IntervalTrigger(seconds=interval_seconds)
        })
    elif type == 'cron':
        if not cron:
            return fail_api(msg="缺少 Cron 表达式参数")
        try:
            # 这里可以添加对 cron 表达式格式的 validation
            job_params.update({
                'trigger': CronTrigger.from_crontab(cron)
            })
        except ValueError as e:
            return fail_api(msg=f"Cron 表达式错误: {str(e)}")
    else:
        return fail_api(msg="不支持的触发器类型")

    # Get scheduler instance
    scheduler = get_scheduler()
    # Add job to the scheduler
    scheduler.add_job(**job_params)
    return success_api()


@task_blueprint.get('/edit/<string:_id>')
@authorize('system:task:edit', log=True)
def edit(_id=""):
    """编辑任务页面"""
    scheduler = get_scheduler()
    job = scheduler.get_job(str(_id))
    if not job:
        return fail_api(msg="任务不存在")
    
    job_dict = job_to_dict(job)
    functions = job_dict['func'].split(':')[1]
    job_dict['functions'] = functions

    return render_template('edit.html', task_list=task_lists(), job=job_dict)


@task_blueprint.put('/update')
@authorize('system:task:edit', log=True)
def update():
    """更新任务"""
    data = request.json
    _id = data.get("id")
    name = data.get("name")
    type = data.get("type")
    functions = data.get("functions")
    datetime = data.get("datetime")
    interval = data.get("interval")
    cron = data.get("cron")

    # 扫描所有任务模块，查找指定的函数
    tasks_dir = os.path.join(os.path.dirname(__file__), 'tasks')
    func_module = None
    
    for file_name in os.listdir(tasks_dir):
        if file_name.endswith('.py') and not file_name.startswith('__'):
            module_name = f'plugins.task.tasks.{file_name[:-3]}'
            try:
                # 重新加载模块，确保获取最新的函数
                if module_name in sys.modules:
                    del sys.modules[module_name]
                module = importlib.import_module(module_name)
                
                # 检查模块中是否存在指定的函数
                if hasattr(module, functions):
                    func_module = module_name
                    break
            except Exception as e:
                print(f"检查任务函数出错: {e}")
    
    # Validate function existence
    if func_module is None:
        return fail_api(msg="任务函数不存在或任务模块未加载")
    
    # 使用字符串形式的函数路径，确保可以被序列化
    func_path = f"{func_module}:{functions}"
    
    # Define job parameters
    job_params = {
        'func': func_path,
        'id': _id,
        'name': name,
        'args': (_id, name),
        'replace_existing': True
    }

    if type == 'date':
        # Use DateTrigger for date type tasks
        job_params.update({
            'trigger': DateTrigger(run_date=datetime),
            'value': datetime
        })
        
    elif type == 'interval':
        if not interval:
            return fail_api(msg="缺少间隔时间参数")
        # IntervalTrigger expects numerical values for the interval
        try:
            interval_seconds = int(interval)
        except ValueError:
            return fail_api(msg="间隔时间格式错误")
        job_params.update({
            'trigger': IntervalTrigger(seconds=interval_seconds)
        })
    elif type == 'cron':
        if not cron:
            return fail_api(msg="缺少 Cron 表达式参数")
        try:
            # 这里可以添加对 cron 表达式格式的 validation
            job_params.update({
                'trigger': CronTrigger.from_crontab(cron)
            })
        except ValueError as e:
            return fail_api(msg=f"Cron 表达式错误: {str(e)}")
    else:
        return fail_api(msg="不支持的触发器类型")

    # Get scheduler instance
    scheduler = get_scheduler()
    # Add job to the scheduler
    scheduler.add_job(**job_params)
    return success_api()


@task_blueprint.put('/enable')
@authorize('system:task:edit', log=True)
def enable():
    """启用任务"""
    _id = request.json.get('id')
    if _id:
        scheduler = get_scheduler()
        scheduler.resume_job(str(_id))
        return success_api(msg="启动成功")
    return fail_api(msg="数据错误")


@task_blueprint.put('/disable')
@authorize('system:task:edit', log=True)
def disable():
    """禁用任务"""
    _id = request.json.get('id')
    if _id:
        scheduler = get_scheduler()
        scheduler.pause_job(str(_id))
        return success_api(msg="暂停成功")
    return fail_api(msg="数据错误")


@task_blueprint.delete('/remove/<string:_id>')
@authorize('system:task:remove', log=True)
def remove_job(_id):
    """删除任务"""
    scheduler = get_scheduler()
    scheduler.remove_job(str(_id))
    return success_api(msg="删除成功")


@task_blueprint.delete('/uninstall')
@authorize('system:task:remove', log=True)
def uninstall():
    """卸载插件"""
    try:
        global _scheduler
        
        # 1. 停止并清理调度器
        if _scheduler:
            _scheduler.shutdown(wait=True)
            _scheduler = None
        
        # 2. 从权限管理系统中删除计划任务菜单
        try:
            from applications.models import Power
            from applications.extensions import db
            
            # 查找计划任务菜单
            task_menu = Power.query.filter_by(name='计划任务').first()
            if task_menu:
                # 删除相关的子权限（如果有）
                sub_powers = Power.query.filter_by(parent_id=task_menu.id).all()
                for power in sub_powers:
                    db.session.delete(power)
                
                # 删除计划任务菜单
                db.session.delete(task_menu)
                db.session.commit()
        except Exception as e:
            print(f"删除菜单时出错: {e}")
            # 继续执行卸载流程，不中断
        
        return success_api(msg="插件卸载成功")
    except Exception as e:
        print(f"卸载插件时出错: {e}")
        return fail_api(msg="插件卸载失败")
