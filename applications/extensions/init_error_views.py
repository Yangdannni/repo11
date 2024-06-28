from flask import render_template, request
from applications.common.utils import http


def init_error_views(app):
    @app.errorhandler(403)
    def page_not_found(e):
        accept = request.headers.get('Accept', '')
        if 'application/json' in accept:
            return http.fail_api("权限不足"), 403
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def page_not_found(e):
        accept = request.headers.get('Accept', '')
        if 'application/json' in accept:
            return http.fail_api("数据不存在"), 404
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        accept = request.headers.get('Accept', '')
        if 'application/json' in accept:
            return http.fail_api("服务错误"), 500
        return render_template('errors/500.html'), 500
