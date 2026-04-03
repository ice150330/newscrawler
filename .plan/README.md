# .plan 目录

此目录用于存放设计模式的计划文档。

## 目录结构

```
.plan/
├── README.md                    # 本文档
├── YYYY-MM-DD-feature-name.md   # 功能开发计划
├── YYYY-MM-DD-bug-fix.md        # Bug修复计划
├── YYYY-MM-DD-refactoring.md    # 重构计划
└── templates/                   # 计划模板
    ├── feature-plan-template.md
    ├── bug-fix-template.md
    └── refactoring-template.md
```

## 文档命名规范

- **格式**: `YYYY-MM-DD-<topic>-plan.md`
- **示例**: `2026-04-02-user-auth-plan.md`

## 文档内容规范

每个计划文档应包含以下部分：

### 1. 基本信息

```markdown
# [功能名称] 实施计划

> **创建时间**: YYYY-MM-DD
> **状态**: 设计中/已批准/执行中/已完成
> **负责人**: [负责人]
```

### 2. 需求分析

```markdown
## 需求分析

### 功能需求
- 需求1
- 需求2

### 非功能需求
- 性能要求
- 安全要求
```

### 3. 技术方案

```markdown
## 技术方案

### 方案概述
[方案描述]

### 技术选型
- 技术1: 原因
- 技术2: 原因

### 架构设计
[架构图或描述]
```

### 4. 实施计划

```markdown
## 实施计划

### 任务分解
- [ ] Task 1: [任务描述]
- [ ] Task 2: [任务描述]

### 时间估算
- Task 1: 2小时
- Task 2: 3小时
```

### 5. 风险评估

```markdown
## 风险评估

### 技术风险
- 风险1: 缓解措施
- 风险2: 缓解措施

### 进度风险
- 风险1: 缓解措施
```

## 使用流程

### 设计模式

1. **需求分析**: 使用 `brainstorming` 技能进行需求探索
2. **技术调研**: 使用 `agent-orchestrator` 并行调研多个方案
3. **方案设计**: 使用 `brainstorming` 技能设计最佳方案
4. **计划编写**: 使用 `writing-plans` 技能编写详细计划
5. **保存计划**: 将计划保存到 `.plan/YYYY-MM-DD-<topic>-plan.md`
6. **用户批准**: 等待用户批准后进入开发模式

### 开发模式

1. **加载计划**: 从 `.plan/` 目录加载已批准的计划
2. **执行计划**: 使用 `plan-execution` 技能执行计划
3. **更新状态**: 更新计划文档的状态

## 示例文档

参见 `templates/` 目录下的模板文件。

## 相关技能

- `brainstorming`: 需求探索和方案设计
- `writing-plans`: 编写详细实施计划
- `plan-execution`: 执行实施计划
- `mode-manager`: 模式管理