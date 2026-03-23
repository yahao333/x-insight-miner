# X-Insight-Miner 技术实现说明

## 一、实现原理

X-Insight-Miner 是一个基于 **CLI + 分层配置** 架构的 X (Twitter) 内容挖掘与归档工具。其核心工作流分为三个阶段：

```
扫描阶段 (scan)          处理阶段              输出阶段
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│ search_x_   │ ──── │ translate_   │ ──── │ generate_    │
│ tweets()     │      │ content()    │      │ obsidian_    │
│ (抓取推文)   │      │ (翻译内容)   │      │ note()       │
└──────────────┘      └──────────────┘      └──────────────┘
```

### 配置分层机制

配置按优先级从高到低加载，形成四层覆盖链：

```
CLI arguments  (命令行参数)          ← 优先级最高，用户直接指定
    ↓
环境变量  (WORKSPACE, WORKSPACE_DIR)   ← 运行时环境覆盖
    ↓
配置文件  (<workspace>/memory/        ← 本地持久化配置
  x-insight-miner-config.json)
    ↓
DEFAULT_CONFIG (内置默认)              ← 兜底值
```

`resolve_config()` 通过 `_deep_merge()` 递归合并各层配置，高优先级值会覆盖低优先级值，而非简单替换整个字典。

### 目录结构

```
<workspace>/
├── memory/
│   └── x-insight-miner-config.json    # 配置文件（可选）
└── obsidian-output/                    # 输出目录（按分类组织）
    ├── AI/
    ├── US_Stock/
    └── Life/
```

---

## 二、当前已实现功能

### 1. CLI 命令框架

| 命令 | 功能 | 实现状态 |
|------|------|---------|
| `scan` | 执行全量扫描，按分类抓取→翻译→保存 | ✅ 框架完成 |
| `status` | 查看已归档笔记数量统计 | ✅ 完整实现 |
| `test` | 打印解析后完整配置（不写文件） | ✅ 完整实现 |

### 2. 配置系统

| 功能 | 说明 | 实现状态 |
|------|------|---------|
| 配置文件加载 | JSON 格式，自动发现 + 手动指定 | ✅ |
| 配置合并 | 递归深度合并，高优先级覆盖 | ✅ |
| 关键词分类 | `keywords` + `tag_mapping` 双映射 | ✅ |
| CLI 参数覆盖 | `--min-bookmarks`、`--output-format` 等 | ✅ |
| `--add-category` | 从命令行动态追加关键词分类 | ✅ |
| 环境变量支持 | `WORKSPACE` / `WORKSPACE_DIR` | ✅ |

### 3. 笔记生成

| 功能 | 说明 | 实现状态 |
|------|------|---------|
| Obsidian frontmatter | 包含创建时间、来源URL、作者、收藏数、标签 | ✅ |
| 多格式输出 | 支持 `markdown` / `obsidian` / `json` 三种格式 | ✅ 框架完成（实际输出相同） |
| 按分类目录保存 | 笔记按 tag 写入对应子目录 | ✅ |
| 文件名清理 | 去除非法字符，截断至50字符 | ✅ |
| 图片嵌入占位 | 输出 `![配图N](url)` 占位符 | ✅ 框架 |

### 4. 辅助功能

| 功能 | 说明 | 实现状态 |
|------|------|---------|
| 目录自动创建 | 扫描前自动创建 `output_dir` 及各分类子目录 | ✅ |
| 优雅错误处理 | JSON 解析失败时降级并打印警告，不中断执行 | ✅ |
| 全路径展开 | 自动将 `~` 展开为绝对路径 | ✅ |

---

## 三、项目不足之处

### 🔴 核心功能缺失（阻塞级）

#### 1. 推文抓取 — 完全未实现

`search_x_tweets()` 函数只有日志输出，没有任何实际抓取逻辑。

```
现状: 返回空列表 []
目标: 调用 Twitter API v2 或浏览器自动化获取真实推文数据
```

**可选方案：**
- **Twitter API v2**（推荐）：需申请 Basic/Pro 账号，支持过滤查询（filter）
- **OpenClaw Managed Browser**：无需 API Key，但需解决登录态维持
- **Nitter**（第三方）：无需认证但数据可能滞后，且部分实例已被封

#### 2. 内容翻译 — 完全未实现

`translate_content()` 是占位函数，直接返回原文。

```
现状: return text  (原文返回)
目标: 调用 LLM API（如 GLM-4-Flash、GPT-4o-mini）进行英译中
```

### 🟡 功能不完整（改进级）

#### 3. 增量扫描未实现

每次 `scan` 都是全量执行，没有记录「上次扫描到哪」，会导致重复处理。

```
缺失: 扫描进度记录 / 已处理推文 ID 去重
影响: 重复抓取、重复归档，效率低下
```

#### 4. 热度过滤粒度不足

当前仅按「收藏数 > N」过滤，无法区分：
- 单条推文 vs Thread（多条串联推文）
- 长文 vs 短评
- 原创 vs 转发

#### 5. 笔记内容质量低

`generate_obsidian_note()` 生成的笔记结构是模板占位：

```
> [!abstract] Monica's Insight
> (一句话犀利点评：关于 {category} 的高热度长文)

## 📌 核心要点 (Key Takeaways)
- 🔹 观点 1: 待提取
- 🔹 观点 2: 待提取
```

实际内容需要 LLM 从推文原文中提取关键观点，当前为手动填写状态。

#### 6. 图片处理不完善

`images` 字段未在 `search_x_tweets` 中填充，`generate_obsidian_note` 只输出占位符 `![配图N](url)`，无实际下载逻辑。

#### 7. 输出格式区分度低

`output_format` 支持 `markdown` / `obsidian` / `json` 三种，但当前代码对三种格式的处理几乎相同，frontmatter 和 JSON 结构没有真正差异化实现。

### 🟢 工程化改进（非阻塞）

#### 8. 无日志框架

当前使用 `print()` 输出，纯字符串，无级别区分（INFO/WARNING/ERROR），与 cron 定时任务结合时难以追溯。

#### 9. 无单元测试

代码零测试覆盖，无法验证配置合并、笔记生成等核心逻辑的正确性。

#### 10. `--keywords-file` 未实现

argparse 中定义了 `--keywords-file` 参数，但 `resolve_config()` 中完全没有使用该参数。

#### 11. `scan_interval_hours` 配置项未使用

`DEFAULT_CONFIG` 中定义了 `scan_interval_hours: 1`，但没有任何调度逻辑使用该值，定时扫描依赖用户自行配置 cron。

---

## 四、改进优先级建议

| 优先级 | 改进项 | 预计工作量 |
|--------|--------|-----------|
| P0 | 接入 Twitter API v2 抓取 | 中 |
| P0 | 接入 LLM 翻译 API | 中 |
| P1 | 实现增量扫描（去重） | 小 |
| P1 | 实现笔记内容提取（LLM 生成要点） | 中 |
| P2 | 完善 obsidian/json 差异化输出 | 小 |
| P2 | 添加 logging 框架 | 小 |
| P3 | 添加单元测试 | 中 |
| P3 | 实现 `--keywords-file` 参数 | 小 |
| P4 | 图片下载与本地化 | 中 |
| P4 | 内置定时调度（替代 cron） | 中 |
