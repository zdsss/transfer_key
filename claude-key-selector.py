#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code API Key Selector - Python Version
跨平台的 API Key 管理工具
"""

import json
import os
import sys
from pathlib import Path

# 配置文件路径
SETTINGS_FILE = Path.home() / ".claude" / "settings.json"
SCRIPT_DIR = Path(__file__).parent
KEYS_FILE = SCRIPT_DIR / "claude-keys.conf"

# 启用 Windows 终端颜色支持
if sys.platform == 'win32':
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
    except:
        pass

# 颜色代码
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    NC = '\033[0m'  # No Color

def print_color(text, color=Colors.NC):
    """打印彩色文本"""
    print(f"{color}{text}{Colors.NC}")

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
    except Exception as e:
        print_color(f"读取配置失败: {e}", Colors.RED)
        return {"key": "", "url": ""}

def show_current():
    """显示当前配置"""
    print_color("当前配置：", Colors.YELLOW)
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
        print_color(f"错误：找不到配置文件 {KEYS_FILE}", Colors.RED)
        print("请创建 claude-keys.conf 文件并添加 key 配置")
        sys.exit(1)

    keys = []
    try:
        with open(KEYS_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # 跳过注释和空行
                if line and not line.startswith('#'):
                    parts = line.split('|')
                    if len(parts) >= 2:
                        keys.append({
                            "name": parts[0].strip(),
                            "key": parts[1].strip(),
                            "url": parts[2].strip() if len(parts) >= 3 else ""
                        })
    except Exception as e:
        print_color(f"读取配置文件失败: {e}", Colors.RED)
        sys.exit(1)

    return keys

def update_settings(new_key, new_url):
    """更新配置文件"""
    if not SETTINGS_FILE.exists():
        print_color(f"错误：设置文件不存在 {SETTINGS_FILE}", Colors.RED)
        sys.exit(1)

    try:
        # 备份
        backup_file = SETTINGS_FILE.with_suffix('.json.backup')
        with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
            settings = json.load(f)

        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)

        # 更新
        settings["env"]["ANTHROPIC_AUTH_TOKEN"] = new_key
        if new_url:
            settings["env"]["ANTHROPIC_BASE_URL"] = new_url

        # 保存
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)

        print()
        print_color("✓ 配置已更新", Colors.GREEN)
    except Exception as e:
        print_color(f"错误：更新配置失败 - {e}", Colors.RED)
        sys.exit(1)

def show_list():
    """列出所有 keys"""
    print_color("=== 已配置的 API Keys ===", Colors.BLUE)
    print()
    show_current()

    keys = read_keys_config()
    current = get_current_config()

    for i, key in enumerate(keys, 1):
        marker = " <- 当前" if key["key"] == current["key"] else ""
        if marker:
            print_color(f"  {i}) {key['name']}{marker}", Colors.GREEN)
        else:
            print_color(f"  {i}) {key['name']}", Colors.CYAN)
        key_preview = key["key"][:12] + "..." + key["key"][-4:]
        print(f"     Key: {key_preview}")
        if key["url"]:
            print(f"     URL: {key['url']}")
        print()

def switch_by_name(target_name):
    """按名称切换"""
    keys = read_keys_config()
    found = False

    for key in keys:
        if key["name"] == target_name:
            update_settings(key["key"], key["url"])
            print()
            print_color(f"✓ 已切换到：{key['name']}", Colors.GREEN)
            key_preview = key["key"][:12] + "..." + key["key"][-4:]
            print(f"  Key: {key_preview}")
            if key["url"]:
                print(f"  URL: {key['url']}")
            found = True
            break

    if not found:
        print_color(f"错误：未找到名称为「{target_name}」的 key", Colors.RED)
        print()
        show_list()
        sys.exit(1)

def start_interactive():
    """交互式选择"""
    print()
    print_color("=== Claude Code API Key 选择器 ===", Colors.BLUE)
    print()
    show_current()

    keys = read_keys_config()

    if not keys:
        print_color("没有找到任何 key 配置", Colors.RED)
        print(f"请编辑 {KEYS_FILE} 添加配置")
        sys.exit(1)

    current = get_current_config()

    print("请选择要使用的 API key：")
    for i, key in enumerate(keys, 1):
        marker = " (当前)" if key["key"] == current["key"] else ""
        if marker:
            print_color(f"  {i}) {key['name']}{marker}", Colors.GREEN)
        else:
            print_color(f"  {i}) {key['name']}", Colors.CYAN)
    print("  0) 取消")
    print()

    try:
        choice = input(f"请输入选项 (0-{len(keys)}): ").strip()

        if not choice.isdigit():
            print_color("已取消", Colors.YELLOW)
            sys.exit(0)

        choice_num = int(choice)

        if choice_num == 0:
            print_color("已取消", Colors.YELLOW)
            sys.exit(0)

        if choice_num < 1 or choice_num > len(keys):
            print_color("无效的选项", Colors.RED)
            sys.exit(1)

        selected = keys[choice_num - 1]

        print()
        print_color(f"已选择：{selected['name']}", Colors.GREEN)
        key_preview = selected["key"][:12] + "..." + selected["key"][-4:]
        print(f"  Key: {key_preview}")
        if selected["url"]:
            print(f"  URL: {selected['url']}")

        update_settings(selected["key"], selected["url"])

        print()
        start_claude = input("是否立即启动 Claude Code? (y/n): ").strip().lower()

        if start_claude in ['y', 'yes']:
            print()
            print_color("正在启动 Claude Code...", Colors.GREEN)
            print()
            os.system("claude")
        else:
            print()
            print_color("配置已更新，可以手动运行 'claude' 启动", Colors.BLUE)

    except KeyboardInterrupt:
        print()
        print()
        print_color("已取消", Colors.YELLOW)
        sys.exit(0)
    except Exception as e:
        print()
        print_color(f"错误: {e}", Colors.RED)
        sys.exit(1)

def show_help():
    """显示帮助"""
    print()
    print_color("Claude Code API Key 管理器", Colors.BLUE)
    print()
    print("用法：")
    print("  python claude-key-selector.py              交互式选择 key")
    print("  python claude-key-selector.py list         列出所有配置的 key")
    print("  python claude-key-selector.py show         显示当前使用的 key")
    print("  python claude-key-selector.py <名称>       直接切换到指定名称的 key")
    print("  python claude-key-selector.py help         显示此帮助")
    print()
    print(f"keys 配置文件：{KEYS_FILE}")
    print(f"Claude 设置文件：{SETTINGS_FILE}")
    print()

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
