
# 桥梁健康监测系统 (Bridge Health Monitoring System)

[![license-MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

本系统基于开源框架 Dvadmin（django-vue3-admin）二次开发，面向桥梁结构健康监测场景，集成实时传感器采集、预警机制、三维模型可视化（BIM）与数据大屏展示，适用于桥梁运维、监测与管理工作。

说明：项目代码部分来源于“福州大学智能建造本科优秀毕业设计”，并在此基础上进行了功能扩展与工程化改造。

关键功能：实时监测与告警、传感器与阈值管理、项目档案与资料管理、BIM 三维模型可视化、统计报表、大屏展示与权限精细化控制（基于 Dvadmin 的 RBAC）。

**技术栈（核心）**
- 前端：Vue 3 + TypeScript + Vite + Element Plus + Pinia
- 后端：Django 4 + Django REST Framework + Celery
- 数据库：MySQL 8（推荐）
- 可视化：BIMFace（轻量模型加载）、DataEase（大屏展示）

## 项目概述

本项目是在开源框架 Dvadmin（django-vue3-admin）基础上进行二次开发的桥梁健康监测管理平台，目标是通过实时数据采集、三维模型可视化与多维数据分析提升桥梁运维效率与安全性。系统采用前后端分离架构，集成 BIM 轻量化引擎与数据大屏展示能力，便于运维人员快速定位问题并决策。

## 技术架构（基于 Dvadmin）

- 框架基线：复用 Dvadmin 的权限与模块体系，基于 Vue3 + TypeScript（前端）和 Django + DRF（后端）构建。
- 前端：采用 Vue Router 管理路由，Pinia 做状态管理，Element Plus 作为 UI 组件库，使用 Fast-crud 提高 CRUD 页面开发效率。
- 三维建模：通过 BIMFace 集成轻量化模型加载与交互（漫游、剖切等），采用 viewToken 方式鉴权（需定期刷新）。
- 后端：基于 Django 与 DRF 提供标准化 API，使用 Dvadmin 内置用户/日志/权限模块进行扩展，使用 Celery 处理异步任务和告警推送。
- 权限：采用 RBAC 模型（Dvadmin），支持菜单、接口与字段级别的精细权限控制。

## 核心功能（扩展自 Dvadmin）

1. 数据管理：通过 Fast-crud 快速生成“传感器类型”“监测点信息”等管理页面，支持批量导入/导出。
2. 实时采集与预警：支持传感器入网、阈值配置与异常告警，告警规则可在后台动态配置并通过消息中心通知。
3. 可视化：集成 BIMFace 三维模型与 DataEase 大屏，使模型与监测数据联动展示。
4. 权限与审计：支持多级角色、按钮级权限和字段级显示控制，记录操作日志便于回溯。
5. 项目档案：管理项目文档、工点资料与影像，便于运维资料检索与归档。

## 部署与运行（补充说明）

环境依赖（建议）

 - Node.js >= 16.x（前端）
 - Python >= 3.9（后端）
 - MySQL >= 8.0（推荐）
 - Django 4.x

后端部署要点：

```bash
cd backend
cp conf/env.example.py conf/env.py
# 编辑 conf/env.py 填写数据库与 Redis 地址等
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations && python manage.py migrate
python manage.py init        # 初始化基础数据
python manage.py init_area   # 初始化省市区数据（可选）
python manage.py runserver 0.0.0.0:8000
```

前端启动要点：

```bash
cd web
pnpm install # 或者 yarn install
pnpm run dev
# 访问 http://localhost:8080
```

Docker 一键部署（示例）：

```bash
docker-compose up -d
# 首次初始化（容器内执行）
docker exec -ti <backend-container> bash
python manage.py makemigrations && python manage.py migrate
python manage.py init_area && python manage.py init
exit
```

## 项目结构（概览）

- `web/`：前端（Vue3）
- `backend/`：后端（Django）
- `docker_env/`：容器与部署相关配置
- `docker-compose.yml`：一键部署配置

如需更详细的部署脚本或运维文档，我可以继续补充。

## 快速开始

1. 克隆仓库

```bash
git clone https://github.com/your-username/futong-bridge-monitoring-system.git
cd futong-bridge-monitoring-system
```

2. 后端（开发模式）

```bash
cd backend
# 复制并修改配置
cp conf/env.example.py conf/env.py
# 编辑 conf/env.py 配置数据库与 Redis 等
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py init        # 初始化系统数据
python manage.py init_area   # 初始化省市区数据（可选）
python manage.py runserver 0.0.0.0:8000
```

（或使用 uvicorn：`uvicorn application.asgi:application --host 0.0.0.0 --port 8000 --workers 8`）

3. 前端（开发模式）

```bash
cd web
# 推荐使用 pnpm 或 yarn
pnpm install
pnpm run dev
# 访问 http://localhost:8080
```

4. 使用 Docker（可选）

```bash
docker-compose up -d
# 进入容器初始化（仅首次）
docker exec -ti <backend-container> bash
python manage.py makemigrations && python manage.py migrate
python manage.py init_area && python manage.py init
exit
```

默认示例账号：`superadmin` / `admin123456`

## 配置说明
- 后端配置：`backend/conf/env.py`（从 `env.example.py` 复制并填写）
- 前端配置：`web/.env.development`（调整 `VITE_API_URL` 指向后端）

## 目录概览
- `web/`：前端项目（Vue3）
- `backend/`：后端项目（Django）
- `docker_env/`：容器相关配置
- `docker-compose.yml`：一键部署

详细目录结构见仓库内各模块 README。

## 部署建议
- 生产环境建议使用 Gunicorn / Uvicorn + Nginx 进行反向代理与静态资源托管，启用 HTTPS 与安全策略。
- 数据库与缓存建议使用独立服务（MySQL、Redis）。

## 贡献与许可
欢迎提交 Issue 或 Pull Request。项目遵循 MIT 许可证，详见 `LICENSE`。

## 联系与文档
- 本仓库基于 Dvadmin 框架开发，参考资料： https://gitee.com/huge-dream/django-vue3-admin
- 如需对 README 进一步定制（添加部署样例、运维说明或企业化配置），请告诉我需要补充的部分。

---
（此 README 已针对本项目做简化与本地化梳理；代码部分来源于“福州大学智能建造本科优秀毕业设计”，如需保留原 Dvadmin 的完整介绍或演示截图，可另行合并。）


