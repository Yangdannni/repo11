from flask import jsonify, request, render_template

from loguru import logger


def success_api(msg: str = "成功"):
    """ 成功响应 默认值“成功” """
    return jsonify(success=True, code=0, msg=msg)


def fail_api(msg: str = "失败"):
    """ 失败响应 默认值“失败” """
    return jsonify(success=False, msg=msg)


def table_api(msg: str = "", count=0, data=None, limit=10):
    """ 动态表格渲染响应 """
    logger.info("response:[{}]",data)
    res = {
        'msg': msg,
        'code': 0,
        'data': data,
        'count': count,
        'limit': limit,
        "success": True
    }
    return jsonify(res)


def render_or_api(template_name="", msg: str = "", count=0, limit=10, **kwargs):
    """
    根据请求头 Accept 确认返回的数据信息,默认渲染render_template
    如果是 application/json 则返回json格式数据
    """
    logger.info("response:[{}]",kwargs)
    accept = request.headers.get('Accept', '')
    if 'application/json' in accept:
        return table_api(msg=msg, count=count, limit=limit, data=kwargs)
    else:
        return render_template(template_name, **kwargs)
