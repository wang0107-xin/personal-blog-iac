# 博客项目 · 后端（Flask）

前后端分离的博客系统后端，提供 JSON API。

## 技术栈
- Flask + Flask-SQLAlchemy + Flask-Migrate
- PyJWT（认证）+ Redis（验证码 / token 失效）
- Flask-CORS（跨域）
- SQLite（开发）/ MySQL（生产）

## 启动步骤

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

# 建表 + 初始化分类数据
flask init-data

# 启动（默认端口 5000）
python app.py
```

> 需要本机有 Redis 服务（127.0.0.1:6379）。没有 Redis 会自动降级为 None（验证码走内存降级，token 失效功能不可用），应用仍可运行。

## API 一览

| 方法 | 路径 | 说明 | 是否需登录 |
|------|------|------|-----------|
| GET | /api/auth/captcha?cur_id=xxx | 获取验证码图片 | 否 |
| POST | /api/auth/register | 注册 | 否 |
| POST | /api/auth/login | 登录（返回 token） | 否 |
| POST | /api/auth/logout | 退出登录 | 是 |
| GET | /api/auth/me | 当前用户信息 | 是 |
| GET | /api/articles | 文章列表（分页/搜索/分类） | 否 |
| GET | /api/articles/{id} | 文章详情 | 否 |
| POST | /api/articles | 创建文章 | 是 |
| PUT | /api/articles/{id} | 更新文章 | 是 |
| DELETE | /api/articles/{id} | 删除文章 | 是 |
| GET | /api/articles/categories | 分类列表 | 否 |
| POST | /api/articles/categories | 新增分类 | 是 |

## 鉴权方式
登录后拿到 `token`，后续请求在请求头带上：
```
Authorization: Bearer <token>
```

## 统一响应格式
```json
{ "code": 200, "msg": "ok", "data": { } }
```
- `code`：200 成功，400 参数错误，401 未认证
