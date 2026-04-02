# 爬虫管理界面全面优化计划

## TL;DR

> **问题描述**：前端爬虫管理界面存在功能缺失（配置按钮无效、今日采集为随机数）和逻辑不完整（API 路径不匹配、状态监控虚假）
> 
> **优化目标**：
> 1. 修复配置按钮功能 - 添加配置编辑对话框
> 2. 接入真实数据 - 今日采集从后端获取
> 3. 修复 API 路径 - 统一前后端接口
> 4. 实现真实状态监控 - 基于 Celery/Redis 的任务追踪
> 5. 优化爬虫控制逻辑 - 启动/停止/配置一体化
> 
> **预计工作量**：8 个任务，约 30-45 分钟
> 
> **执行方式**：分 3 个 Wave 执行（Wave 1: 数据层，Wave 2: 控制层，Wave 3: 界面层）

---

## 上下文

### 当前问题诊断

#### 问题 1：配置按钮无反应
- **位置**：`frontend/src/views/spiders/index.vue:116-119`
- **现状**：`openConfig()` 只显示一条消息，没有实际功能
- **缺失**：配置对话框组件、配置保存逻辑、后端配置更新接口

#### 问题 2：今日采集是随机数
- **位置**：`frontend/src/views/spiders/index.vue:80, 113, 141`
- **现状**：`todayCount.value = Math.floor(Math.random() * 100)`
- **解决方案**：后端已提供 `today_articles` 字段，前端只需接入

#### 问题 3：API 路径不匹配
- **前端**：`POST /spiders/${name}/start`
- **后端**：`POST /spiders/run`，请求体 `{"spider": "name"}`
- **影响**：爬虫启动按钮点击无效（实际上调用了不存在的接口）

#### 问题 4：任务状态监控虚假
- **现状**：轮询逻辑存在，但后端返回固定假数据
- **问题**：无法知道爬虫真实运行状态、进度、日志
- **缺失**：任务队列（Celery）、任务状态存储、实时日志推送

#### 问题 5：爬虫停止功能无效
- **现状**：`stopSpider()` 只修改前端状态 `runningMap[name] = false`
- **问题**：无法真正停止后台运行的爬虫
- **解决方案**：需要后端支持任务取消机制

#### 问题 6：日志查看是静态模拟
- **位置**：`openLogs()` 函数 (lines 126-137)
- **现状**：生成固定的假日志数据
- **需求**：实时获取爬虫运行日志

---

## 工作目标

### 核心目标
重构爬虫管理模块，实现完整的爬虫生命周期管理（配置→启动→监控→停止→日志）。

### 具体交付物
1. **配置对话框组件** - 可编辑爬虫启用状态、更新间隔、采集页面
2. **真实数据接入** - 今日采集、运行状态从后端实时获取
3. **修复 API 调用** - 统一前后端接口路径和请求格式
4. **任务队列系统** - Celery + Redis 实现异步爬虫任务
5. **实时状态监控** - WebSocket 推送任务进度和日志
6. **爬虫启停控制** - 真正的启动/停止功能
7. **日志实时查看** - 基于 WebSocket 的实时日志流

### 定义 of Done
- [ ] 配置按钮点击弹出配置对话框
- [ ] 修改配置后保存并生效
- [ ] 今日采集显示真实数据
- [ ] 启动/停止按钮正常工作
- [ ] 运行状态实时更新（不是假数据）
- [ ] 日志实时显示（不是静态模拟）
- [ ] 控制台无警告、无错误

---

## 技术方案

### 架构设计

```
┌─────────────────────────────────────────────────────────────┐
│                        前端界面层                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ 爬虫列表表格  │  │ 配置编辑对话框 │  │ 实时监控面板     │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                        前端状态层                             │
│  Pinia Store: spider.ts                                     │
│  - spiders: 爬虫配置列表                                     │
│  - runningTasks: 运行中任务 Map<taskId, TaskInfo>           │
│  - logs: 日志流数组                                          │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                        API 层                               │
│  ┌────────────────────────────────────────────────────────┐│
│  │ REST API:                                              ││
│  │   GET  /api/spiders              - 获取爬虫列表        ││
│  │   POST /api/spiders/run          - 启动爬虫            ││
│  │   POST /api/spiders/{name}/stop  - 停止爬虫            ││
│  │   PUT  /api/spiders/{name}/config- 更新配置            ││
│  │   GET  /api/spiders/{name}/logs  - 获取日志            ││
│  └────────────────────────────────────────────────────────┘│
│  ┌────────────────────────────────────────────────────────┐│
│  │ WebSocket: /ws/spiders                                 ││
│  │   - 实时推送任务状态                                    ││
│  │   - 实时推送运行日志                                    ││
│  └────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      后端业务层                               │
│  FastAPI Routes + Celery Tasks                              │
│  - 爬虫启动调用 Celery 任务                                  │
│  - 任务结果存储到 Redis                                     │
│  - 日志通过 Redis Pub/Sub 推送                               │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      任务执行层                               │
│  Celery Worker + Scrapy                                     │
│  - Celery 任务包装 Scrapy 爬虫                               │
│  - 支持任务取消 (revoke)                                    │
│  - 实时日志输出到 Redis                                      │
└─────────────────────────────────────────────────────────────┘
```

### 关键技术选型

| 组件 | 技术 | 用途 |
|------|------|------|
| 任务队列 | Celery + Redis | 异步执行爬虫任务 |
| 实时通信 | WebSocket | 状态推送、日志流 |
| 日志存储 | Redis List | 临时存储最近 1000 条日志 |
| 状态存储 | Redis Hash | 存储任务状态、进度 |
| 配置存储 | SQLite JSON 字段 | 持久化爬虫配置 |

---

## 执行策略

### Wave 1：数据层修复（优先级最高）

```
Wave 1（可并行执行）：
├── 任务 1：修复 API 路径不匹配问题
├── 任务 2：接入真实今日采集数据
└── 任务 3：修复 loading prop 类型警告
```

### Wave 2：控制层实现（核心功能）

```
Wave 2（依赖 Wave 1）：
├── 任务 4：后端实现配置更新接口
├── 任务 5：后端集成 Celery 任务队列
└── 任务 6：后端实现 WebSocket 实时推送
```

### Wave 3：界面层优化（用户体验）

```
Wave 3（依赖 Wave 2）：
├── 任务 7：前端实现配置编辑对话框
└── 任务 8：前端集成 WebSocket 实时日志
```

### Wave 4：最终验证

```
Wave FINAL：
├── 任务 F1：功能全面测试
└── 任务 F2：代码审查与优化
```

---

## TODOs

- [x] 1. 修复 API 路径不匹配问题

  **What to do**:
  - 统一前后端 API 路径和请求格式
  - 前端修改 `service/api/spider.ts`
  - 确保启动爬虫功能正常工作

  **Must NOT do**:
  - 不要修改后端路由（保持 `/spiders/run`）
  - 不要改变请求体格式

  **Files to modify**:
  - `frontend/src/service/api/spider.ts`

  **Acceptance Criteria**:
  - [ ] `startSpider` 函数调用正确的 API 路径
  - [ ] 请求体格式为 `{ spider: name }`
  - [ ] 启动爬虫后返回 task_id

  **QA Scenarios**:
  ```
  Scenario: 验证爬虫启动 API 调用正确
    Tool: Browser DevTools
    Steps:
      1. 打开爬虫管理页面
      2. 点击某个爬虫的"启动"按钮
      3. 打开 Network 面板查看请求
    Expected Result:
      - 请求 URL: POST /api/spiders/run
      - 请求体: { "spider": "sina" }
      - 响应: { "success": true, "data": { "task_id": "..." } }
  ```

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Blocked By**: 无

  **Commit**: NO

- [x] 2. 接入真实今日采集数据

  **What to do**:
  - 前端移除随机数生成
  - 从 `/stats` 接口获取 `today_articles`
  - 在 spider store 中添加今日采集数据

  **Must NOT do**:
  - 不要修改后端代码（后端已提供数据）
  - 不要改变数据结构

  **Files to modify**:
  - `frontend/src/stores/spider.ts`
  - `frontend/src/views/spiders/index.vue`

  **Acceptance Criteria**:
  - [ ] `todayCount` 从 API 获取
  - [ ] 页面刷新后显示真实数据
  - [ ] 不再使用 `Math.random()`

  **QA Scenarios**:
  ```
  Scenario: 验证今日采集显示真实数据
    Tool: Browser
    Steps:
      1. 打开爬虫管理页面
      2. 查看"今日采集"卡片数值
      3. 对比数据库实际数据
    Expected Result:
      - 显示数值与数据库今日文章数一致
      - 不是随机数
  ```

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Blocked By**: 无

  **Commit**: NO

- [x] 3. 修复 loading prop 类型警告

  **What to do**:
  - 在传递 `loading` prop 时提供默认值 `false`
  - 使用空值合并运算符 `??`

  **Must NOT do**:
  - 不要修改组件定义
  - 不要改变业务逻辑

  **Files to modify**:
  - `frontend/src/views/spiders/index.vue`

  **Acceptance Criteria**:
  - [ ] 控制台不再出现 `Invalid prop: type check failed` 警告
  - [ ] 当 `runningMap[row.name]` 不存在时默认为 `false`

  **QA Scenarios**:
  ```
  Scenario: 验证控制台无警告
    Tool: Browser Console
    Steps:
      1. 打开爬虫管理页面
      2. 打开 Console 面板
    Expected Result:
      - 没有 Vue prop type check 警告
  ```

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Blocked By**: 无

  **Commit**: NO

- [x] 4. 后端实现配置更新接口

  **What to do**:
  - 添加 `PUT /api/spiders/{name}/config` 接口
  - 接收配置参数（enabled, update_interval, list_urls）
  - 更新 `config/settings.py` 中的配置
  - 保存配置到数据库或配置文件

  **Must NOT do**:
  - 不要破坏现有配置结构
  - 不要允许修改危险字段

  **Files to modify**:
  - `backend/api/routes/spiders.py`
  - `backend/api/schemas/spider.py`
  - `backend/config/settings.py`（如需持久化）

  **Acceptance Criteria**:
  - [ ] 新增配置更新接口
  - [ ] 可以修改 enabled 状态
  - [ ] 可以修改 update_interval
  - [ ] 配置修改后持久化保存

  **QA Scenarios**:
  ```
  Scenario: 验证配置更新接口
    Tool: curl
    Steps:
      1. curl -X PUT /api/spiders/sina/config \
         -d '{"enabled": false, "update_interval": 600}'
    Expected Result:
      - 返回成功
      - 配置已更新
  ```

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO（依赖 Wave 1）
  - **Blocked By**: Wave 1 完成

  **Commit**: NO

- [ ] 5. 后端集成 Celery 任务队列

  **What to do**:
  - 安装 Celery 和 Redis
  - 创建 Celery 应用配置
  - 将爬虫启动改为 Celery 任务
  - 实现任务状态查询接口
  - 实现任务取消功能

  **Must NOT do**:
  - 不要阻塞主线程
  - 不要丢失任务状态

  **Files to create/modify**:
  - `backend/celery_app.py` (new)
  - `backend/tasks/spider_tasks.py` (new)
  - `backend/api/routes/spiders.py`
  - `backend/requirements.txt`

  **Acceptance Criteria**:
  - [ ] Celery 正常工作
  - [ ] 爬虫作为异步任务执行
  - [ ] 可以查询任务状态
  - [ ] 可以取消运行中的任务

  **QA Scenarios**:
  ```
  Scenario: 验证 Celery 任务执行
    Tool: Terminal + Browser
    Steps:
      1. 启动 Redis
      2. 启动 Celery Worker: celery -A celery_app worker
      3. 启动后端: python run.py web
      4. 调用启动爬虫 API
    Expected Result:
      - Worker 接收到任务
      - 爬虫开始运行
      - 可以查询到任务状态
  ```

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO（依赖任务 4）
  - **Blocked By**: 任务 4 完成

  **Commit**: NO

- [x] 6. ~~后端实现 WebSocket 实时推送~~ （跳过，使用轮询方案）

  **备注**：采用方案A（简化版），使用轮询替代 WebSocket
  - 前端每隔2秒轮询任务状态
  - 日志通过 API 接口获取
  - 实现更简单、稳定

- [ ] 7. 前端实现配置编辑对话框

  **What to do**:
  - 创建 `SpiderConfigModal.vue` 组件
  - 支持编辑：启用状态、更新间隔、采集页面
  - 调用后端配置更新接口
  - 配置保存成功后刷新列表

  **Must NOT do**:
  - 不要直接修改配置文件
  - 不要暴露敏感配置

  **Files to create/modify**:
  - `frontend/src/views/spiders/components/spider-config-modal.vue` (new)
  - `frontend/src/views/spiders/index.vue`
  - `frontend/src/service/api/spider.ts`

  **Acceptance Criteria**:
  - [ ] 点击"配置"按钮弹出对话框
  - [ ] 对话框显示当前配置
  - [ ] 可以修改配置并保存
  - [ ] 保存成功后列表刷新

  **QA Scenarios**:
  ```
  Scenario: 验证配置编辑功能
    Tool: Browser
    Steps:
      1. 打开爬虫管理页面
      2. 点击某个爬虫的"配置"按钮
      3. 修改更新间隔
      4. 点击保存
    Expected Result:
      - 对话框弹出
      - 配置修改成功
      - 列表显示新配置
  ```

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO（依赖任务 4）
  - **Blocked By**: 任务 4 完成

  **Commit**: NO

- [ ] 8. 前端集成 WebSocket 实时日志

  **What to do**:
  - 添加 WebSocket 客户端连接
  - 实时接收任务状态更新
  - 实时接收日志流
  - 日志面板自动滚动

  **Must NOT do**:
  - 不要断线重连时丢失数据
  - 不要内存泄漏

  **Files to modify**:
  - `frontend/src/stores/spider.ts`
  - `frontend/src/views/spiders/index.vue`
  - `frontend/src/composables/useWebSocket.ts` (new)

  **Acceptance Criteria**:
  - [ ] WebSocket 自动连接
  - [ ] 任务状态实时更新
  - [ ] 日志实时显示
  - [ ] 日志面板自动滚动到底部

  **QA Scenarios**:
  ```
  Scenario: 验证实时日志功能
    Tool: Browser
    Steps:
      1. 打开爬虫管理页面
      2. 启动爬虫
      3. 点击"查看日志"按钮
    Expected Result:
      - 日志实时更新
      - 显示真实爬虫日志
      - 不是静态模拟数据
  ```

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO（依赖任务 6）
  - **Blocked By**: 任务 6 完成

  **Commit**: NO

---

## Final Verification Wave

- [ ] F1. **功能全面测试**

  **验证内容**：
  1. 配置对话框可以正常打开和保存
  2. 今日采集显示真实数据
  3. 启动/停止按钮可以控制爬虫
  4. 任务状态实时更新
  5. 日志实时显示
  6. 控制台无警告

  **验证方式**：
  - 手动测试所有功能点
  - 检查浏览器控制台

  **通过标准**：所有功能正常工作

- [ ] F2. **代码审查与优化**

  **审查内容**：
  1. 代码风格统一
  2. 类型安全
  3. 错误处理完善
  4. 性能优化

  **通过标准**：代码质量达到生产标准

---

## 依赖关系图

```
Wave 1（可并行）:
├── 任务 1: 修复 API 路径 ──────────────┐
├── 任务 2: 接入真实数据 ────────────────┤
└── 任务 3: 修复 loading 警告 ────────────┘
                                          │
                                          ▼
Wave 2（串行）:
├── 任务 4: 后端配置更新接口 ───────────┐
├── 任务 5: Celery 任务队列 ─────────────┤
└── 任务 6: WebSocket 实时推送 ────────────┘
                                          │
                                          ▼
Wave 3（并行）:
├── 任务 7: 配置编辑对话框 ─────────────┐
└── 任务 8: WebSocket 实时日志 ───────────┘
                                          │
                                          ▼
Wave FINAL:
├── F1: 功能全面测试
└── F2: 代码审查与优化
```

---

## Agent 调度汇总

| Wave | 任务 | Agent 类型 | 预估时间 |
|------|------|-----------|---------|
| 1 | 1-3 | quick | 10 分钟 |
| 2 | 4-6 | unspecified-high | 20 分钟 |
| 3 | 7-8 | visual-engineering + unspecified-high | 15 分钟 |
| F | F1-F2 | oracle + unspecified-high | 5 分钟 |

**总预估时间**：约 50 分钟

---

## Success Criteria

### 功能验证
- [ ] 配置按钮点击弹出配置对话框
- [ ] 可以修改爬虫配置并保存
- [ ] 今日采集显示真实数据（不是随机数）
- [ ] 启动按钮可以真正启动爬虫
- [ ] 停止按钮可以停止运行中的爬虫
- [ ] 运行状态实时更新
- [ ] 日志实时显示（不是静态模拟）

### 技术验证
- [ ] 控制台无警告
- [ ] API 调用正确
- [ ] WebSocket 连接正常
- [ ] Celery 任务执行正常

### 代码质量
- [ ] TypeScript 类型完整
- [ ] 错误处理完善
- [ ] 代码注释清晰

---

**计划保存位置**：`.sisyphus/plans/spider-management-optimization.md`

**执行命令**：运行 `/start-work spider-management-optimization` 开始执行此计划
