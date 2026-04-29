---
name: xnews
description: "X (Twitter) AI 日报工具 — 抓取关注账号的推文，用 AI 生成中文摘要并发送邮件。当用户需要获取 X/Twitter 日报、抓取推文摘要、或提到「AI 日报」「推文摘要」「X digest」时使用。"
disable-model-invocation: true
allowed-tools: Bash(python *) Bash(pip install *) Read Write Edit
argument-hint: "[run | setup | add-account <username> | list-accounts]"
---

# X AI 日报工具

自动抓取 X (Twitter) 关注账号的推文，用 Claude AI 生成中文摘要，发送到邮箱。

## 前置准备

使用前需要确认以下依赖和配置：

1. **Python 3.8+** 已安装
2. **安装依赖**：`pip install requests`
3. **配置文件** `config.py` 已创建（见下方 setup 流程）

## 使用方式

根据 `$ARGUMENTS` 执行对应操作：

### `setup`（首次配置）

引导用户完成配置：

1. 复制配置模板：`cp ${CLAUDE_SKILL_DIR}/scripts/config.example.py ${CLAUDE_SKILL_DIR}/scripts/config.py`
2. 逐项询问用户以下信息并填入 config.py：
   - **关注的 X 账号列表**（不含 @，用逗号分隔）
   - **TwitterAPI.io Key**（从 https://twitterapi.io 获取）
   - **Anthropic API Key**（从 https://console.anthropic.com 获取）
   - **Anthropic Base URL**（可选，使用中转服务时填写）
   - **发件 Gmail 地址**
   - **Gmail App Password**（从 https://myaccount.google.com/apppasswords 获取，非登录密码）
   - **收件邮箱地址**
3. 写入配置后确认配置文件已保存

### `run`（运行日报）

执行日报生成和发送：

```bash
cd ${CLAUDE_SKILL_DIR}/scripts && python digest.py
```

运行后向用户报告结果（抓取了多少推文、是否发送成功）。

### `add-account <username>`（添加账号）

读取 `${CLAUDE_SKILL_DIR}/scripts/config.py`，在 accounts 列表中添加新账号，保存文件。

### `list-accounts`（查看账号）

读取 `${CLAUDE_SKILL_DIR}/scripts/config.py`，显示当前关注的所有账号列表。

### 无参数或其他

显示帮助信息，列出可用的子命令。

## 工作原理

1. 通过 TwitterAPI.io 抓取关注账号的最新推文
2. 调用 Claude API 将推文内容生成中文摘要
3. 通过 Gmail SMTP 将摘要以 HTML 邮件形式发送

## 相关文件

- [config.example.py](scripts/config.example.py) — 配置模板
- [digest.py](scripts/digest.py) — 主程序脚本
