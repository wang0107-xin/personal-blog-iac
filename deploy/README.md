# Kubernetes 部署说明

## 不再使用

- MetalLB：目标环境是阿里云 VPC，不再需要给裸金属集群分配 VIP。
- Ingress：个人临时环境直接使用端口转发。
- Harbor 固定地址：镜像地址由 Kustomize 覆盖为 GHCR 或 ACR。
- 仓库内明文 Secret：Secret 在创建临时环境时生成。

## 创建 Secret

```bash
kubectl create namespace blog

mysql_password="$(openssl rand -hex 24)"
jwt_secret="$(openssl rand -hex 32)"

kubectl -n blog create secret generic blog-secrets \
  --from-literal=SECRET_KEY="${jwt_secret}" \
  --from-literal=MYSQL_ROOT_PASSWORD="${mysql_password}" \
  --from-literal=DATABASE_URL="mysql+pymysql://root:${mysql_password}@mysql:3306/blog?charset=utf8mb4" \
  --from-literal=MYSQL_EXPORTER_DSN="root:${mysql_password}@(mysql:3306)/"
```

不要把生成的 Secret 提交到 Git。

## 渲染并部署

CI 会更新 `kustomization.yaml` 中的后端和前端镜像。

```bash
kubectl apply -k deploy
kubectl -n blog rollout status deployment/backend --timeout=300s
kubectl -n blog rollout status deployment/frontend --timeout=300s
```

## 访问

```bash
kubectl -n blog port-forward service/frontend 18080:8080
```

浏览器访问 `http://127.0.0.1:18080`。

## 监控

监控清单在 `monitoring/`。Prometheus、Grafana 和 Alertmanager 本体由
`kube-prometheus-stack` Helm Chart 安装，应用专属的 ServiceMonitor 和
PrometheusRule 由本目录管理。
