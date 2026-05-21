# 宿舍报修管理系统

一个基于 FastAPI + HTML/CSS/JavaScript 的宿舍报修登录注册及工单管理系统，支持学生报修、管理员处理、维修人员接单等完整业务流程。

## 🛠 技术栈

- **Frontend**: HTML5 + CSS3 + JavaScript (TailwindCSS 设计风格)
- **Backend**: FastAPI (Python 3.11)
- **Database**: SQLite (SQLAlchemy ORM)
- **Server**: Nginx (前端静态文件服务 + API 反向代理)
- **Containerization**: Docker + Docker Compose

## 🚀 启动指南 (How to Run)

1. 确保 Docker Desktop 已启动。
2. 在根目录执行：

```bash
docker compose up --build
```

3. 等待容器启动完成（首次构建约需 1-2 分钟）。
4. 打开浏览器访问前端页面。

## 🔗 服务地址 (Services)

| 服务 | 地址 |
| :--- | :--- |
| 前端页面 | http://localhost:3000 |
| 后端 Swagger API 文档 | http://localhost:3000/docs |
| 后端 API 直连 | http://localhost:8000 |

## 🧪 测试账号

| 角色 | 用户名 | 密码 |
| :--- | :--- | :--- |
| 管理员 | admin | 123456 |
| 学生 | student01 | 123456 |
| 学生 | student02 | 123456 |
| 学生 | student03 | 123456 |
| 维修人员 | worker01 | 123456 |
| 维修人员 | worker02 | 123456 |

## ✨ 核心功能

### 🔐 权限管理
- **管理员 (Admin)**: 
  - 拥有最高权限，登录默认进入工作台
  - 用户管理：新增、编辑、删除用户（学生/维修员/管理员）
  - 工单管理：查看所有工单，指派维修人员，更新状态，添加备注
  - 数据统计：查看报修概览（总数、待处理、今日新增等）
- **维修人员 (Maintainer)**:
  - 登录默认进入"我的工单"列表
  - 仅可查看分配给自己的工单
  - 操作权限：更新工单状态（维修中/已完成）和备注
  - *注：无工作台访问权限，无指派权限*
- **学生 (Student)**:
  - 登录默认进入"我的报修"列表
  - 提交报修工单（选择类别、地点、紧急程度）
  - 查看自己提交的工单进度
  - 对已完成工单提交反馈
  - *注：无工作台访问权限*

### 🛠 业务流程
1. **提交**: 学生提交报修单 -> 状态 `Pending`
2. **分配**: 管理员在"所有工单"中指派维修人员 -> 状态 `Assigned`
3. **处理**: 维修人员在"我的工单"中接单处理 -> 状态 `In Progress`
4. **完成**: 维修人员修复完成后更新状态 -> 状态 `Completed`
5. **反馈**: 学生对服务进行评价

## 📂 项目结构

```
├── docker-compose.yml          # Docker 编排文件
├── backend/                    # 后端服务
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py             # FastAPI 应用入口
│       ├── config.py           # 配置模块
│       ├── database.py         # 数据库连接
│       ├── seed.py             # 种子数据
│       ├── models/             # 数据模型
│       │   ├── user.py
│       │   └── repair.py
│       ├── schemas/            # Pydantic 校验
│       │   ├── user.py
│       │   └── repair.py
│       ├── services/           # 业务逻辑层
│       │   ├── auth_service.py
│       │   └── repair_service.py
│       └── api/                # API 路由层
│           ├── auth.py
│           └── repair.py
├── frontend/                   # 前端服务
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── index.html              # 登录页
│   ├── css/
│   │   └── style.css           # 核心样式
│   ├── js/
│   │   ├── api.js              # API 客户端
│   │   ├── toast.js            # 通知组件
│   │   └── app.js              # 主应用逻辑
│   └── pages/
│       ├── register.html       # 注册页
│       └── dashboard.html      # 控制台/工单列表
└── README.md
```

## 🔍 Verification (验证步骤)

1. **启动项目**: 运行 `docker compose up --build`，等待日志输出 "应用启动完成"
2. **访问登录页**: 打开 http://localhost:3000，可看到登录界面及注册入口
3. **管理员视角**: 
   - 使用 `admin/123456` 登录
   - 查看工作台统计数据
   - 进入"用户管理"添加新用户
   - 进入"所有工单"指派任务
4. **维修员视角**:
   - 使用 `worker01/123456` 登录
   - 自动跳转至"我的工单"
   - 对指派的工单进行状态更新和备注
5. **学生视角**:
   - 使用 `student01/123456` 登录
   - 自动跳转至"我的报修"
   - 提交新的报修申请

