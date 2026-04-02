# 项目错误修复计划

## TL;DR

> **问题描述**：前端控制台出现 ECharts 散点图错误 + 后端 API 500 错误
> 
> **根本原因**：
> 1. 散点图缺少坐标轴配置
> 2. `/api/sources` 路由未实现
> 
> **预计工作量**：2 个任务，约 5-10 分钟
> 
> **执行方式**：并行执行（两个任务相互独立）

---

## 上下文

### 原始错误信息
```
Uncaught (in promise) Error: xAxis "0" not found
GET http://127.0.0.1:5173/api/sources 500 (Internal Server Error)
获取新闻源失败: AxiosError: Request failed with status code 500
```

### 问题分析

**问题 1：ECharts 配置错误**
- 文件：`frontend/src/views/dashboard/index.vue:117-126`
- 散点图 `type: 'scatter'` 缺少 `xAxis` 和 `yAxis` 配置
- 解决方案：添加隐藏的坐标轴配置

**问题 2：后端路由缺失**
- 文件：`frontend/src/service/api.ts:32-34`
- 前端调用 `/api/sources`，但后端未注册该路由
- 解决方案：修改前端使用已存在的 `/stats` 接口获取 sources 数据

---

## 工作目标

### 核心目标
修复前端控制台报错，使所有图表和 API 调用正常工作。

### 具体交付物
1. 修复后的 `dashboard/index.vue`（添加坐标轴配置）
2. 修复后的 `service/api.ts`（修改 fetchSources）

### 完成标准
- [ ] 控制台不再出现 `xAxis "0" not found` 错误
- [ ] 控制台不再出现 `/api/sources 500` 错误
- [ ] 关键词散点图正常显示
- [ ] 新闻源数据正常加载

---

## 验证策略

### 测试决策
- **基础设施存在**：NO（前端项目，无单元测试框架）
- **自动化测试**：NO
- **验证方式**：手动验证 + Agent QA 场景

### QA 策略
每个任务包含 Agent-Executed QA Scenarios，通过浏览器控制台验证。

---

## 执行策略

### 并行执行
```
Wave 1（同时执行）：
├── 任务 1：修复 ECharts 散点图配置
└── 任务 2：修复 /api/sources 500 错误

Final Verification（两个任务完成后）：
└── 验证所有错误消失
```

### Agent 调度
- **任务 1**：quick（简单配置修改）
- **任务 2**：quick（简单函数修改）

---

## TODOs

- [x] 1. 修复 ECharts 散点图缺少坐标轴配置的问题

  **What to do**:
  - 打开 `frontend/src/views/dashboard/index.vue`
  - 找到第 117-126 行的 `initKeywordChart` 函数
  - 在 `tooltip: {}` 下方添加 `xAxis` 和 `yAxis` 配置
  - 坐标轴设置为 `show: false` 以隐藏坐标轴但满足 ECharts 要求

  **Must NOT do**:
  - 不要修改散点图的数据结构
  - 不要改变关键词的显示逻辑
  - 不要移除 `coordinateSystem` 配置（当前使用默认值即可）

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: 简单配置修改，无需复杂推理
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Blocks**: 无
  - **Blocked By**: 无（可以立即开始）

  **References**:

  **Pattern References**：
  - `frontend/src/views/dashboard/index.vue:108-126` - 当前散点图配置代码

  **相关 ECharts 文档**：
  - 散点图需要在 Cartesian2D 坐标系下配置 xAxis 和 yAxis

  **Acceptance Criteria**:

  **修复代码**：
  ```javascript
  // 在第 117 行 tooltip: {} 后添加：
  initKeywordChartInstance({
    tooltip: {},
    xAxis: { show: false, min: 0, max: 9 },
    yAxis: { show: false, min: 0, max: 2 },
    series: [{
      type: 'scatter',
      // ... 其余配置保持不变
    }]
  });
  ```

  **QA Scenarios**:

  ```
  Scenario: 验证散点图不报错
    Tool: Bash
    Preconditions: 后端服务已启动，前端已刷新
    Steps:
      1. 启动后端: cd backend && python run.py web
      2. 刷新前端页面: http://localhost:5173
      3. 打开浏览器控制台 (F12)
      4. 查看 Console 标签
    Expected Result: 
      - 控制台不出现 "xAxis '0' not found" 错误
      - 关键词散点图正常显示
    Failure Indicators:
      - 控制台仍有 xAxis 错误
      - 关键词图表区域空白
  ```

  **Commit**: NO

- [x] 2. 修复后端 /api/sources 路由不存在导致的 500 错误

  **What to do**:
  - 打开 `frontend/src/service/api.ts`
  - 找到第 32-34 行的 `fetchSources` 函数
  - 修改函数实现，改为调用 `/stats` 接口并提取 sources 数据
  - 保持函数签名不变（返回 `Promise<ApiResponse<Source[]>>`）

  **Must NOT do**:
  - 不要修改后端代码（保持后端 API 不变）
  - 不要修改函数签名
  - 不要修改其他 API 调用

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: 简单函数修改，逻辑清晰
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Blocks**: 无
  - **Blocked By**: 无（可以立即开始）

  **References**:

  **Pattern References**：
  - `frontend/src/service/api.ts:32-34` - 当前 fetchSources 实现
  - `frontend/src/service/api.ts:37-39` - fetchStats 实现（参考）
  - `backend/api/routes/stats.py:59-64` - /stats 返回包含 sources

  **相关类型定义**：
  - `frontend/src/typings/api.ts:Source` - Source 类型定义

  **Acceptance Criteria**:

  **修复代码**：
  ```typescript
  // 修改第 32-34 行为：
  export function fetchSources(): Promise<ApiResponse<Source[]>> {
    return fetchStats().then(res => {
      const sources = res.data?.sources || {};
      const sourceList = Object.keys(sources).map(name => ({
        id: name,
        name: name,
        enabled: true
      }));
      return {
        ...res,
        data: sourceList
      };
    });
  }
  ```

  **QA Scenarios**:

  ```
  Scenario: 验证 /api/sources 不再返回 500
    Tool: Bash
    Preconditions: 后端服务已启动
    Steps:
      1. 启动后端: cd backend && python run.py web
      2. 刷新前端页面: http://localhost:5173
      3. 打开浏览器控制台 (F12)
      4. 查看 Network 标签
      5. 查看 Console 标签
    Expected Result: 
      - Network 中没有 /api/sources 返回 500 的记录
      - Console 中没有 "获取新闻源失败" 错误
      - 数据源相关组件正常加载
    Failure Indicators:
      - Network 中 /api/sources 状态码为 500
      - Console 中有 AxiosError 报错
  ```

  **Commit**: NO

---

## Final Verification Wave

- [x] F1. **错误消失验证**
  
  **验证内容**：
  1. 打开浏览器控制台 (F12)
  2. 刷新页面
  3. 确认以下错误全部消失：
     - `Uncaught (in promise) Error: xAxis "0" not found`
     - `GET http://127.0.0.1:5173/api/sources 500`
     - `获取新闻源失败: AxiosError`
  
  **验证方式**：直接观察浏览器控制台
  
  **通过标准**：所有上述错误都不再出现

---

## 修复代码详情

### 修复 1：ECharts 散点图配置

**文件**：`frontend/src/views/dashboard/index.vue`
**位置**：第 117-126 行
**修改内容**：

```javascript
// 修改前：
initKeywordChartInstance({
  tooltip: {},
  series: [{
    type: 'scatter',
    // ...
  }]
});

// 修改后：
initKeywordChartInstance({
  tooltip: {},
  xAxis: { show: false, min: 0, max: 9 },
  yAxis: { show: false, min: 0, max: 2 },
  series: [{
    type: 'scatter',
    // ...
  }]
});
```

### 修复 2：fetchSources 函数

**文件**：`frontend/src/service/api.ts`
**位置**：第 32-34 行
**修改内容**：

```typescript
// 修改前：
export function fetchSources(): Promise<ApiResponse<Source[]>> {
  return request.get('/sources');
}

// 修改后：
export function fetchSources(): Promise<ApiResponse<Source[]>> {
  return fetchStats().then(res => {
    const sources = res.data?.sources || {};
    const sourceList = Object.keys(sources).map(name => ({
      id: name,
      name: name,
      enabled: true
    }));
    return {
      ...res,
      data: sourceList
    };
  });
}
```

---

## Success Criteria

### 验证命令
```bash
# 1. 启动后端
cd backend && python run.py web

# 2. 在另一个终端启动前端
cd frontend && npm run dev

# 3. 打开浏览器访问 http://localhost:5173
# 4. 按 F12 打开控制台
# 5. 确认没有红色错误信息
```

### 最终检查清单
- [ ] 控制台没有 `xAxis "0" not found` 错误
- [ ] 控制台没有 `/api/sources 500` 错误
- [ ] 关键词散点图正常显示
- [ ] 数据源信息正常加载

---

**计划保存位置**：`.sisyphus/plans/fix-errors.md`

**执行命令**：运行 `/start-work` 开始执行此计划
