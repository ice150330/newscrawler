# .review 目录

此目录用于存放测试模式的审查报告和测试报告。

## 目录结构

```
.review/
├── README.md                       # 本文档
├── code-reviews/                   # 代码审查报告
│   ├── YYYY-MM-DD-feature-review.md
│   └── YYYY-MM-DD-bugfix-review.md
├── test-reports/                   # 测试报告
│   ├── YYYY-MM-DD-unit-tests.md
│   ├── YYYY-MM-DD-integration-tests.md
│   └── YYYY-MM-DD-performance-tests.md
└── templates/                      # 报告模板
    ├── code-review-template.md
    ├── unit-test-template.md
    ├── integration-test-template.md
    └── performance-test-template.md
```

## 文档命名规范

### 代码审查报告

- **格式**: `YYYY-MM-DD-<topic>-review.md`
- **示例**: `2026-04-02-user-auth-review.md`

### 测试报告

- **格式**: `YYYY-MM-DD-<test-type>-tests.md`
- **示例**: `2026-04-02-unit-tests.md`

## 文档内容规范

### 代码审查报告

```markdown
# 代码审查报告

> **审查时间**: YYYY-MM-DD HH:MM
> **审查范围**: [文件/模块/功能]
> **审查模式**: quick/standard/deep
> **审查人**: [审查人或代理]

## 审查摘要

- **文件数量**: X
- **代码行数**: X
- **发现问题**: X (Critical: X, Important: X, Minor: X)
- **审查耗时**: Xs

## 严重问题

### [C001] [问题标题]

**文件**: `path/to/file.ts:123`
**置信度**: 95%
**问题**: [问题描述]
**建议**: [修复建议]

## 重要问题

[...]

## 次要问题

[...]

## 统计摘要

| 维度 | 问题数 | 平均置信度 |
|------|--------|-----------|
| 规范检查 | X | X% |
| Bug检测 | X | X% |
| 架构分析 | X | X% |
| 安全检查 | X | X% |

## 改进建议

1. [建议1]
2. [建议2]

## 审查人签名

[审查人或代理名称]
[审查时间]
```

### 测试报告

```markdown
# 测试报告

> **测试时间**: YYYY-MM-DD HH:MM
> **测试类型**: unit/integration/performance
> **测试范围**: [模块/功能]
> **测试人**: [测试人或代理]

## 测试摘要

- **测试用例总数**: X
- **通过**: X
- **失败**: X
- **跳过**: X
- **覆盖率**: X%
- **测试耗时**: Xs

## 测试结果

### 通过的测试

- ✅ Test Case 1: [描述]
- ✅ Test Case 2: [描述]

### 失败的测试

- ❌ Test Case 3: [描述]
  - **错误**: [错误信息]
  - **原因**: [失败原因]
  - **修复建议**: [建议]

### 跳过的测试

- ⏭️ Test Case 4: [描述]
  - **原因**: [跳过原因]

## 性能数据

| 指标 | 值 | 基准 | 状态 |
|------|-----|------|------|
| 响应时间 | Xms | Xms | ✅/❌ |
| 吞吐量 | X/s | X/s | ✅/❌ |
| 内存使用 | XMB | XMB | ✅/❌ |

## 覆盖率报告

| 类型 | 覆盖率 | 状态 |
|------|--------|------|
| 行覆盖率 | X% | ✅/❌ |
| 分支覆盖率 | X% | ✅/❌ |
| 函数覆盖率 | X% | ✅/❌ |

## 改进建议

1. [建议1]
2. [建议2]

## 测试人签名

[测试人或代理名称]
[测试时间]
```

## 使用流程

### 测试模式

1. **代码审查**: 使用 `code-quality` 技能进行多维度审查
2. **生成报告**: 将审查报告保存到 `.review/code-reviews/`
3. **集成测试**: 使用测试代理执行测试套件
4. **生成报告**: 将测试报告保存到 `.review/test-reports/`
5. **验证修复**: 使用 `verification-before-completion` 验证修复
6. **归档报告**: 将最终报告归档

### 开发模式

1. **加载报告**: 从 `.review/` 目录加载审查报告
2. **修复问题**: 根据报告修复问题
3. **更新状态**: 更新报告状态

## 示例文档

参见 `templates/` 目录下的模板文件。

## 相关技能

- `code-quality`: 代码质量审查
- `verification-before-completion`: 完成前验证
- `mode-manager`: 模式管理