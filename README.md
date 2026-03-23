# X-Insight-Miner

X (Twitter) 高热度内容挖掘与归档工具，自动扫描 AI/美股/生活类推文并输出 Obsidian 格式笔记。

## 快速开始

```bash
cd /Users/yanghao/.openclaw/skills/x-insight-miner

# 扫描
python3 scripts/x_insight_miner.py scan

# 查看状态
python3 scripts/x_insight_miner.py status

# 测试配置
python3 scripts/x_insight_miner.py test
```

## 命令

| 命令 | 说明 |
|------|------|
| `scan` | 扫描并保存笔记 |
| `status` | 统计已归档数量 |
| `test` | 打印配置 |

## 常用参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--workspace DIR` | `~/.openclaw/workspace` | 工作目录 |
| `--config FILE` | 自动发现 | 配置文件路径 |
| `--output DIR` | `<workspace>/obsidian-output` | 输出目录 |
| `--min-bookmarks N` | `1000` | 收藏数阈值 |
| `--output-format FMT` | `markdown` | 输出格式 |
| `--add-category KEY:kw1,kw2` | 无 | 追加关键词分类 |

## 配置优先级

```
CLI 参数 > 环境变量 > 配置文件 > 内置默认值
```

## 定时任务

```bash
0 * * * * cd /path/to/x-insight-miner && python3 scripts/x_insight_miner.py scan >> /tmp/x-insight-miner.log 2>&1
```

## 输出

```
<workspace>/obsidian-output/
├── AI/
├── US_Stock/
└── Life/
```

## 状态

- ✅ CLI 框架（scan / status / test）
- ✅ 配置分层加载
- ✅ Obsidian 格式笔记生成
- ⏳ 推文抓取（待接入 Twitter API）
- ⏳ LLM 翻译（待接入 API）
