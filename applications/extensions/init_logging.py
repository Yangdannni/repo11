from flask import Flask
from applications.common import logger


def init_logging(app: Flask):
    app.config.setdefault('LOG_LEVEL', 'ERROR')
    app.config.setdefault('LOG_PATH', "logs/log.log")
    app.config.setdefault('LOG_MAX_BYTES', "100 MB")
    app.config.setdefault('LOG_FORMATTER', '{time:YYYY-MM-DD HH:mm:ss.SSS}| {process} | {thread} | {level} | {name}:{function}:{line} - {message}')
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
    logger.success("{}", {'code': 200, 'msg': '初始化日志成功'})

