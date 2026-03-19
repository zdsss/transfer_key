#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code API Key Selector - Simple Version (No Colors)
简化版本，无颜色输出，适用于所有终端
"""

import json
import sys
from pathlib import Path

# 配置文件路径
SETTINGS_FILE = Path.home() / ".claude" / "settings.json"
SCRIPT_DIR = Path(__file__).parent
KEYS_FILE = SCRIPT_DIR / "claude-keys.conf"

def get_current_config():
    """获取当前配置"""
    if not SETTINGS_FILE.exists():
        return {"key": "", "url": ""}
    try:
        with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
            settings = json.load(f)
            return {
                "key": settings.get("env", {}).get("ANTHROPIC_AUTH_TOKEN", ""),
                "url": settings.get("env", {}).get("ANTHROPIC_BASE_URL", "")
            }
    except:
        return {"key": "", "url": ""}

def show_current():
    """显示当前配置"""
    print("\n当前配置：")
    current = get_current_config()
    if current["key"]:
        key_preview = current["key"][:12] + "..." + current["key"][-4:]
        print(f"  Key:      {key_preview}")
        print(f"  Base URL: {current['url']}")
    else:
        print("  (未设置)")
    print()

def read_keys_config():
    """读取 keys 配置文件"""
    if not KEYS_FILE.exists():
        print(f"错误：找不到配置文件 {KEYS_FILE}")
        print("请创建 claude-keys.conf 文件并添加 key 配置")
        sys.exit(1)
    keys = []
    try:
        with open(KEYS_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    parts = line.split('|')
                    if len(parts) >= 2:
                        keys.append({
                            "name": parts[0].strip(),
                            "key": parts[1].strip(),
                            "url": parts[2].strip() if len(parts) >= 3 else ""
                        })
    except Exception as e:
        print(f"读取配置文件失败: {e}")
        sys.exit(1)
    return keys

def update_settings(new_key, new_url):
    """更新配置文件"""
    if not SETTINGS_FILE.exists():
        print(f"错误：设置文件不存在 {SETTINGS_FILE}")
        sys.exit(1)
    try:
        backup_file = SETTINGS_FILE.with_suffix('.json.backup')
        with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
            settings = json.load(f)
        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)
        settings["env"]["ANTHROPIC_AUTH_TOKEN"] = new_key
        if new_url:
            settings["env"]["ANTHROPIC_BASE_URL"] = new_url
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)
        print("\n✓ 配置已更新")
    except Exception as e:
        print(f"错误：更新配置失败 - {e}")
        sys.exit(1)

def show_list():
    """列出所有 keys"""
    print("\n=== 已配置的 API Keys ===")
    show_current()
    keys = read_keys_config()
    current = get_current_config()
    for i, key in enumerate(keys, 1):
        marker = " <- 当前" if key["key"] == current["key"] else ""
        print(f"  {i}) {key['name']}{marker}")
        key_preview = key["key"][:12] + "..." + key["key"][-4:]
        print(f"     Key: {key_preview}")
        if key["url"]:
            print(f"     URL: {key['url']}")
        print()

def switch_by_name(target_name):
    """按名称切换"""
    keys = read_keys_config()
    for key in keys:
        if key["name"] == target_name:
            update_settings(key["key"], key["url"])
            print(f"\n✓ 已切换到：{key['name']}")
            key_preview = key["key"][:12] + "..." + key["key"][-4:]
            print(f"  Key: {key_preview}")
            if key["url"]:
                print(f"  URL: {key['url']}")
            return
    print(f"错误：未找到名称为「{target_name}」的 key")
    show_list()
    sys.exit(1)

def start_interactive():
    """交互式选择"""
    print("\n=== Claude Code API Key 选择器 ===")
    show_current()
    keys = read_keys_config()
    if not keys:
        print("没有找到任何 key 配置")
        print(f"请编辑 {KEYS_FILE} 添加配置")
        sys.exit(1)
    current = get_current_config()
    print("请选择要使用的 API key：")
    for i, key in enumerate(keys, 1):
        marker = " (当前)" if key["key"] == current["key"] else ""
        print(f"  {i}) {key['name']}{marker}")
    print("  0) 取消\n")
    try:
        choice = input(f"请输入选项 (0-{len(keys)}): ").strip()
        if not choice.isdigit():
            print("已取消")
            sys.exit(0)
        choice_num = int(choice)
        if choice_num == 0:
            print("已取消")
            sys.exit(0)
        if choice_num < 1 or choice_num > len(keys):
            print("无效的选项")
            sys.exit(1)
        selected = keys[choice_num - 1]
        print(f"\n已选择：{selected['name']}")
        key_preview = selected["key"][:12] + "..." + selected["key"][-4:]
        print(f"  Key: {key_preview}")
        if selected["url"]:
            print(f"  URL: {selected['url']}")
        update_settings(selected["key"], selected["url"])
        print()
        start_claude = input("是否立即启动 Claude Code? (y/n): ").strip().lower()
        if start_claude in ['y', 'yes']:
            print("\n正在启动 Claude Code...\n")
            import os
            os.system("claude")
        else:
            print("\n配置已更新，可以手动运行 'claude' 启动")
    except KeyboardInterrupt:
        print("\n\n已取消")
        sys.exit(0)

def show_help():
    """显示帮助"""
    print("\nClaude Code API Key 管理器\n")
    print("用法：")
    print("  python claude-key-selector-simple.py              交互式选择 key")
    print("  python claude-key-selector-simple.py list         列出所有配置的 key")
    print("  python claude-key-selector-simple.py show         显示当前使用的 key")
    print("  python claude-key-selector-simple.py <名称>       直接切换到指定名称的 key")
    print("  python claude-key-selector-simple.py help         显示此帮助")
    print(f"\nkeys 配置文件：{KEYS_FILE}")
    print(f"Claude 设置文件：{SETTINGS_FILE}\n")

def main():
    """主程序"""
    if len(sys.argv) == 1:
        start_interactive()
    else:
        command = sys.argv[1].lower()
        if command in ['help', '--help', '-h']:
            show_help()
        elif command in ['list', 'ls']:
            show_list()
        elif command in ['show', 'current']:
            show_current()
        else:
            switch_by_name(sys.argv[1])

if __name__ == "__main__":
    main()
