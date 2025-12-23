import os
import re
import sys
import time
import psutil
import platform

from datetime import datetime

from flask import Blueprint, render_template

from applications.common.utils.http import table_api, success_api
from applications.common.utils.rights import authorize
from applications.common.utils.cache import cache_auto_internal


bp = Blueprint('adminMonitor', __name__, url_prefix='/monitor')


def get_disk_partitions_list():
    disk_partitions_list = []
    # 获取当前操作系统
    current_os = platform.system()
    
    # 判断是否在容器中
    if not os.path.exists('/.dockerenv'):
        if current_os == 'Windows':
            # Windows系统：使用WMIC命令获取磁盘信息
            try:
                import subprocess
                # 使用wmic命令获取磁盘信息
                cmd = ['wmic', 'logicaldisk', 'where', 'drivetype=3', 'get', 'caption,filesystem,size,freespace', '/format:csv']
                result = subprocess.run(cmd, capture_output=True, text=True, check=True)
                output = result.stdout.strip()
                
                # 解析CSV输出
                lines = output.split('\n')
                # 跳过表头和空行
                for line in lines[2:]:
                    line = line.strip()
                    if not line:
                        continue
                    
                    # 分割CSV字段
                    parts = line.split(',')
                    if len(parts) >= 4:
                        caption = parts[1].strip()
                        filesystem = parts[2].strip() if len(parts) > 2 else ''
                        # 注意WMIC命令返回的顺序是：Caption, FileSystem, FreeSpace, Size
                        freespace_str = parts[3].strip() if len(parts) > 3 else '0'
                        size_str = parts[4].strip() if len(parts) > 4 else '0'
                        
                        # 转换为数值
                        try:
                            size = int(size_str) if size_str else 0
                            freespace = int(freespace_str) if freespace_str else 0
                            used = size - freespace if size > 0 else 0
                            percent = (used / size * 100) if size > 0 else 0
                            
                            disk_partitions_dict = {
                                'device': caption,
                                'fstype': filesystem,
                                'total': size,
                                'used': used,
                                'free': freespace,
                                'percent': round(percent, 2)
                            }
                            disk_partitions_list.append(disk_partitions_dict)
                        except ValueError:
                            continue
            except Exception:
                # 如果WMIC命令失败，返回空列表
                pass
        else:
            # Linux系统：正常使用psutil
            disk_partitions = psutil.disk_partitions()
            for i in disk_partitions:
                try:
                    a = psutil.disk_usage(i.mountpoint)
                    disk_partitions_dict = {
                        'device': i.device,
                        'fstype': i.fstype,
                        'total': a.total,
                        'used': a.used,
                        'free': a.free,
                        'percent': a.percent
                    }
                    disk_partitions_list.append(disk_partitions_dict)
                except Exception:
                    continue
    else:
        try:
            usage = psutil.disk_usage('/')
            disk_partitions_list.append({
                'device': '/',  # 设备名称（根文件系统）
                'fstype': psutil.disk_partitions()[0].fstype,  # 文件系统类型
                'total': usage.total,  # 总容量（字节）
                'used': usage.used,  # 已用空间（字节）
                'free': usage.free,  # 可用空间（字节）
                'percent': usage.percent  # 使用百分比
            })
        except Exception:
            pass

    return disk_partitions_list

def get_basic_info():
    # 主机名称
    hostname = platform.node()
    # 系统版本
    system_version = platform.platform()
    # Python 版本
    python_version = platform.python_version()

    # 开机时间
    boot_time = datetime.fromtimestamp(psutil.boot_time()).replace(microsecond=0)
    up_time = datetime.now().replace(microsecond=0) - boot_time
    up_time_list = re.split(r':', str(up_time))
    up_time_format = "{} 小时 {} 分钟 {} 秒".format(up_time_list[0], up_time_list[1], up_time_list[2])
    up_time_format = up_time_format.replace("days,", "天")

    return {
        'hostname': hostname,
        'system_version': system_version,
        'python_version': python_version,
        'boot_time': boot_time,
        'up_time_format': up_time_format
    }

# 系统监控
@bp.get('/')
@authorize("system:monitor:main")
def main():


    # 当前时间
    time_now = time.strftime('%H:%M:%S ', time.localtime(time.time()))
    return render_template(
        'system/monitor.html',
        time_now=time_now,
        **get_basic_info()
    )


# 图表 api
@bp.get('/polling')
@authorize("system:monitor:main")
def ajax_polling():
    # 获取 CPU 核心数
    cpu_count = cache_auto_internal('cpu_count', lambda: psutil.cpu_count(), expired=999999999)

    # 获取 CPU 使用率
    cpus_percent = cache_auto_internal('cpus_percent',
                                       lambda: psutil.cpu_percent(interval=1, percpu=False),
                                       expired=5)

    # 每个 CPU 的使用率
    cpu_percent_per_core = cache_auto_internal('cpu_percent_per_core',
                                               lambda: list(enumerate(psutil.cpu_percent(interval=1, percpu=True))),
                                               expired=5)

    # 获取空闲率、等待率
    cpu_times_percent = cache_auto_internal('cpu_times_percent',
                                            lambda: psutil.cpu_times_percent(interval=1, percpu=False),
                                            expired=5)

    # 内存信息
    memory_information = cache_auto_internal('memory_information',
                                             psutil.virtual_memory,
                                             expired=5)

    # 硬盘信息
    disk_partitions_list = cache_auto_internal('disk_partitions_list',
                                               get_disk_partitions_list,
                                               expired=5)

    # 系统信息
    basic_info = cache_auto_internal('basic_info',
                                     get_basic_info,
                                     expired=5)

    memory_usage = memory_information.percent
    memory_used = memory_information.used
    memory_total = memory_information.total
    memory_free = memory_information.free

    cpu_idle_percent = cpu_times_percent.idle
    if hasattr(cpu_times_percent, 'iowait'):
        cpu_wait_percent = cpu_times_percent.iowait
    else:
        cpu_wait_percent = "-"

    return table_api(msg="请求成功",
                     count=0,
                     data={
                         'cpu_count': cpu_count,
                         'cpus_percent': cpus_percent,
                         'cpu_idle_percent': cpu_idle_percent,
                         'cpu_wait_percent': cpu_wait_percent,
                         'cpu_percent_per_core': cpu_percent_per_core,
                         'memory_used': memory_used,
                         'memory_total': memory_total,
                         'memory_free': memory_free,
                         'memory_usage': memory_usage,
                         'disk_partitions_list': disk_partitions_list,
                         'time_now': time.strftime('%H:%M:%S', time.localtime(time.time())),
                         'basic_info': basic_info
                     })


# 关闭程序
@bp.get('/kill')
@authorize("system:monitor:main")
def kill():
    date_now = time.strftime('%Y-%m-%d', time.localtime(time.time())) # 当前日期
    result_msg = "【{}】关闭命令已执行，进程将在后台终止".format(date_now)
    
    try:
        # 先获取当前进程信息，为后续操作做准备
        current_process = psutil.Process(os.getpid())
        current_pid = current_process.pid
        
        # 获取当前进程的命令行，用于识别相关进程
        current_cmd = current_process.cmdline()
        
        # 先返回成功响应，再在后台尝试关闭进程
        response = success_api(msg=result_msg)
        
        # 启动一个新的线程来执行进程关闭操作，这样不会阻塞响应返回
        def terminate_processes():
            try:
                # 1. 对于多进程环境，先尝试关闭所有相关进程
                if len(current_cmd) > 0:
                    for proc in psutil.process_iter(['pid', 'cmdline', 'name']):
                        try:
                            # 排除自身进程，稍后单独处理
                            if proc.info['pid'] == current_pid:
                                continue
                            
                            # 检查进程是否与当前进程相关
                            if (proc.info['cmdline'] and any(cmd in proc.info['cmdline'] for cmd in current_cmd)) or \
                               (proc.info['name'] and proc.info['name'] in ['python', 'python.exe', 'gunicorn', 'uwsgi']):
                                # 发送终止信号
                                proc.terminate()
                        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                            continue
                
                # 2. 等待一段时间，让其他进程有机会终止
                time.sleep(1)
                
                # 3. 最后尝试终止当前进程
                # 根据不同操作系统使用不同的终止方式
                current_os = platform.system()
                if current_os == 'Windows':
                    # Windows系统使用taskkill命令
                    import subprocess
                    subprocess.run(['taskkill', '/F', '/PID', str(current_pid)], capture_output=True, text=True)
                else:
                    # Linux系统使用传统方式
                    current_process.terminate()
                    # 等待进程终止
                    current_process.wait(timeout=3)
            except Exception as e:
                pass
        
        # 导入线程模块
        import threading
        # 启动后台线程执行关闭操作
        thread = threading.Thread(target=terminate_processes)
        thread.daemon = True
        thread.start()
        
        # 返回响应
        return response
        
    except Exception as e:
        result_msg = f"关闭进程失败：{str(e)}"
    
    return success_api(msg=result_msg)
