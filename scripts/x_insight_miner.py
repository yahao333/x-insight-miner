#!/usr/bin/env python3
"""
X-Insight-Miner: X (Twitter) 洞察挖掘与归档工具

通用化 CLI 版本，支持配置文件和命令行参数覆盖。

Usage:
    python3 x_insight_miner.py scan      # 执行扫描
    python3 x_insight_miner.py status   # 查看状态
    python3 x_insight_miner.py test     # 测试模式（打印配置，不保存）

Configuration priority (high to low):
    CLI arguments > environment variables > config file > defaults
"""

import os
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Default configuration
# ---------------------------------------------------------------------------

DEFAULT_CONFIG = {
    'keywords': {
        'ai_tech': ['LLM', 'Agent', 'DeepSeek', 'OpenAI', 'Python', 'Coding', 'Tech Trends'],
        'us_stock': ['US Stock', 'Market Analysis', 'Fed', 'Macro', 'Crypto', 'BTC', 'Wealth'],
        'life': ['Life', 'Productivity', 'Travel', 'Parenting', 'Education', 'Health', 'Biohacking'],
    },
    'tag_mapping': {
        'ai_tech': 'AI',
        'us_stock': 'US_Stock',
        'life': 'Life',
    },
    'min_bookmarks': 1000,
    'min_thread_length': 5,
    'scan_interval_hours': 1,
    'output_format': 'markdown',
}


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def _resolve_path(value: str | Path) -> Path:
    """Resolve a path, expanding ~ and making it absolute."""
    return Path(value).expanduser().resolve()


def _load_json(path: Path) -> dict:
    """Load JSON from a file, returning empty dict on failure."""
    if not path.exists():
        return {}
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"[X-Insight-Miner] Warning: failed to read {path}: {e}")
        return {}


def _deep_merge(base: dict, overlay: dict) -> dict:
    """Merge overlay into base recursively (overlay takes precedence)."""
    result = base.copy()
    for key, value in overlay.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


# ---------------------------------------------------------------------------
# Configuration resolution
# ---------------------------------------------------------------------------

def _parse_add_category(value: str) -> tuple[str, list[str]]:
    """
    Parse --add-category value in key:value1,value2,... format.
    Returns (category_key, list_of_keywords).
    """
    if ':' not in value:
        raise argparse.ArgumentTypeError(
            f"Invalid --add-category format '{value}'. Expected 'key:kw1,kw2,...'"
        )
    key, keywords_str = value.split(':', 1)
    keywords = [kw.strip() for kw in keywords_str.split(',') if kw.strip()]
    return key.strip(), keywords


def resolve_config(args: argparse.Namespace) -> dict:
    """
    Resolve final configuration with priority:

        CLI args > --config file > workspace config file > DEFAULT_CONFIG

    Paths inside args are already resolved Path objects.
    """
    config: dict = {}

    # 1. Start from default config
    config = DEFAULT_CONFIG.copy()

    # 2. Auto-discover workspace config if --config not explicitly given
    workspace_config_file = args.workspace / 'memory' / 'x-insight-miner-config.json'

    if args.config:
        # User explicitly provided --config; use only that
        file_config = _load_json(args.config)
        config = _deep_merge(config, file_config)
    elif workspace_config_file.exists():
        # No explicit --config; fall back to workspace default
        file_config = _load_json(workspace_config_file)
        config = _deep_merge(config, file_config)

    # 3. CLI overrides (tag_mapping from config preserved unless keywords updated)
    if args.min_bookmarks is not None:
        config['min_bookmarks'] = args.min_bookmarks

    if args.min_thread_length is not None:
        config['min_thread_length'] = args.min_thread_length

    if args.output_format is not None:
        config['output_format'] = args.output_format

    if args.add_category:
        for key, keywords in args.add_category:
            if 'keywords' not in config:
                config['keywords'] = {}
            # Merge keywords for the same key
            existing = config['keywords'].get(key, [])
            config['keywords'][key] = list(dict.fromkeys(existing + keywords))
            # Auto-generate tag name if not in tag_mapping
            if key not in config.get('tag_mapping', {}):
                safe_tag = ''.join(c if c.isalnum() else '_' for c in key)
                config.setdefault('tag_mapping', {})[key] = safe_tag

    # 4. Derive output directories from resolved paths
    config['_workspace'] = args.workspace
    config['_output_dir'] = args.output
    config['_config_file'] = args.config or workspace_config_file

    return config


# ---------------------------------------------------------------------------
# Directories
# ---------------------------------------------------------------------------

def ensure_dirs(config: dict) -> None:
    """Create output directory and all category subdirectories."""
    output_dir: Path = config['_output_dir']
    tag_mapping: dict = config.get('tag_mapping', {})

    output_dir.mkdir(parents=True, exist_ok=True)

    # Create a subdirectory for every tag value
    for tag in tag_mapping.values():
        (output_dir / tag).mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Core functionality stubs
# ---------------------------------------------------------------------------

def search_x_tweets(keywords: list, min_bookmarks: int = 1000) -> list:
    """
    抓取用户 Timeline 新帖
    使用 OpenClaw Managed Browser (openclaw profile)

    使用方式:
    1. browser action=start profile=openclaw
    2. browser action=open targetUrl="https://x.com/home" profile=openclaw
    3. browser action=snapshot targetId=<id>
    """
    print(f"[X-Insight-Miner] 监控模式：抓取 Timeline 新帖")
    print(f"[X-Insight-Miner] 关键词过滤: {keywords}")
    print(f"[X-Insight-Miner] 最低热度: {min_bookmarks}")

    results = []

    # 使用浏览器自动化抓取
    # 1. 启动浏览器 (profile="openclaw")
    # 2. 打开 x.com/home
    # 3. 解析 DOM 获取推文

    print("\n💡 使用 OpenClaw Managed Browser:")
    print("   browser action=start profile=openclaw")
    print("   browser action=open targetUrl=https://x.com/home profile=openclaw")

    return results


def fetch_tweet_with_browser(tweet_url: str) -> dict:
    """
    使用浏览器获取单条推文详情
    """
    # TODO: 使用 browser tool
    # browser action=snapshot url=tweet_url
    pass


def translate_content(text: str) -> str:
    """
    翻译内容为专家级中文
    保留术语，如 Alpha, Zero-shot 等
    """
    # TODO: 接入 LLM API 进行翻译
    # 当前为占位实现
    return text


# ---------------------------------------------------------------------------
# Note generation
# ---------------------------------------------------------------------------

def generate_obsidian_note(data: dict, category: str) -> str:
    """生成 Obsidian 格式笔记"""

    title = data.get('title', 'Untitled')
    author = data.get('author', 'Unknown')
    handle = data.get('handle', '')
    url = data.get('url', '')
    bookmarks = data.get('bookmarks', 0)
    content = data.get('content', '')
    images = data.get('images', [])

    # 生成 frontmatter
    note = f"""---
created: {datetime.now().strftime('%Y-%m-%d')}
source_url: {url}
author: {author}
@{handle}
bookmarks: {bookmarks}
tags:
  - #X_InsightMiner
  - #{category}
---

# {title}

> [!abstract] Monica's Insight
> (一句话犀利点评：关于 {category} 的高热度长文)

## 📌 核心要点 (Key Takeaways)

- 🔹 观点 1: 待提取
- 🔹 观点 2: 待提取

---

## 📖 正文详情

{content}

"""

    # 嵌入图片
    for i, img_url in enumerate(images, 1):
        note += f"\n![配图{i}]({img_url})\n"

    note += f"\n---\n*Original Source: [Link]({url})*"

    return note


def save_note(note: str, category: str, title: str, config: dict) -> Path:
    """保存笔记到对应目录"""
    output_dir: Path = config['_output_dir']

    # Validate category subdirectory exists
    category_dir = output_dir / category
    if not category_dir.is_dir():
        category_dir.mkdir(parents=True, exist_ok=True)

    # 清理文件名
    safe_title = ''.join(c for c in title if c.isalnum() or c in ' -_').strip()[:50]
    filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{safe_title}.md"

    output_path = category_dir / filename
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(note)

    print(f"  ✓ 已保存: {output_path}")
    return output_path


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def cmd_scan(args: argparse.Namespace) -> bool:
    """执行扫描"""
    config = resolve_config(args)
    ensure_dirs(config)

    print("\n" + "=" * 50)
    print("🔍 X-Insight-Miner 开始扫描")
    print("=" * 50 + "\n")
    print(f"   工作空间 : {config['_workspace']}")
    print(f"   配置文件 : {config['_config_file']}")
    print(f"   输出目录  : {config['_output_dir']}")
    print(f"   最低收藏数: {config['min_bookmarks']}")
    print()

    all_results = []

    # 按类别扫描
    for category_key, keywords in config.get('keywords', {}).items():
        tag = config.get('tag_mapping', {}).get(category_key, 'Unknown')
        print(f"\n📂 扫描类别: {tag} ({category_key})")
        print(f"   关键词  : {keywords}")

        results = search_x_tweets(keywords, config['min_bookmarks'])

        for result in results:
            # 翻译内容
            translated = translate_content(result.get('content', ''))
            result['content'] = translated

            # 生成笔记
            note = generate_obsidian_note(result, tag)
            save_note(note, tag, result.get('title', 'Untitled'), config)

        all_results.extend(results)

    print("\n" + "=" * 50)
    print(f"✅ 扫描完成! 共处理 {len(all_results)} 条内容")
    print(f"📁 输出目录: {config['_output_dir']}")
    print("=" * 50 + "\n")

    return True


def cmd_status(args: argparse.Namespace) -> bool:
    """查看状态"""
    config = resolve_config(args)

    print("\n=== X-Insight-Miner 状态 ===\n")
    print(f"   工作空间   : {config['_workspace']}")
    print(f"   配置文件   : {config['_config_file']}")
    print(f"   输出目录    : {config['_output_dir']}")
    print(f"   最低收藏数 : {config['min_bookmarks']}")
    print(f"   最低线程长 : {config['min_thread_length']}")
    print(f"   输出格式   : {config['output_format']}")
    print(f"   关键词分类 : {list(config.get('keywords', {}).keys())}")

    # 统计已处理内容
    output_dir: Path = config['_output_dir']
    tag_mapping: dict = config.get('tag_mapping', {})
    total = 0
    for tag in tag_mapping.values():
        category_dir = output_dir / tag
        count = len(list(category_dir.glob('*.md'))) if category_dir.is_dir() else 0
        print(f"\n   {tag}: {count} 篇")
        total += count

    print(f"\n   总计: {total} 篇\n")

    return True


def cmd_test(args: argparse.Namespace) -> bool:
    """测试模式：打印完整解析后的配置，不保存任何文件。"""
    config = resolve_config(args)

    # Mask private keys for display
    display = {k: v for k, v in config.items() if not k.startswith('_')}

    print("\n🧪 测试模式 — 完整配置（优先级已合并）\n")
    print(f"   配置文件 : {config['_config_file']}")
    print(f"   工作空间  : {config['_workspace']}")
    print(f"   输出目录   : {config['_output_dir']}")
    print(f"   最低收藏数 : {config['min_bookmarks']}")
    print(f"   最低线程长 : {config['min_thread_length']}")
    print(f"   输出格式   : {config['output_format']}")
    print()
    print("--- keywords ---")
    for key, kws in config.get('keywords', {}).items():
        tag = config.get('tag_mapping', {}).get(key, '?')
        print(f"  [{key}]  tag={tag}  keywords={kws}")

    return True


# ---------------------------------------------------------------------------
# CLI argument parsing
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description='X-Insight-Miner: X (Twitter) 洞察挖掘与归档工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Configuration priority (high to low):
  1. CLI arguments (--workspace, --config, --min-bookmarks, ...)
  2. Environment variables (WORKSPACE_DIR, WORKSPACE, OUTPUT_DIR, ...)
  3. Config file (~/.openclaw/workspace/memory/x-insight-miner-config.json)
  4. Built-in defaults

Examples:
  # Use workspace defaults
  python3 x_insight_miner.py scan

  # Override workspace and minimum bookmarks
  python3 x_insight_miner.py scan --workspace ~/my-workspace --min-bookmarks 500

  # Use a custom config file
  python3 x_insight_miner.py test --config /path/to/config.json

  # Add a new keyword category from CLI
  python3 x_insight_miner.py scan --add-category "research:AI,ML,NLP"
""",
    )

    # --- Path options ---
    parser.add_argument(
        '--workspace',
        type=_resolve_path,
        default=Path(os.environ.get(
            'WORKSPACE',
            os.environ.get('WORKSPACE_DIR', '~/.openclaw/workspace'),
        )),
        metavar='DIR',
        help='工作空间根目录 (default: ~/.openclaw/workspace 或 WORKSPACE env var)',
    )
    parser.add_argument(
        '--config',
        type=_resolve_path,
        default=None,
        metavar='FILE',
        help='指定配置文件路径 (default: <workspace>/memory/x-insight-miner-config.json)',
    )
    parser.add_argument(
        '--output',
        type=_resolve_path,
        default=None,          # resolved after --workspace is known
        metavar='DIR',
        help='Obsidian 输出目录 (default: <workspace>/obsidian-output)',
    )

    # --- Keyword / threshold options ---
    parser.add_argument(
        '--keywords-file',
        type=_resolve_path,
        default=None,
        metavar='FILE',
        help='独立关键词 JSON 文件路径（覆盖 config 中的 keywords）',
    )
    parser.add_argument(
        '--min-bookmarks',
        type=int,
        default=None,
        metavar='N',
        help='收藏数阈值 (default: 1000)',
    )
    parser.add_argument(
        '--min-thread-length',
        type=int,
        default=None,
        metavar='N',
        help='线程最小条数 (default: 5)',
    )
    parser.add_argument(
        '--output-format',
        choices=['obsidian', 'markdown', 'json'],
        default=None,
        metavar='FMT',
        help='输出格式 (default: markdown，可选 obsidian/markdown/json)',
    )
    parser.add_argument(
        '--add-category',
        type=_parse_add_category,
        action='append',
        default=[],
        metavar='KEYWORD:kw1,kw2,...',
        help='从命令行追加关键词分类（可多次指定）',
    )

    # --- Commands ---
    parser.add_argument(
        'command',
        choices=['scan', 'status', 'test'],
        default='scan',
        nargs='?',
        help='命令: scan (扫描), status (状态), test (配置测试)',
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    # Resolve --output default relative to --workspace
    if args.output is None:
        args.output = args.workspace / 'obsidian-output'

    if args.command == 'scan':
        success = cmd_scan(args)
    elif args.command == 'status':
        success = cmd_status(args)
    else:  # test
        success = cmd_test(args)

    return 0 if success else 1


if __name__ == '__main__':
    exit(main())
