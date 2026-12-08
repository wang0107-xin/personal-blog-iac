import time
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import jsonify, request, current_app

from . import redis_store


class HttpCode:
    """成功 参数不对  凭证   服务端"""
    ok = 200
    params_error = 400
    auth_error = 401
    server_error = 500


def success(msg='ok', data=None):
    """成功响应"""
    return jsonify({'code': HttpCode.ok, 'msg': msg, 'data': data or {}})


def error(code, msg, data=None):
    """失败响应"""
    return jsonify({'code': code, 'msg': msg, 'data': data or {}})


# ---------------- JWT ----------------


def generate_token(user_id):
    """签发 JWT"""
    # 必须用 UTC：PyJWT 校验 iat/exp 时按 UTC 比对，
    # 用 datetime.now()（本地时间）会导致 iat 被判定为「尚未生效」
    now = datetime.now(timezone.utc)
    payload = {
        'exp': now + timedelta(days=1),  # 1 天后过期
        'iat': now,                      # 签发时间
        'data': {'user_id': user_id},
    }
    return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')


def decode_token(token):
    """解析 JWT，返回 dict（成功带 code=200 和 payload）"""
    try:
        payload = jwt.decode(
            token, current_app.config['SECRET_KEY'], algorithms=['HS256']
        )
        return {'code': HttpCode.ok, 'payload': payload}
    except jwt.ExpiredSignatureError:
        return {'code': HttpCode.auth_error, 'msg': 'token 已过期'}
    except jwt.InvalidTokenError:
        return {'code': HttpCode.auth_error, 'msg': '无效的 token'}


# ---------------- 鉴权装饰器 ----------------


def login_required(f):
    """鉴权：解析 Authorization 头 + Redis 校验 token"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get('Authorization', None)
        if not auth_header or not auth_header.startswith('Bearer '):
            return error(HttpCode.auth_error, '请先登录')

        token = auth_header.split(' ')[1]
        result = decode_token(token)
        if result['code'] != HttpCode.ok:
            return error(result['code'], result.get('msg', '认证失败'))

        user_id = result['payload']['data']['user_id']

        # Redis 校验：实现「主动失效」和「单点登录」
        if redis_store:
            redis_token = redis_store.get(f'jwt_token:{user_id}')
            if not redis_token or redis_token != token:
                return error(HttpCode.auth_error, '登录已失效，请重新登录')

        # 把 user_id 挂到 request 上，供视图函数使用
        request.user_id = user_id
        return f(*args, **kwargs)

    return wrapper
