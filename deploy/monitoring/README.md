# 博客项目 · 监控部署清单

目录里每个文件的用途：

| 文件 | 作用 | 依赖 |
|---|---|---|
| `mysql-exporter.yaml` | MySQL Exporter（Secret + Deployment + Service） | 无 |
| `redis-exporter.yaml` | Redis Exporter（Deployment + Service） | 无 |
| `servicemonitor-backend.yaml` | 让 Prometheus 抓后端 `/metrics` | **kube-prometheus-stack** |
| `servicemonitor-middleware.yaml` | 让 Prometheus 抓 MySQL/Redis Exporter | **kube-prometheus-stack** |
| `prometheusrule-blog.yaml` | 6 条告警规则 | **kube-prometheus-stack** |
| `loki.yaml` | Loki 日志后端（ConfigMap + 两个 Service + StatefulSet） | 无 |
| `promtail.yaml` | Promtail 日志采集（RBAC + ConfigMap + DaemonSet） | Loki |

> 还有一份更细的「监控什么 + 怎么查」文档：`../monitoring.md`（PromQL / LogQL / 排查命令）。

---

## 一、先装监控栈本体（Helm，不手写）

Prometheus / Grafana / Alertmanager 三件套用社区标准 chart 装，**不要手写 YAML**——CRD、RBAC、StatefulSet 一大堆，Helm 一行搞定。

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

GRAFANA_ADMIN_PASSWORD="$(openssl rand -hex 24)"

helm install kube-prometheus-stack prometheus-community/kube-prometheus-stack \
  -n monitoring --create-namespace \
  --set-string "grafana.adminPassword=${GRAFANA_ADMIN_PASSWORD}"
```

**装完必须先确认一件事**：chart 默认只认「带 release 标签」的 ServiceMonitor / PrometheusRule
（`serviceMonitorSelectorNilUsesHelmValues: true`）。查一下真实值：

```bash
kubectl get prometheus -n monitoring -o jsonpath='{.items[0].spec.serviceMonitorSelector}'
kubectl get prometheus -n monitoring -o jsonpath='{.items[0].spec.ruleSelector}'
```

- 如果输出 `{"matchLabels":{"release":"kube-prometheus-stack"}}` → 本目录文件里的 `release: kube-prometheus-stack` 标签**正好匹配，不用改**。
- 如果 release 名不是这个（比如你装的时候叫 `prometheus`）→ 把三个文件里的 `release:` 值改成对应的。

访问 Grafana（端口转发）：

```bash
kubectl port-forward -n monitoring svc/kube-prometheus-stack-grafana 3000:80
# 浏览器 http://localhost:3000，账号 admin，密码使用上一步生成的变量
```

---

## 二、apply 本项目清单

```bash
# 全量（顺序无所谓，都是声明式资源）
kubectl apply -f deploy/monitoring/
```

或按层单独来：

```bash
kubectl apply -f deploy/monitoring/mysql-exporter.yaml
kubectl apply -f deploy/monitoring/redis-exporter.yaml
kubectl apply -f deploy/monitoring/servicemonitor-backend.yaml
kubectl apply -f deploy/monitoring/servicemonitor-middleware.yaml
kubectl apply -f deploy/monitoring/prometheusrule-blog.yaml
kubectl apply -f deploy/monitoring/loki.yaml
kubectl apply -f deploy/monitoring/promtail.yaml
```

---

## 五、面试一句话（这套清单的讲解稿）

> 监控分了**三层**：集群层（Node Exporter + cAdvisor + kube-state-metrics，随 kube-prometheus-stack 一起来）、中间件层（我补了 MySQL/Redis Exporter）、应用层（后端集成 `prometheus_flask_exporter` 暴露 `/metrics`，还自定义了登录/注册/验证码失败等**业务 Counter**）。
> 采集上 Prometheus 是 **pull 模型 + ServiceMonitor 做服务发现**，不用手改配置；日志走 **Loki + Promtail**，只索引标签不索引正文，成本低；告警规则写在 **PrometheusRule** 里，由 **Alertmanager** 做去重分组路由。
> 这套下来，故障时我能从「Grafana 上 5xx 曲线涨了」→「Prometheus 看哪个接口、什么指标异常」→「Loki 查同一时间段的 Traceback」直接定位，不用上服务器翻日志。
