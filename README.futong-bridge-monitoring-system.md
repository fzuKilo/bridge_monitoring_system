本文件已合并至主 README（README.md），原内容已迁移并做了去标识化处理（已移除项目内特定名称）。请参考 `README.md` 获取项目说明与部署指南。
二、技术架构（基于 Dvadmin 二次开发）
核心框架选型
Dvadmin 基础架构：
基于 Vue3+TypeScript+Django4 技术栈的开源框架 dvadmin（django-vue3-admin），具备 RBAC 权限管理、代码生成器等功能，支持快速构建前后端分离系统。本项目在其基础上进行定制化开发，复用成熟的权限体系与组件库，缩短开发周期。
前端技术栈（基于 Dvadmin 前端生态）
框架：继承 Dvadmin 的 Vue3+TypeScript 开发模式，使用 Vue Router 实现路由管理，Pinia 实现状态管理。
UI 组件库：基于 Element-Plus（Dvadmin 内置组件库）优化界面布局，支持响应式设计。
快速开发：利用 Dvadmin 集成的 Fast-crud 框架快速生成 CRUD 页面，通过配置crud.tsx文件实现数据管理功能的可视化开发。
三维建模：集成广联达 BIMFace 轻量化引擎，通过 Dvadmin 的插件机制挂载桥梁三维模型组件，支持模型漫游、剖切等交互。
后端技术栈（基于 Dvadmin 后端生态）
框架：基于 Django+Django REST Framework（DRF）开发，复用 Dvadmin 内置的用户管理、日志管理等模块。
权限管理：采用 Dvadmin 的双通道访问机制：
权限后台：基于 RBAC 模型实现用户角色与菜单权限的精细化管理，支持多级审批流程。
公共大屏：通过 Dvadmin 的 API 接口暴露公共数据，在云服务器部署 DataEase 大屏，实现非权限用户的数据浏览。
数据库：使用 Dvadmin 默认的 MySQL 8.0 数据库，遵循第三范式设计表结构，通过 Django ORM 实现数据交互。
三、核心功能（基于 Dvadmin 模块扩展）
1. 数据管理模块（复用 Dvadmin 基础功能）
CRUD 快速实现：通过 Dvadmin 的 Fast-crud 框架生成 “传感器类型”“监测点信息” 等管理页面，支持数据批量导入 / 导出。
多源数据整合：复用 Dvadmin 的数据接口规范，集成传感器实时数据、项目文档等多源信息，通过 Django REST Framework 实现标准化 API 输出。
2. 实时监测与预警（扩展 Dvadmin 功能模块）
传感器接入：在 Dvadmin 的设备管理模块基础上，新增传感器阈值配置功能，支持通过 Dvadmin 的权限系统控制阈值修改权限。
预警机制：基于 Dvadmin 的消息中心模块，实现预警信息的系统通知与日志记录，预警规则通过 Dvadmin 的后台界面动态配置。
3. 可视化展示（集成第三方工具至 Dvadmin）
BIMFace 集成：通过 Dvadmin 的插件机制，在前端页面挂载 BIMFace 组件，利用其viewToken认证机制实现模型加载（需每 12 小时更新令牌）。
DataEase 大屏：在 Dvadmin 的前端项目中嵌入 DataEase 公共链接，通过 Dvadmin 的路由系统实现首页与大屏的跳转联动。
4. 权限与安全（强化 Dvadmin 权限体系）
双通道机制：
权限后台：保留 Dvadmin 的用户登录、操作日志等功能，新增 “传感器管理”“项目档案库” 等自定义权限点。
公共大屏：开放只读数据接口供 DataEase 调用，确保数据安全。
四、部署流程（基于 Dvadmin 环境配置）
环境依赖（继承 Dvadmin 要求）
组件	版本要求	说明
Node.js	≥16.x	前端运行环境（Dvadmin 要求）
Python	≥3.9	后端运行环境（Dvadmin 要求）
MySQL	≥8.0	数据库服务（Dvadmin 默认）
Django	4.x	后端框架（Dvadmin 版本）
Vue.js	3.x	前端框架（Dvadmin 版本）

部署步骤（基于 Dvadmin 官方流程）
克隆下载本系统（Dvadmin 二次开发项目）
bash
git clone https://github.com/your-username/futong-bridge-monitoring-system.git
cd futong-bridge-monitoring-system

后端配置（复用 Dvadmin 脚本）
复制 Dvadmin 的环境配置文件：
bash
cd backend
cp conf/env.example.py conf/env.py

配置数据库连接（修改conf/env.py，与 Dvadmin 一致）：
python
运行
DATABASE_ENGINE = "django.db.backends.mysql"
DATABASE_NAME = "yoursql"  # 数据库名
DATABASE_USER = "root"     # 用户名
DATABASE_PASSWORD = "your_password"

执行 Dvadmin 的数据库迁移命令：
bash
python manage.py makemigrations
python manage.py migrate
python manage.py init  # 初始化Dvadmin基础数据

前端配置（复用 Dvadmin 依赖）
安装 Dvadmin 前端依赖：
bash
cd web
npm install --registry=https://registry.npm.taobao.org

配置 API 地址（与 Dvadmin 一致）：
env
# .env.development
VITE_API_URL=http://localhost:8000  # 指向Dvadmin后端接口

启动服务（使用 Dvadmin 默认命令）
启动 Dvadmin 后端：
bash
python manage.py runserver 0.0.0.0:8000

启动 Dvadmin 前端：
bash
npm run dev  # 访问http://localhost:8080，使用Dvadmin默认账号登录

五、项目结构（基于 Dvadmin 目录规范）
-总体构架
├── web/ // 前端项目 
├── backend/ // 后端项目 
├── docker_env/ // docker 安装配置 
├── docker-compose.yml // docker-compose 配置 
├── README.md // 项目的说明文档 
├── LICENSE // 开源 LICENSE 
└── README.md // 说明文档
-前端构架
├── README.md               // 项目的说明文档
├── dist                    // build 后存放内容
├── package.json      // npm包配置文件，定义了npm脚本，依赖包等
├── babel.config.js         // babel
├── public                  // 项目根目录
│   ├── image/              // 主题展示目录
│   ├── icon.ico            // ico 图标
│   └── index.html           // 首页入口文件
├── src                     // 开发的目录
│   ├── App.vue             // 项目入口文件
│   ├── api                 // 系统公告 api 接口
│   ├── assets              // 项目公用资源目录（图片，ico）
│   ├── components          // 公共组件
│   ├── config              // 基本配置
│   ├── layout              // 全局 layout
│   ├── libs                // 全局公用方法
│   ├── locales             // 国际化
│   ├── menu                // 菜单权限处理
│   ├── plugin              // d2admin 前端插件
│   ├── router              // 路由
│   ├── store               // 全局 store管理
│   └── views               // views 所有页面
│       ├── dashboard       // 首页内容
│       ├── demo            // demo 示例
│       ├── plugins         // dvadmin 插件
│       ├── system          // dvadmin 系统视图
│       │   ├── ...        //可在这里添加新的视图页面vue文件
│       │   ├── login       // 登录页面
│       │   ├── home        //首页
│       │   ├── monitoring  //实时监测
│       │   ├── project information     //项目信息页
│       │   ├── projectarchives        //项目档案库页
│       │   ├── sensor       //传感器信息页
│       │   ├── sensortype   //传感器类型页
│       │   ├── threshold    //传感器阈值页
│       │   └── Statistical report     //统计报表页
│       ├── App.vue         // vue App 入口
│       ├── install.js      // d2admin 前端通用配置
│       ├── main.js         // vue main 入口
│       └── setting.js      // d2admin 配置
│   ├── main.js             // 项目的核心文件
│   ├── permission.js      // 页面是否登录判断权限判断，权限白名单
│   ├── settings.js         // 全局配置 
│   ├── .env.development    // 开发环境配置
│   ├── .env.staging        // 预发布环境配置
│   ├── .env.production     // 生产环境配置
│   └── ...
└── vue.config.js           // 本地跨域代理
-后端构架
├── application                     // 工程名称
│   ├── asgi.py                     // Django asgi 默认配置
│   ├── celery.py                   // celery 默认配置
│   ├── settings.py                 // 项目的settings配置
│   ├── urls.py                     // 项目主URL对应关系
│   └── wsgi.py                     // wsgi 默认配置
├── conf                            // 配置信息
│   ├── env.example.py     // 配置信息模板
│   └── env.py 
 // 自行根据 env.example.py 复制重命名为env.py ，系统只会去读取env.py
├── dvadmin                         // docker 启动 celery 脚本
│   ├── system                      // dvadmin 系统app
│   └── utils                       // 全局公用方法
├── logs                            // 日志存放位置
├── media                           // 上传的文件存放位置
├── plugins                         // dvadmin 插件目录
├── └── ...                         
│── static                          // 静态文件
│   ├── drf-yasg                    // 静态文件 drf-yasg 静态文件
│   ├── ...
│   └── rest_framework              // rest_framework 静态文件
├── docker_start.sh                 // docker 启动 django 脚本
├── manage.py
└── requirements.txt                 // 项目环境依赖