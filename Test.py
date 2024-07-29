from flask import Flask, Blueprint, request, jsonify, url_for
from werkzeug.exceptions import NotFound, BadRequest

from flask import Flask, Blueprint, request, jsonify, url_for
from applications.extensions import db, init_databases
from applications.models.blog import Blog
from applications.config import TestingConfig


class BaseResource:
    def __init__(self, name, import_name, model):
        self.model = model
        self.blueprint = Blueprint(name, import_name)
        self.name = name
        self._register_routes()

    def _register_routes(self):
        self.blueprint.add_url_rule(f'/{self.name}', view_func=self.index, methods=['GET'])
        self.blueprint.add_url_rule(f'/{self.name}/<int:item_id>', view_func=self.get, methods=['GET'])
        self.blueprint.add_url_rule(f'/{self.name}', view_func=self.create, methods=['POST'])
        self.blueprint.add_url_rule(f'/{self.name}/<int:item_id>', view_func=self.update, methods=['PATCH'])
        self.blueprint.add_url_rule(f'/{self.name}/<int:item_id>', view_func=self.delete, methods=['DELETE'])

    def _get_item(self, item_id):
        return self.model.query.get_or_404(item_id)

    def index(self):
        items = self.model.query.layui_paginate()
        return jsonify([item.to_json() for item in items])

    def create(self):
        db.session.add(self.model.from_json(request.json))
        db.session.commit()
        return jsonify({"msg": "success"})

    def update(self, item_id):
        item = self._get_item(item_id)
        errors = self.validator.validate(item, request.json)

        if errors:
            return jsonify(errors), 400

        item.update_from_json(request.json)
        db.session.commit()
        return jsonify(item.to_json())

    def delete(self, item_id):
        item = self._get_item(item_id)
        db.session.delete(item)
        db.session.commit()
        return "", 204

    def get(self, item_id):
        item = self._get_item(item_id)
        return jsonify(item.to_json())

    def register(self, app):
        print(f"注册视图{self.blueprint.name}")
        app.register_blueprint(self.blueprint)


class BlogView(BaseResource):
    def __init__(self):
        super().__init__('blog', __name__, Blog)


app = Flask(__name__)
# 引入配置
app.config.from_object(TestingConfig)
init_databases(app)
if __name__ == '__main__':
    blog = BlogView()
    blog.register(app)
    app.run(debug=True)
