"""Prometheus 业务指标定义。

配合 prometheus_flask_exporter 使用：
- HTTP 请求量 / 延迟由 prometheus_flask_exporter 自动采集（见 api/__init__.py）
- 这里定义业务自定义计数器，全部落在默认 registry，统一由 /metrics 暴露
"""
from prometheus_client import Counter

# 认证指标（result 标签区分成功 / 失败）
login_total = Counter(
    'blog_login_total', '登录次数', ['result']
)
register_total = Counter(
    'blog_register_total', '注册次数', ['result']
)
captcha_fail_total = Counter(
    'blog_captcha_fail_total', '验证码校验失败次数'
)

# 文章指标
article_total = Counter(
    'blog_article_total', '文章操作次数', ['action']  # create / update / delete
)
article_views_total = Counter(
    'blog_article_views_total', '文章阅读次数'
)
