# 个人博客 IaC 与 GitOps 平台

该仓库由原有博客项目迁移而来，保留可复用的 Flask、Vue、Dockerfile、
Kubernetes 分层和监控规则，移除针对旧 Jenkins、本地 Harbor、MetalLB 和
固定内网 VIP 的强依赖。

## 当前流程

```text
Windows git push / PR
  -> GitHub Actions
     -> Secret 扫描
     -> 后端测试
     -> 前端构建
     -> Kubernetes 清单校验
     -> 镜像构建与 Trivy 扫描
     -> Syft SBOM
     -> Cosign 签名
  -> 合并 main
     -> 推送 GHCR
     -> 更新 deploy/kustomization.yaml
     -> Argo CD 同步临时环境
```

普通 CI 不创建云资源。真实阿里云环境由独立的按需部署流程创建和销毁，
具体约束见根目录 `个人项目企业级按需流水线规划.md`。

## 目录

```text
backend/                 Flask API、测试、容器镜像
frontend/                Vue 3 前端和容器镜像
deploy/                  应用、中间件、策略和 Smoke Job
deploy/monitoring/       项目专属 ServiceMonitor 和告警规则
platform/kyverno/        准入策略
platform/argocd/         Argo CD Application
platform/monitoring/     kube-prometheus-stack 临时环境参数
scripts/                 GitOps 更新和冒烟测试脚本
```

## 本地开发

后端：

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pytest
python app.py
```

前端：

```powershell
cd frontend
npm ci
npm run dev
```

前端要求 Node.js 22 或更高版本。

## 部署前必须修改

- 将 `platform/argocd/application.yaml` 中的 `repoURL` 改为你的 GitHub 仓库。
- 在 GitHub 仓库中开启 `main` 分支保护，并要求 `ci` 全部通过。
- 使用 `deploy/README.md` 中的命令创建 Secret，不要把明文 Secret 提交到 Git。
- 由临时环境流程安装 Argo CD、Kyverno 和监控组件。

## 保留的旧资料

`面试准备.md` 和 `面试准备-完整版.md` 是旧平台的学习笔记，包含 MetalLB、
Harbor 和固定环境等内容。它们可以作为知识资料保留，但不代表当前部署流程。
