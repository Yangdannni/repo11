from datetime import datetime

from flask import Blueprint, request
from flask_jwt_extended import current_user, jwt_required
from flask_sqlalchemy.pagination import Pagination

from pear_admin.common.utils.responses import JsonResponse
from pear_admin.extensions import db
from pear_admin.orms import RoleORM, UserORM

user_api = Blueprint("user", __name__)


@user_api.get("/user")
def user_list():
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("limit", default=10, type=int)
    q = db.select(UserORM)

    pages: Pagination = db.paginate(q, page=page, per_page=per_page)

    return JsonResponse().set_table(pages).set_msg("获取用户数据成功").ok()


@user_api.post("/user")
def create_user():
    data = request.get_json()
    if data["id"]:
        del data["id"]
    role = UserORM(**data)
    create_at = data["create_at"]
    if create_at:
        role.create_at = datetime.strptime(create_at, "%Y-%m-%d %H:%M:%S")
    role.password = "123456"
    role.save()
    return JsonResponse().set_msg("新增用户成功").ok()


@user_api.put("/user/<int:uid>")
def change_user(uid):
    data = request.get_json()
    del data["id"]

    user_obj = UserORM.query.get(uid)
    for key, value in data.items():
        if key == "create_at":
            value = datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
        setattr(user_obj, key, value)
    user_obj.save()
    return JsonResponse().set_msg("修改用户信息成功").ok()


@user_api.delete("/user/<int:rid>")
def del_user(rid):
    user_obj = UserORM.query.get(rid)
    user_obj.delete()
    return JsonResponse().set_msg("删除用户成功").ok()


@user_api.get("/user/user_role/<int:uid>")
def get_user_role(uid):
    user: UserORM = db.session.execute(
        db.select(UserORM).where(UserORM.id == uid)
    ).scalar()

    wn_role_list = [r.id for r in user.role_list]
    return JsonResponse().set_body(wn_role_list).set_msg("返回角色权限数据成功").ok()


@user_api.put("/user/user_role/<int:rid>")
def change_user_role(rid):
    role_ids = request.json.get("rights_ids", "")
    role_list = role_ids.split(",")

    user: UserORM = db.session.execute(
        db.select(UserORM).where(UserORM.id == rid)
    ).scalar()
    role_obj_list = db.session.execute(
        db.select(RoleORM).where(RoleORM.id.in_(role_list))
    ).all()
    user.role_list = [r[0] for r in role_obj_list]
    user.save()
    return JsonResponse().set_msg("授权成功").ok()


@user_api.get("/user/profile")
@jwt_required()
def user_profile():
    return JsonResponse().set_body(current_user.json()).set_msg("获取个人数据成功").ok()
