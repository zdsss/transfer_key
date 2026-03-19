#!/bin/bash

# Claude Code API Key 管理器
# 用途：在启动 Claude Code 前快速切换 API key
#
# 用法：
#   ./claude-key-selector.sh          # 交互式选择
#   ./claude-key-selector.sh list     # 列出所有 key
#   ./claude-key-selector.sh show     # 显示当前配置
#   ./claude-key-selector.sh <名称>   # 直接切换到指定 key

SETTINGS_FILE="$HOME/.claude/settings.json"
# 脚本同目录下的 keys 配置文件
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KEYS_FILE="$SCRIPT_DIR/claude-keys.conf"

# 颜色
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

# ============================================================
# 工具函数
# ============================================================

# 获取当前配置
get_current() {
    if [ ! -f "$SETTINGS_FILE" ]; then
        echo ""
        return
    fi
    if command -v jq &>/dev/null; then
        jq -r '.env.ANTHROPIC_AUTH_TOKEN // ""' "$SETTINGS_FILE"
    else
        grep -o '"ANTHROPIC_AUTH_TOKEN": "[^"]*"' "$SETTINGS_FILE" | cut -d'"' -f4
    fi
}

get_current_url() {
    if [ ! -f "$SETTINGS_FILE" ]; then
        echo ""
        return
    fi
    if command -v jq &>/dev/null; then
        jq -r '.env.ANTHROPIC_BASE_URL // ""' "$SETTINGS_FILE"
    else
        grep -o '"ANTHROPIC_BASE_URL": "[^"]*"' "$SETTINGS_FILE" | cut -d'"' -f4
    fi
}

# 显示当前配置
show_current() {
    local cur_key
    local cur_url
    cur_key=$(get_current)
    cur_url=$(get_current_url)
    echo -e "${YELLOW}当前配置：${NC}"
    if [ -n "$cur_key" ]; then
        echo -e "  Key:      ${cur_key:0:12}...${cur_key: -4}"
        echo -e "  Base URL: $cur_url"
    else
        echo "  (未设置)"
    fi
    echo ""
}

# 读取 keys 配置文件（跳过注释和空行）
read_keys() {
    if [ ! -f "$KEYS_FILE" ]; then
        echo -e "${RED}错误：找不到 keys 配置文件: $KEYS_FILE${NC}" >&2
        echo -e "请创建 claude-keys.conf 并添加 key 配置。" >&2
        exit 1
    fi
    grep -v '^#' "$KEYS_FILE" | grep -v '^[[:space:]]*$'
}

# 更新 settings.json 中的 key 和 URL
update_settings() {
    local new_key="$1"
    local new_url="$2"

    if [ ! -f "$SETTINGS_FILE" ]; then
        echo -e "${RED}错误：设置文件不存在: $SETTINGS_FILE${NC}"
        exit 1
    fi

    local tmp="${SETTINGS_FILE}.tmp"

    if command -v jq &>/dev/null; then
        if [ -n "$new_url" ]; then
            jq --arg k "$new_key" --arg u "$new_url" \
               '.env.ANTHROPIC_AUTH_TOKEN = $k | .env.ANTHROPIC_BASE_URL = $u' \
               "$SETTINGS_FILE" > "$tmp" && mv "$tmp" "$SETTINGS_FILE"
        else
            jq --arg k "$new_key" \
               '.env.ANTHROPIC_AUTH_TOKEN = $k' \
               "$SETTINGS_FILE" > "$tmp" && mv "$tmp" "$SETTINGS_FILE"
        fi
    else
        # fallback: sed（不够健壮，但在没有 jq 时可用）
        cp "$SETTINGS_FILE" "${SETTINGS_FILE}.backup"
        sed -i "s|\"ANTHROPIC_AUTH_TOKEN\": \"[^\"]*\"|\"ANTHROPIC_AUTH_TOKEN\": \"$new_key\"|g" "$SETTINGS_FILE"
        if [ -n "$new_url" ]; then
            sed -i "s|\"ANTHROPIC_BASE_URL\": \"[^\"]*\"|\"ANTHROPIC_BASE_URL\": \"$new_url\"|g" "$SETTINGS_FILE"
        fi
    fi
}

# ============================================================
# 命令处理
# ============================================================

# 显示帮助
show_help() {
    echo -e "${BLUE}Claude Code API Key 管理器${NC}"
    echo ""
    echo "用法："
    echo "  $0              交互式选择 key"
    echo "  $0 list         列出所有配置的 key"
    echo "  $0 show         显示当前使用的 key"
    echo "  $0 <名称>       直接切换到指定名称的 key"
    echo "  $0 help         显示此帮助"
    echo ""
    echo "keys 配置文件：$KEYS_FILE"
    echo "Claude 设置文件：$SETTINGS_FILE"
}

# 列出所有 key
cmd_list() {
    echo -e "${BLUE}=== 已配置的 API Keys ===${NC}\n"
    show_current

    local cur_key
    cur_key=$(get_current)
    local i=1

    while IFS='|' read -r name key url; do
        name=$(echo "$name" | xargs)  # trim
        key=$(echo "$key" | xargs)
        url=$(echo "$url" | xargs)
        local marker=""
        if [ "$key" = "$cur_key" ]; then
            marker=" ${GREEN}← 当前${NC}"
        fi
        echo -e "  $i) ${CYAN}$name${NC}${marker}"
        echo -e "     Key: ${key:0:12}...${key: -4}"
        if [ -n "$url" ]; then
            echo -e "     URL: $url"
        fi
        echo ""
        ((i++))
    done < <(read_keys)
}

# 直接按名称切换
cmd_switch_by_name() {
    local target_name="$1"
    local found=0

    while IFS='|' read -r name key url; do
        name=$(echo "$name" | xargs)
        key=$(echo "$key" | xargs)
        url=$(echo "$url" | xargs)
        if [ "$name" = "$target_name" ]; then
            update_settings "$key" "$url"
            echo -e "${GREEN}✓ 已切换到：$name${NC}"
            echo -e "  Key: ${key:0:12}...${key: -4}"
            [ -n "$url" ] && echo -e "  URL: $url"
            found=1
            break
        fi
    done < <(read_keys)

    if [ $found -eq 0 ]; then
        echo -e "${RED}错误：未找到名称为「$target_name」的 key${NC}"
        echo ""
        cmd_list
        exit 1
    fi
}

# 交互式选择
cmd_interactive() {
    echo -e "${BLUE}=== Claude Code API Key 选择器 ===${NC}\n"
    show_current

    # 读取所有 key 到数组
    local names=()
    local keys=()
    local urls=()

    while IFS='|' read -r name key url; do
        names+=("$(echo "$name" | xargs)")
        keys+=("$(echo "$key" | xargs)")
        urls+=("$(echo "$url" | xargs)")
    done < <(read_keys)

    if [ ${#names[@]} -eq 0 ]; then
        echo -e "${RED}没有找到任何 key 配置${NC}"
        echo "请编辑 $KEYS_FILE 添加配置"
        exit 1
    fi

    local cur_key
    cur_key=$(get_current)

    echo "请选择要使用的 API key："
    local i
    for i in "${!names[@]}"; do
        local marker=""
        if [ "${keys[$i]}" = "$cur_key" ]; then
            marker=" ${GREEN}(当前)${NC}"
        fi
        echo -e "  $((i+1))) ${CYAN}${names[$i]}${NC}${marker}"
    done
    echo "  0) 取消"
    echo ""

    read -p "请输入选项 (0-${#names[@]}): " choice

    if ! [[ "$choice" =~ ^[0-9]+$ ]]; then
        echo -e "${YELLOW}已取消${NC}"
        exit 0
    fi

    if [ "$choice" -eq 0 ]; then
        echo -e "${YELLOW}已取消${NC}"
        exit 0
    fi

    if [ "$choice" -lt 1 ] || [ "$choice" -gt "${#names[@]}" ]; then
        echo -e "${RED}无效的选项${NC}"
        exit 1
    fi

    local idx=$((choice-1))
    local sel_name="${names[$idx]}"
    local sel_key="${keys[$idx]}"
    local sel_url="${urls[$idx]}"

    update_settings "$sel_key" "$sel_url"

    echo ""
    echo -e "${GREEN}✓ 已切换到：$sel_name${NC}"
    echo -e "  Key: ${sel_key:0:12}...${sel_key: -4}"
    [ -n "$sel_url" ] && echo -e "  URL: $sel_url"
    echo ""
    echo -e "${BLUE}现在可以运行 'claude' 启动 Claude Code${NC}"
}

# ============================================================
# 主入口
# ============================================================

case "${1:-}" in
    help|--help|-h)
        show_help
        ;;
    list|ls)
        cmd_list
        ;;
    show|status)
        show_current
        ;;
    "")
        cmd_interactive
        ;;
    *)
        cmd_switch_by_name "$1"
        ;;
esac
