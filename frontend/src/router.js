import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/articles' },
  { path: '/login', component: () => import('./views/Login.vue') },
  { path: '/register', component: () => import('./views/Register.vue') },
  { path: '/articles', component: () => import('./views/ArticleList.vue') },
  { path: '/articles/:id', component: () => import('./views/ArticleDetail.vue') },
  { path: '/write', component: () => import('./views/ArticleEdit.vue') },
  { path: '/manage', component: () => import('./views/Manage.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})


router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if ((to.path === '/write' || to.path === '/manage') && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router
/*
前置守卫 beforeEach。每次路由跳转前触发。
判断目标页面如果是 /write 或者 /manage 这两个需要登录的页面，并且没有 token，就强制跳转到登录页；其他页面直接放行。用来做前端页面权限控制。
*/