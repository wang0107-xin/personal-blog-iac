# 博客项目 · 前端（Vue 3）

前后端分离的博客系统前端。

## 技术栈
- Vue 3（组合式 API）+ Vite
- Vue Router（路由）+ Pinia（状态管理）
- Axios（请求）+ Element Plus（UI 组件库）

## 启动步骤

```bash
cd frontend
npm install
npm run dev
```

启动后访问 http://localhost:5173

> 前端通过 vite proxy 把 `/api` 请求转发到后端 http://127.0.0.1:5000，
> 所以要先启动后端，再启动前端。

## 页面
- `/login` 登录（含图形验证码）
- `/register` 注册（含图形验证码）
- `/articles` 文章列表（分页/搜索/分类）
- `/articles/:id` 文章详情
- `/write` 写文章 / 编辑文章（需登录）
- `/manage` 后台管理（文章 + 分类，需登录）

## 关键设计
- **axios 拦截器**：自动带 `Authorization: Bearer <token>`；统一处理 `{ code, msg, data }` 响应格式。
- **Pinia**：登录态存 `localStorage`，刷新不丢。
- **路由守卫**：`/write`、`/manage` 未登录自动跳 `/login`。
