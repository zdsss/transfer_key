# Claude Code API Key 快速切换工具

在启动 Claude Code 前快速切换 API key 和 Base URL，支持多账号管理。

## 文件说明

| 文件 | 用途 |
|------|------|
| `claude-key-selector.py` | Python 版本（**推荐**，跨平台，带彩色输出） |
| `claude-key-selector-simple.py` | Python 简化版（无颜色，兼容所有终端） |
| `claude-key-selector.sh` | Bash 版本（Git Bash / Linux / macOS） |
| `claude-key-selector.ps1` | PowerShell 版本 |
| `ckey.bat` | Windows 批处理启动器（调用 Python 版本） |
| `setup-windows-terminal.ps1` | Windows Terminal 一键配置脚本 |
| `claude-keys.conf` | API keys 配置文件（敏感信息，已 gitignore） |
| `claude-keys.conf.example` | 配置文件模板 |

## 快速开始

### 第一步：配置 API Keys

复制模板并编辑：

```
# 格式：名称|API_KEY|BASE_URL
# BASE_URL 可留空，留空则不修改该字段

MY|sk-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx|https://your-proxy.com
官方 API|sk-ant-api03-xxxx|https://api.anthropic.com
备用账号|sk-ant-api03-yyyy|
```

### 第二步：使用

```bash
# 交互式选择
python claude-key-selector.py

# 查看当前配置
python claude-key-selector.py show

# 列出所有 keys
python claude-key-selector.py list

# 直接切换到指定 key
python claude-key-selector.py MY
```

Windows CMD / PowerShell 也可以用批处理文件：

```cmd
ckey.bat
ckey.bat show
ckey.bat list
ckey.bat MY
```

## 全局快捷命令配置

### Git Bash

在 `~/.bashrc` 中添加：

```bash
alias ckey='python D:/Program/tools/transfer_key/claude-key-selector.py'
```

重新加载：

```bash
source ~/.bashrc
```

### PowerShell

在 PowerShell Profile 中添加（`notepad $PROFILE`）：

```powershell
function ckey {
    python D:\Program\tools\transfer_key\claude-key-selector.py $args
}
```

若提示执行策略错误，先运行：

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

也可以用 `setup-windows-terminal.ps1` 一键完成上述配置：

```powershell
.\setup-windows-terminal.ps1
```

## 命令参考

```bash
ckey              # 交互式选择 API key
ckey show         # 查看当前使用的 key
ckey list         # 列出所有配置的 keys
ckey <名称>       # 直接切换到指定 key
ckey help         # 显示帮助
```

典型工作流：

```bash
ckey show         # 确认当前 key
ckey MY           # 切换到目标 key
claude            # 启动 Claude Code
```

## 工作原理

脚本修改 `~/.claude/settings.json` 中的以下字段：

```json
{
  "env": {
    "ANTHROPIC_AUTH_TOKEN": "<API key>",
    "ANTHROPIC_BASE_URL": "<Base URL>"
  }
}
```

每次修改前自动备份到 `settings.json.backup`。

## 安全注意事项

- `claude-keys.conf` 包含敏感信息，已加入 `.gitignore`，**不会被提交到 git**
- 建议设置文件权限：`chmod 600 claude-keys.conf`（Linux/macOS）
- 定期更换 API keys

## 依赖要求

- **Python 版本**：Python 3.6+，仅使用标准库，无需额外安装
- **Bash 版本**：推荐安装 `jq`（`apt install jq` / `brew install jq`），无 jq 时使用 sed 作为备选

## 故障排除

| 问题 | 解决方法 |
|------|----------|
| 找不到配置文件 | 确保 `claude-keys.conf` 与脚本在同一目录 |
| 切换后未生效 | 完全退出 Claude Code 后再重新启动 |
| Python 未找到 | 安装 Python 并确保已加入 PATH，用 `python --version` 验证 |
| Windows CMD 中文乱码 | 运行 `chcp 65001` 切换 UTF-8 编码 |
| 彩色版本显示异常 | 改用 `claude-key-selector-simple.py` |
| Bash 权限错误 | 运行 `chmod +x claude-key-selector.sh` |
| PowerShell 执行策略错误 | 运行 `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` |
