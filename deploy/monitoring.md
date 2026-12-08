# 博客项目 · 监控方案（监控哪些点 + 监控命令）

> 前提：你已有 Prometheus + Loki/Promtail + Grafana + Alertmanager（沿用之前 DevOps 项目那套）。
> 本文只写「**这个博客项目要监控什么 + 怎么查**」。所有 PromQL 里的 `namespace="blog"` 按你实际命名空间改。
>
> 📦 **可 apply 的清单已补齐在 `deploy/monitoring/`**（Exporter、ServiceMonitor、告警规则、Loki、Promtail），
> 部署步骤与常见坑见 `deploy/monitoring/README.md`。本文继续作为「指标怎么查」的速查手册。

---

## 一、监控哪些点（一张表看清）

| 层面 | 监控对象 | 关键指标 | 数据来源（Exporter） |
|---|---|---|---|
| 节点 | 服务器 CPU/内存/磁盘/网络 | 使用率、可用磁盘 | Node Exporter |
| 容器 | Pod 状态/重启/资源 | CPU、内存、重启次数 | cAdvisor + kube-state-metrics |
| 应用 | 后端 HTTP 流量 | QPS、延迟、5xx 率 | Ingress-Nginx Exporter（你已有） Ingress-Nginx Exporter（你已有） |
| 应用 | 后端进程存活 | `up`（Pod 是否健康） | 容器探针 / cAdvisor |
| 应用 | 后端业务指标 | 登录/注册/文章操作、验证码失败 | 后端 `/metrics`（prometheus_flask_exporter，已加） |
| 中间件 | MySQL | 连接数、慢查询、QPS、缓冲池命中率 | MySQL Exporter（**需补**） |
| 中间件 | Redis | 内存、连接数、命中率、命令 QPS | Redis Exporter（**需补**） |
| 日志 | 容器/应用日志 | 错误、异常堆栈、关键词检索 | Loki + Promtail（你已有） |
组件	采集对象	数据来源	核心用途
cAdvisor	容器资源消耗	节点 cgroup/kubelet	容器 CPU、内存、IO 真实使用率
kube-state-metrics	K8s 对象状态 / 元数据	APIServer watch	Pod/Deployment/Node 等对象状态、副本、重启次数
Ingress-Nginx Exporter 部署 ingress-nginx 的时候开启 `--enable-metrics=true`，打开 `10254` metrics 端口。
然后写一份 `servicemonitor-ingress.yaml`，告诉 Prometheus 去拉 ingress-nginx controller 的 `/metrics`。
---

## 二、每层监控点 + 查询命令（PromQL）

### 2.1 节点（Node Exporter）

```promql
# 节点 CPU 使用率
100 - (avg(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)

# 节点可用内存（字节）
node_memory_MemAvailable_bytes

# 节点磁盘剩余（字节）
node_filesystem_avail_bytes{mountpoint="/"}
```

### 2.2 容器 / Pod（cAdvisor + kube-state-metrics）

```promql
# 本项目每个 Pod 的 CPU 使用（cores）
sum(rate(container_cpu_usage_seconds_total{namespace="blog", container!=""}[5m])) by (pod)

# 本项目每个 Pod 的内存使用（字节）
sum(container_memory_working_set_bytes{namespace="blog", container!=""}) by (pod)

# Pod 重启次数 > 0（异常重启，重点看）
kube_pod_container_status_restarts_total{namespace="blog"} > 0

# 可用副本数（<1 说明服务挂了）
kube_deployment_status_replicas_available{namespace="blog"}
```

### 2.3 后端应用（HTTP 流量，走 Ingress-Nginx，无需改代码）

```promql
# 后端 QPS
sum(rate(nginx_ingress_controller_requests{namespace="blog"}[5m]))

# 5xx 错误率
sum(rate(nginx_ingress_controller_requests{namespace="blog", status=~"5.."}[5m]))
  /
sum(rate(nginx_ingress_controller_requests{namespace="blog"}[5m]))

# P99 延迟（秒）
histogram_quantile(0.99,
  sum(rate(nginx_ingress_controller_request_duration_seconds_bucket[5m])) by (le))
```

> 版本不同，ingress-nginx 的指标名可能是 `nginx_ingress_controller_requests` 或 `nginx_ingress_controller_request_duration_seconds`，先 `curl` 一下你的 ingress 控制器的 `/metrics` 确认。

### 2.4 中间件 MySQL（MySQL Exporter）

```promql
# 存活
mysql_up

# 当前连接数
mysql_global_status_threads_connected

# 慢查询累计（关注增量）
mysql_global_status_slow_queries

# 每秒查询数 QPS
rate(mysql_global_status_queries[5m])

# 缓冲池命中率（越接近 1 越好）
mysql_global_status_innodb_buffer_pool_read_requests
  /
(mysql_global_status_innodb_buffer_pool_read_requests
 + mysql_global_status_innodb_buffer_pool_reads)
```

### 2.5 中间件 Redis（Redis Exporter）

```promql
# 存活
redis_up

# 内存占用（字节）
redis_memory_used_bytes

# 连接数
redis_connected_clients

# 缓存命中率（本项目验证码/token 都走 Redis，命中率很有意义）
redis_keyspace_hits_total
  /
(redis_keyspace_hits_total + redis_keyspace_misses_total)

# 命令 QPS
rate(redis_commands_processed_total[5m])
```

### 2.6 日志（Loki + Promtail，LogQL）

```logql
# 后端错误日志
{namespace="blog", app="backend"} |= "ERROR"

# 后端异常堆栈（排查故障最常用）
{namespace="blog", app="backend"} |= "Traceback"

# 前端 5xx
{namespace="blog", app="frontend"} |= " 500 "

# 最近 5 分钟错误出现频率
count_over_time({namespace="blog", app="backend"} |= "ERROR" [5m])
```

---

### 2.7 后端应用业务指标（prometheus_flask_exporter，已加）

后端已通过 `prometheus_flask_exporter` 暴露 `/metrics`，包含两部分：

1. **HTTP 指标**（自动采集，无需改代码）：请求量、延迟直方图
2. **业务计数器**（`api/metrics.py` 自定义）：登录 / 注册 / 文章操作 / 验证码失败

```promql
# 登录成功 / 失败次数
blog_login_total{result="success"}
blog_login_total{result="fail"}

# 注册次数
blog_register_total

# 文章操作次数（create / update / delete）
blog_article_total{action="create"}

# 文章阅读次数
blog_article_views_total

# 验证码校验失败次数（短时间激增 = 疑似被爆破）
blog_captcha_fail_total

# 后端 HTTP 请求 QPS（prometheus_flask_exporter 自动采集）
sum(rate(flask_http_request_total[5m]))

# 后端 HTTP 请求 P99 延迟
histogram_quantile(0.99,
  sum(rate(flask_http_request_duration_seconds_bucket[5m])) by (le))
```

> 接入方式见 3.5 节（ServiceMonitor 指向后端 Service 的 `/metrics`）。
> 注意：后端默认单 worker 起 gunicorn，保证 `/metrics` 数据准确；若多 worker，各进程计数器会互相覆盖，需配 `prometheus_client` 的 multiprocess 模式聚合。

---

## 三、需要补的 Exporter（命令）

> ✅ **已补**：完整清单在 `deploy/monitoring/mysql-exporter.yaml` 和 `redis-exporter.yaml`，直接 `kubectl apply` 即可。
> 下面保留原命令备查。

你已有的监控栈不含 MySQL/Redis Exporter，补两个即可。以 Prometheus Operator（kube-prometheus-stack）为例，用 ServiceMonitor 自动发现：

### 3.1 部署 MySQL Exporter

```bash
kubectl create secret generic mysql-exporter-secret -n blog \
  --from-literal=DATA_SOURCE_NAME='root:REPLACE_WITH_SECRET@(mysql:3306)/'

kubectl run mysql-exporter -n blog \
  --image=prom/mysqld-exporter:latest \
  --port=9104 \
  --env-from=secret/mysql-exporter-secret \
  --labels=app=mysql-exporter
```

### 3.2 部署 Redis Exporter

```bash
kubectl run redis-exporter -n blog \
  --image=oliver006/redis_exporter:latest \
  --port=9121 \
  --env=REDIS_ADDR=redis://redis:6379 \
  --labels=app=redis-exporter
```

### 3.3 ServiceMonitor 接入 Prometheus

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: blog-middleware
  namespace: blog
spec:
  selector:
    matchLabels:
      app: mysql-exporter
  endpoints:
    - port: "9104"
      interval: 30s
```

> 若是**裸 Prometheus**（没用 Operator），就在 `prometheus.yml` 的 `scrape_configs` 里加这两个 job，targets 写 `mysql-exporter:9104`、`redis-exporter:9121`。

### 3.4 Promtail 确认采集到本项目日志

Promtail 默认用 `kubernetes_sd` 扫所有容器日志，一般不用改。验证：

```bash
# 在 Grafana 的 Loki 数据源里查，能查到日志即说明已采集
{namespace="blog"} |= ""
```

若查不到，在 Promtail 的 `scrape_configs` 确认没有按 namespace 排除 `blog`。

---

### 3.5 后端应用 /metrics 接入（ServiceMonitor）

后端已在 `/metrics` 暴露指标，加一个 ServiceMonitor 让 Prometheus 自动抓取：

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: backend
  namespace: blog
spec:
  selector:
    matchLabels:
      app: backend
  endpoints:
    - port: http
      path: /metrics
      interval: 30s
```

> 后端 Service 已加 `app: backend` 标签、端口命名为 `http`（见 `backend-svc.yaml`）。
> 若指标抓不到，检查 Prometheus 的 `serviceMonitorNamespaceSelector` 是否允许发现 `blog` 命名空间的 ServiceMonitor。

---

## 四、告警规则建议（Alertmanager）

```yaml
# 后端/前端可用副本 < 1（服务挂了）
- alert: BlogAppDown
  expr: kube_deployment_status_replicas_available{namespace="blog"} < 1
  for: 1m
  labels: { severity: critical }

# 后端 Pod 15 分钟内重启超过 3 次（CrashLoop）
- alert: BlogBackendCrashLoop
  expr: increase(kube_pod_container_status_restarts_total{namespace="blog", pod=~"backend-.*"}[15m]) > 3
  for: 1m
  labels: { severity: warning }

# MySQL 不可达
- alert: BlogMysqlDown
  expr: mysql_up == 0
  for: 1m
  labels: { severity: critical }

# Redis 不可达
- alert: BlogRedisDown
  expr: redis_up == 0
  for: 1m
  labels: { severity: critical }

# 后端 5xx 错误率 > 5%
- alert: BlogHigh5xx
  expr: |
    sum(rate(nginx_ingress_controller_requests{namespace="blog", status=~"5.."}[5m]))
      /
    sum(rate(nginx_ingress_controller_requests{namespace="blog"}[5m])) > 0.05
  for: 5m
  labels: { severity: warning }

# 验证码失败 5 分钟激增（疑似暴力破解）
- alert: BlogCaptchaBruteForce
  expr: increase(blog_captcha_fail_total[5m]) > 50
  for: 1m
  labels: { severity: warning }
```

---

## 五、排障常用 kubectl 命令

```bash
kubectl get pods -n blog -o wide                     # 看所有 Pod 状态
kubectl logs -n blog -l app=backend --tail=50        # 后端日志
kubectl logs -n blog -l app=frontend --tail=50       # 前端 Nginx 日志
kubectl describe pod <pod名> -n blog                 # 看事件（拉镜像失败/探针失败等）
kubectl top pods -n blog                             # 资源占用（需 metrics-server）
kubectl get svc,ingress -n blog                      # 看网络入口
```

---

## 六、指标解读速查（面试会问「这些指标说明什么」）

- **`up == 0`**：目标抓取不到，服务挂了或 exporter 挂了——第一时间看这个。
- **Pod 重启次数上升**：多半是 OOM（内存超限被 kill）或启动崩溃，`describe` 看 `OOMKilled` / `CrashLoopBackOff`。
- **5xx 率升高 + P99 延迟飙升**：后端可能被打满或 DB 慢，先看 MySQL 慢查询。
- **Redis 命中率低**：验证码/token 大量失效，可能过期时间太短或 key 设计有问题。
- **MySQL 连接数持续逼近上限**：连接没释放，检查 SQLAlchemy 连接池配置。
