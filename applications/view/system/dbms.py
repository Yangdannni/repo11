from flask import Blueprint, request, render_template, jsonify
from applications.common.utils.http import fail_api, success_api
from applications.common.utils.rights import authorize
from sqlalchemy import text
from flask_login import current_user
from applications.common.utils.validate import str_escape
from applications.extensions import db
from applications.extensions.init_limit import limiter
from sqlalchemy.exc import SQLAlchemyError

bp = Blueprint('dbms', __name__, url_prefix='/dbms')

#  数据管理
@bp.get('/')
@authorize("system:dbms:main")
def main():
    # 查询数据库表名称
    db_list = db.metadata.tables.keys()
    return render_template('/system/dbms/main.html', db_list=db_list)

@bp.route('/query', methods=['POST'])
@limiter.limit("60 per minute")
@authorize("system:dbms:main", log=True)
def query():
    data = request.get_json()
    dbName= data.get('dbName')
    # 查询数据库表名称dbName的所有字段及数据
    if dbName:
        # 验证表名是否存在
        if dbName not in db.metadata.tables.keys():
            return fail_api(msg='表名不存在')
        try:
            # 使用 text() 函数明确声明 SQL 表达式
            sql = text(f"SELECT * FROM {dbName}")
            result = db.session.execute(sql)
            db.session.commit()
            # 获取result字段名称,转为列表
            fields = result.keys() # RMKeyView(['id', 'key_name', 'value_name', 'remark', 'enable'])
            # 处理为列表
            fields = list(fields)
            # print(fields)
            # 获取查询结果
            if result.returns_rows:
                # 获取数据行数
                count = result.rowcount

                # 转换每行为字典，使用 row._asdict() 方法
                data = [dict(row._asdict()) for row in result.fetchall()]
                # print(data)
                # 返回数据和字段信息，使用 table_api 并添加 fields 字段
                return jsonify({
                    'msg': '查询成功',
                    'code': 0,
                    'data': data,
                    'count': len(data),
                    'fields': fields,
                    'success': True
                })
            
            else:
                return fail_api(msg='未找到相关数据')

        except SQLAlchemyError as e:
            error_msg = f"数据库查询失败: {str(e)}"
            # return table_result_api(msg="查询成功", fields=fields,success=False)
            return fail_api(msg=error_msg)
    else:
        return fail_api(msg='数据库名称不能为空')

# 删除单条数据
@bp.post('/remove')
@limiter.limit("30 per minute")
@authorize("system:dbms:remove", log=True)
def delete():
    id = request.form.get('id')
    dbName = request.form.get('dbName')
    
    # 验证表名是否存在
    if not dbName or dbName not in db.metadata.tables.keys():
        return fail_api(msg='表名不存在')
    
    if not id:
        return fail_api(msg='ID不能为空')
    
    # 构建 SQL 删除语句
    sql = text(f"DELETE FROM {dbName} WHERE id = :id")
    try:
        result = db.session.execute(sql, {'id': id})
        db.session.commit()
        return success_api(msg="删除成功")
    except SQLAlchemyError as e:
        db.session.rollback()
        return fail_api(msg="删除失败：" + str(e))
    
# 批量删除
@bp.post('/batchRemove')
@limiter.limit("30 per minute")
@authorize("system:dbms:remove", log=True)
def batch_remove():
    ids = request.form.getlist('ids[]')
    dbName = request.form.get('dbName')

    # 验证表名是否存在
    if not dbName or dbName not in db.metadata.tables.keys():
        return fail_api(msg='表名不存在')
    
    if not ids:
        return fail_api(msg='ID列表不能为空')

    try:
        # 使用in语句优化批量删除
        sql = text(f"DELETE FROM {dbName} WHERE id IN :ids")
        res = db.session.execute(sql, {'ids': tuple(ids)})
        db.session.commit()
        return success_api(msg="批量删除成功")
    except SQLAlchemyError as e:
        db.session.rollback()
        return fail_api(msg="删除失败：" + str(e))


# 添加参数
@bp.get('/add')
@authorize("system:dbms:add", log=True)
def add():
    dbName = request.args.get('dbname')
    
    # 验证表名是否存在
    if not dbName or dbName not in db.metadata.tables.keys():
        return fail_api(msg='表名不存在')
    
    # 获取完整列信息
    table = db.metadata.tables[dbName]
    columns_info = []
    for column in table.columns:
        if column.name == 'id':
            continue
        
        # 获取默认值
        default_value = None
        if column.default:
            # 处理SQLAlchemy的DefaultGenerator对象
            if hasattr(column.default, 'is_callable') and column.default.is_callable:
                # 对于可调用的默认值（如datetime.now），显示友好描述
                default_value = "当前时间" if "datetime" in str(column.default) or "now" in str(column.default) else "自动生成"
            elif hasattr(column.default, 'arg'):
                default_value = column.default.arg
                # 处理字符串类型的默认值，去除引号
                if isinstance(default_value, str) and (default_value.startswith("'")) and default_value.endswith("'"):
                    default_value = default_value[1:-1]
                # 检查arg是否是函数对象
                elif callable(default_value):
                    default_value = "当前时间" if "datetime" in str(default_value) or "now" in str(default_value) else "自动生成"
            # 检查是否是函数对象
            elif callable(column.default):
                # 如果是函数对象（如datetime.now），显示友好描述
                default_value = "当前时间" if "datetime" in str(column.default) or "now" in str(column.default) else "自动生成"
        
        # 获取注释
        comment = None
        if column.comment:
            # 检查 comment 是字符串还是对象
            if isinstance(column.comment, str):
                comment = column.comment
            else:
                # 如果是对象，尝试访问 text 属性
                comment = getattr(column.comment, 'text', str(column.comment))
        
        column_info = {
            'name': column.name,
            'type': str(column.type),
            'nullable': column.nullable,
            'default': default_value,
            'comment': comment
        }
        columns_info.append(column_info)
    
    return render_template('system/dbms/add.html', columns=columns_info, dbName=dbName)

#  编辑参数
@bp.get('/edit')
@limiter.limit("60 per minute")
@authorize("system:dbms:edit", log=True)
def edit():
    id = request.args.get('id')
    dbName = request.args.get('dbname')
    
    # 验证表名是否存在
    if not dbName or dbName not in db.metadata.tables.keys():
        return fail_api(msg='表名不存在')
    
    if not id:
        return fail_api(msg='ID不能为空')
    
    # 使用 text() 函数明确声明 SQL 表达式
    sql = text(f"SELECT * FROM {dbName} WHERE id = :id")
    result = db.session.execute(sql, {'id': id})

    # 转换每行为字典，使用 row._asdict() 方法
    data = [dict(row._asdict()) for row in result.fetchall()]
    
    # 获取完整列信息
    table = db.metadata.tables[dbName]
    columns_info = []
    for column in table.columns:
        
        # 获取默认值
        default_value = None
        if column.default:
            # 处理SQLAlchemy的DefaultGenerator对象
            if hasattr(column.default, 'is_callable') and column.default.is_callable:
                # 对于可调用的默认值（如datetime.now），显示友好描述
                default_value = "当前时间" if "datetime" in str(column.default) or "now" in str(column.default) else "自动生成"
            elif hasattr(column.default, 'arg'):
                default_value = column.default.arg
                # 处理字符串类型的默认值，去除引号
                if isinstance(default_value, str) and (default_value.startswith("'")) and default_value.endswith("'"):
                    default_value = default_value[1:-1]
                # 检查arg是否是函数对象
                elif callable(default_value):
                    default_value = "当前时间" if "datetime" in str(default_value) or "now" in str(default_value) else "自动生成"
            # 检查是否是函数对象
            elif callable(column.default):
                # 如果是函数对象（如datetime.now），显示友好描述
                default_value = "当前时间" if "datetime" in str(column.default) or "now" in str(column.default) else "自动生成"
        
        # 获取注释
        comment = None
        if column.comment:
            # 检查 comment 是字符串还是对象
            if isinstance(column.comment, str):
                comment = column.comment
            else:
                # 如果是对象，尝试访问 text 属性
                comment = getattr(column.comment, 'text', str(column.comment))
        
        column_info = {
            'name': column.name,
            'type': str(column.type),
            'nullable': column.nullable,
            'default': default_value,
            'comment': comment
        }
        columns_info.append(column_info)
    
    return render_template('/system/dbms/edit.html', webdata=data, columns=columns_info, dbName=dbName)

# 新增
@bp.post('/save')
@limiter.limit("30 per minute")
@authorize("system:dbms:save", log=True)
def save():
    data = request.get_json() 
    dbName= data.get('dbname')
    # print(data) # {'dbname': 'admin_setings_web', 'key_name': 'qqwq', 'value_name': 'qweqw', 'remark': 'eqw', 'enable': '1'}
    # 查询数据库表名称dbName的所有字段及数据
    if dbName:
        # 验证表名是否存在
        if dbName not in db.metadata.tables.keys():
            return fail_api(msg='表名不存在')
        try:
            # 过滤掉 'id' 和 'dbname' 字段
            fields = [key for key in data.keys() if key not in ['id', 'dbname']]
            values = [data[key] for key in fields]
            
            # 验证字段是否存在于表中
            table_columns = db.metadata.tables[dbName].columns.keys()
            for field in fields:
                if field not in table_columns:
                    return fail_api(msg=f'字段 {field} 不存在于表 {dbName} 中')

            # 构建 SQL 插入语句
            sql = text(f"INSERT INTO {dbName} ({', '.join(fields)}) VALUES ({', '.join([':'+field for field in fields])})")

            # 执行 SQL 语句
            result = db.session.execute(sql, dict(zip(fields, values)))
            db.session.commit()

            return success_api(msg="数据新增成功")
        except SQLAlchemyError as e:
            db.session.rollback()
            error_msg = f"数据新增失败: {str(e)}"
            return fail_api(msg=error_msg)
    else:
        return fail_api(msg='数据库名称不能为空')

#  更新
@bp.post('/update')
@limiter.limit("30 per minute")
@authorize("system:dbms:edit", log=True)
def update():
    data = request.get_json()
    id = data.get('id')
    dbName=data.get('dbname')
    
    # 验证表名是否存在
    if not dbName or dbName not in db.metadata.tables.keys():
        return fail_api(msg='表名不存在')
    
    if not id:
        return fail_api(msg='ID不能为空')
    
    # 验证字段是否存在于表中
    table_columns = db.metadata.tables[dbName].columns.keys()
    for key in data.keys():
        if key != 'id' and key != 'dbname' and key not in table_columns:
            return fail_api(msg=f'字段 {key} 不存在于表 {dbName} 中')
    
    # 使用 text() 函数明确声明 SQL 表达式
    sql = text(f"SELECT * FROM {dbName} WHERE id = :id")
    result = db.session.execute(sql, {'id': id}).fetchone()
    if not result:
        return fail_api(msg="未找到指定记录")  # 如果未找到记录，返回更新失败的消息

    # 这里可以进行你的更新操作
    # 动态构建更新 SQL 语句
    update_fields = []
    params = {'id': id}
    for key, value in data.items():
        if key != 'id' and key != 'dbname':  # 排除掉特定的字段，比如 id 和 dbname
            update_fields.append(f"{key} = :{key}")
            params[key] = value

    # 构建 UPDATE SQL 语句
    update_sql = text(f"UPDATE {dbName} SET {', '.join(update_fields)} WHERE id = :id")
    # 执行更新操作
    try:
        db.session.execute(update_sql, params)
        db.session.commit()  # 提交数据库事务
        return success_api(msg="更新成功")  # 返回更新成功的消息
    except SQLAlchemyError as e:
        db.session.rollback()
        error_msg = f"更新失败: {str(e)}"
        return fail_api(msg=error_msg)

# 创建表页面
@bp.get('/create')
@authorize("system:dbms:create", log=True)
def create_table():
    return render_template('system/dbms/create.html')

# 创建表
@bp.post('/create')
@limiter.limit("30 per minute")
@authorize("system:dbms:create", log=True)
def create_table_post():
    data = request.get_json()
    table_name = data.get('table_name')
    fields = data.get('fields')
    
    if not table_name:
        return fail_api(msg='表名不能为空')
    
    if not fields or len(fields) == 0:
        return fail_api(msg='字段不能为空')
    
    # 验证表名是否已存在
    if table_name in db.metadata.tables.keys():
        return fail_api(msg='表名已存在')
    
    # 构建SQL语句
    try:
        # 验证所有字段名是否重复
        field_names = [field['name'] for field in fields]
        if len(field_names) != len(set(field_names)):
            return fail_api(msg='字段名不能重复')
        
        # 验证主键是否存在且唯一
        primary_keys = [field['name'] for field in fields if field.get('primary_key')]
        if len(primary_keys) > 1:
            return fail_api(msg='只能有一个主键')
        
        # 构建字段定义
        field_definitions = []
        for field in fields:
            name = field['name']
            field_type = field['type']
            primary_key = field.get('primary_key', False)
            not_null = field.get('not_null', False)
            default = field.get('default')
            comment = field.get('comment')
            
            # 基本字段定义
            field_def = f"{name} {field_type}"
            
            # 主键
            if primary_key:
                field_def += " PRIMARY KEY"
                if field_type.lower() == 'integer':
                    field_def += " AUTO_INCREMENT"
            
            # 非空
            if not_null:
                field_def += " NOT NULL"
            
            # 默认值
            if default is not None and default != '':
                if field_type.lower() in ['varchar', 'text', 'string']:
                    field_def += f" DEFAULT '{default}'"
                else:
                    field_def += f" DEFAULT {default}"
            
            # 注释
            if comment:
                field_def += f" COMMENT '{comment}'"
            
            field_definitions.append(field_def)
        
        # 构建完整的CREATE TABLE语句
        create_sql = text(f"CREATE TABLE {table_name} ({', '.join(field_definitions)})")
        
        # 执行SQL语句
        db.session.execute(create_sql)
        db.session.commit()
        
        # 刷新metadata以获取新表
        db.metadata.reflect()
        
        return success_api(msg="表创建成功")
    except SQLAlchemyError as e:
        db.session.rollback()
        error_msg = f"表创建失败: {str(e)}"
        return fail_api(msg=error_msg)