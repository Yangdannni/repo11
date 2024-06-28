import inspect
import logging
from logging.handlers import RotatingFileHandler

import coloredlogs
from flask import Flask
from loguru import logger  # 导入日志库

logger = logger


class LoguruHandler(logging.Handler):
    def emit(self, record):
        level = logger.level(record.levelname).name
        frame, depth = inspect.currentframe(), 0
        while frame and (depth == 0 or frame.f_code.co_filename == logging.__file__):
            frame = frame.f_back
            depth += 1
        logger.opt(depth=depth, exception=record.exc_info).log(level, record.getMessage())


def init_logging(app: Flask):
    app.config.setdefault('LOG_LEVEL', 'ERROR')
    app.config.setdefault('LOG_PATH', "logs/log.log")
    app.config.setdefault('LOG_MAX_BYTES', "10 MB")
    app.config.setdefault('LOG_FORMATTER',
                          '{time:YYYY-MM-DD HH:mm:ss.SSS} | {process} | {thread} | {level} | {name}:{function}:{line} '
                          '- {message}')
    """配置日志"""
    logger.add(
        sink=app.config.get('LOG_PATH'),
        level=app.config.get('LOG_LEVEL'),
        format=app.config.get('LOG_FORMATTER'),
        enqueue=True,
        rotation=app.config.get('LOG_MAX_BYTES'),
        retention="4 months",
        encoding="utf-8",
        backtrace=True,
        diagnose=True,
        compression="zip",
        # serialize=True,
    )

    # logger_name_list = [name for name in logging.root.manager.loggerDict]
    # # logger_name_list = [name for name in logging.root.manager.loggerDict if '.' not in name]
    # # print(logger_name_list)
    # for logger_name in logger_name_list:
    #     logging.getLogger(logger_name).setLevel(10)
    #     logging.getLogger(logger_name).handlers = []
    #     if '.' not in logger_name:
    #         logging.getLogger(logger_name).addHandler(LoguruHandler())
    # 设置日志级别和处理器
    # logger.remove()  # 清除默认处理器
    # logger.add(LoguruHandler())
    # app.logger.addHandler(LoguruHandler())
    logging.root.addHandler(LoguruHandler())
    logger.info("--- Loguru is configured.")
    app.logger.info("-- app.logger.info logging...")


def setup_log(app: Flask):
    app.config.setdefault('LOG_LEVEL', logging.ERROR)
    app.config.setdefault('LOG_PATH', "logs/log.log")
    app.config.setdefault('LOG_MAX_BYTES', 1024 * 1024 * 100)
    app.config.setdefault('LOG_BACKUP_COUNT', 10)
    app.config.setdefault('LOG_FORMATTER', '%(levelname)s %(filename)s:%(lineno)d %(message)s')
    """配置日志"""

    # 设置日志的记录等级
    logging.basicConfig(level=app.config['LOG_LEVEL'])  # 调试debug级
    logging.getLogger().setLevel(app.config['LOG_LEVEL'])
    # 创建日志记录器，指明日志保存的路径、每个日志文件的最大大小、保存的日志文件个数上限
    file_log_handler = RotatingFileHandler(
        app.config['LOG_PATH'],
        maxBytes=app.config['LOG_MAX_BYTES'],
        backupCount=app.config['LOG_BACKUP_COUNT'])
    # 创建日志记录的格式 日志等级 输入日志信息的文件名 行数 日志信息
    formatter = logging.Formatter(app.config['LOG_FORMATTER'])
    # 为刚创建的日志记录器设置日志记录格式
    file_log_handler.setFormatter(formatter)
    # 为全局的日志工具对象（flask app使用的）添加日志记录器
    logging.getLogger().addHandler(file_log_handler)
    logger1 = logging.getLogger()
    coloredlogs.install(level='DEBUG', logger=logger1)
