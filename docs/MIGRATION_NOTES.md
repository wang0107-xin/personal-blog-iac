# 旧项目迁移记录

## 迁移结论

旧目录是博客应用仓库，没有发现 Jenkinsfile、可复用的后端测试文件或历史
`.git` 元数据。迁移时保留应用本身和仍然适合 Kubernetes 的声明式资源，
其余只适用于旧本地集群的配置已经删除或改为当前阿里云临时环境方案。

## 保留并继续使用

- Flask JSON API。
- Vue 3 前端。
- 前后端 Dockerfile。
- MySQL 和 Redis StatefulSet。
- 后端 Prometheus 业务指标。
- MySQL 和 Redis Exporter。
- ServiceMonitor。
- PrometheusRule。
- Loki 和 Promtail 清单，作为可选能力保留。
- 旧面试资料，保留作历史学习记录。

## 已修改

- 后端的生产配置不再提供硬编码 JWT Secret 或数据库密码。
- 增加 `/healthz` 和 `/readyz`。
- 后端镜像改为非 root 用户。
- 数据库初始化从应用启动命令移到一次性 PreSync Job。
- 前端改为非 root Nginx，监听 8080。
- 前端直接代理 `/api`，个人临时环境不再依赖 Ingress。
- Deployment 增加探针、资源限制、安全上下文和 PDB。
- 增加默认拒绝 Ingress 的 NetworkPolicy。
- 增加 Kyverno 准入策略。
- 增加 GitHub Actions CI。
- 增加镜像构建、Trivy、Syft、Cosign 和 GHCR 推送。
- 增加自动更新 Kustomize 镜像版本。
- 增加 Argo CD Application 模板。
- 增加轻量 kube-prometheus-stack values。

## 已删除

- 后端明文 Secret 清单。
- 固定 `harbor.example.com` 镜像引用。
- MetalLB 和固定局域网 VIP 配置。
- 依赖固定域名的旧 Ingress。
- Python 虚拟环境。
- 前端 `node_modules`。
- IDE 配置和 Python 缓存。
- 旧 SQLite 运行数据库。

## 当前验证结果

- Ruff 致命错误检查通过。
- 后端 Pytest：5 个测试通过。
- 前端生产构建通过。
- 27 个 YAML 文件、45 个文档解析通过。
- GitHub Actions `actionlint` 检查通过。

由于本机没有 Docker、kubectl、Helm 和阿里云凭证，尚未在本机执行：

- Docker 镜像实际构建。
- Kubernetes Schema 严格校验。
- Argo CD 同步。
- Prometheus SQL 或告警触发。
- 阿里云 Terraform Apply。

这些步骤应在 GitHub Actions 和按需临时环境中验证。

## 接 GitHub 前需要配置

1. 将 `platform/argocd/application.yaml` 中的 `repoURL` 改为真实仓库。
2. 为 GitHub 仓库配置 `main` 分支保护。
3. 确认 GHCR 包允许目标集群拉取。
4. 在 GitHub Repository Secret 中配置阿里云临时凭证、OSS Backend 和
   必要的 SSH 公钥。
5. 将课程前四天中已有的 Terraform、Ansible 和 Packer 产物接入本项目。

当前仓库已经有应用 CI 和 GitOps 清单，但临时云环境的创建、TTL 和销毁
Workflow 需要在 Terraform 和 Ansible 代码接入后完成。
