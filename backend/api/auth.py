import re

from flask import Blueprint, request, current_app, make_response

from . import db, redis_store
from .models import User
from .utils import success, error, HttpCode, generate_token, login_required
from .captcha import generate_captcha
from .metrics import login_total, register_total, captcha_fail_total

auth_bp = Blueprint('auth', __name__)


def _get_captcha(captcha_id):
    """取验证码答案：优先 Redis，Redis 挂了走内存降级"""
    if redis_store:
        return redis_store.get(f'img_code:{captcha_id}')
    return current_app.config.setdefault('_CAPTCHA', {}).get(captcha_id)


def _set_captcha(captcha_id, text):
    if redis_store:
        redis_store.set(f'img_code:{captcha_id}', text,
                        current_app.config['IMAGE_CODE_REDIS_EXPIRES'])
    else:
        current_app.config.setdefault('_CAPTCHA', {})[captcha_id] = text


def _check_captcha(captcha_id, captcha_code):
    """校验验证码，返回 (是否通过, 错误响应)"""
    real_code = _get_captcha(captcha_id)
    if not real_code:
        return False, error(HttpCode.params_error, '验证码不存在或已过期')
    if captcha_code.lower() != real_code.lower():
        captcha_fail_total.inc()
        return False, error(HttpCode.params_error, '验证码错误')
    return True, None


@auth_bp.route('/captcha', methods=['GET'])
def captcha():
    """获取图形验证码：GET /api/auth/captcha?cur_id=xxx"""
    cur_id = request.args.get('cur_id', '')
    text, img_data = generate_captcha()
    _set_captcha(cur_id, text)
    resp = make_response(img_data)
    resp.headers['Content-Type'] = 'image/jpeg'
    return resp


@auth_bp.route('/register', methods=['POST'])
def register():
    """注册：POST /api/auth/register"""
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    password = data.get('password', '')
    captcha_id = data.get('captcha_id', '')
    captcha_code = data.get('captcha_code', '')

    if not all([username, password, captcha_id, captcha_code]):
        return error(HttpCode.params_error, '参数不完整')

    # 用户名格式校验：3-20 位字母数字下划线
    if not re.match(r'^[a-zA-Z0-9_]{3,20}$', username):
        return error(HttpCode.params_error, '用户名需为 3-20 位字母数字下划线')

    # 校验验证码
    ok, resp = _check_captcha(captcha_id, captcha_code)
    if not ok:
        return resp

    # 用户名查重
    if User.query.filter_by(username=username).first():
        register_total.labels(result='fail').inc()
        return error(HttpCode.params_error, '用户名已存在')

    user = User(username=username, password=password, nickname=username)
    db.session.add(user)
    db.session.commit()
    register_total.labels(result='success').inc()
    return success('注册成功', data={'user_id': user.id})


@auth_bp.route('/login', methods=['POST'])
def login():
    """登录：POST /api/auth/login"""
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    password = data.get('password', '')
    captcha_id = data.get('captcha_id', '')
    captcha_code = data.get('captcha_code', '')

    if not all([username, password, captcha_id, captcha_code]):
        return error(HttpCode.params_error, '参数不完整')

    # 校验验证码
    ok, resp = _check_captcha(captcha_id, captcha_code)
    if not ok:
        return resp

    # 校验用户名密码
    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        login_total.labels(result='fail').inc()
        return error(HttpCode.params_error, '用户名或密码错误')

    # 签发 token 并存 Redis
    token = generate_token(user.id)
    if redis_store:
        redis_store.set(f'jwt_token:{user.id}', token,
                        current_app.config['JWT_TOKEN_REDIS_EXPIRES'])

    login_total.labels(result='success').inc()
    return success('登录成功', data={'token': token, 'user': user.to_dict()})


@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """退出登录：删 Redis 里的 token，实现踢下线"""
    if redis_store:
        redis_store.delete(f'jwt_token:{request.user_id}')
    return success('退出成功')


@auth_bp.route('/me', methods=['GET'])
@login_required
def me():
    """获取当前登录用户信息"""
    user = db.session.get(User, request.user_id)
    if not user:
        return error(HttpCode.auth_error, '用户不存在')
    return success(data=user.to_dict())
