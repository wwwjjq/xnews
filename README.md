# X AI 日报 — Claude Code Skill

每天自动抓取 X (Twitter) 关注账号的推文，用 Claude AI 生成中文摘要，发送到你的邮箱。

打包为 [Claude Code Skill](https://code.claude.com/docs/en/skills)，安装后可在 Claude Code 中通过 `/xnews` 直接使用。

---

## 安装

### 方式一：作为 Claude Code Skill 安装（推荐）

```bash
# 克隆到个人 skills 目录
git clone https://github.com/YOUR_USERNAME/xnews.git ~/.claude/skills/xnews
```

安装后在 Claude Code 中运行：

```
/xnews setup     # 首次配置（交互式引导填写 API Key 等）
/xnews run       # 运行日报
```

### 方式二：独立运行

```bash
git clone https://github.com/YOUR_USERNAME/xnews.git
cd xnews/scripts
pip install -r ../requirements.txt
cp config.example.py config.py
# 编辑 config.py 填写你的配置
python digest.py
```

---

## 使用说明（Claude Code Skill 模式）

| 命令 | 说明 |
|------|------|
| `/xnews setup` | 交互式配置向导，引导你填写所有必要的 API Key 和邮箱信息 |
| `/xnews run` | 抓取推文 + AI 摘要 + 发送邮件 |
| `/xnews add-account karpathy` | 添加新的关注账号 |
| `/xnews list-accounts` | 查看当前关注的账号列表 |

---

## 配置项

| 配置项 | 说明 | 获取方式 |
|--------|------|----------|
| `accounts` | 关注的 X 账号列表 | 填写用户名（不含 @） |
| `twitterapi_key` | TwitterAPI.io 密钥 | [twitterapi.io](https://twitterapi.io) |
| `anthropic_api_key` | Claude API 密钥 | [console.anthropic.com](https://console.anthropic.com/) |
| `anthropic_base_url` | API 中转地址（可选） | 使用中转服务时填写 |
| `email.sender` | 发件 Gmail 地址 | 你的 Gmail |
| `email.app_password` | Gmail 应用专用密码 | [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) |
| `email.recipient` | 收件邮箱 | 任意邮箱地址 |

### 获取 Gmail App Password

1. 打开 https://myaccount.google.com/apppasswords
2. 选择「邮件」 → 选择设备 → 生成
3. 复制 16 位密码填入配置

---

## 文件结构

```
xnews/
├── SKILL.md                    # Claude Code Skill 定义
├── scripts/
│   ├── digest.py               # 主程序
│   └── config.example.py       # 配置模板
├── requirements.txt            # Python 依赖
├── .gitignore
└── README.md
```

---

## 工作原理

1. 通过 [TwitterAPI.io](https://twitterapi.io) 抓取关注账号的最新推文
2. 调用 Claude API 生成中文日报摘要
3. 通过 Gmail SMTP 发送 HTML 格式邮件

---

## 注意事项

- 需要 Python 3.8+ 和 `requests` 库
- Claude API 每次调用约消耗 0.01-0.03 USD
- `config.py` 包含敏感信息，已被 `.gitignore` 排除，**不会被提交到 Git**
- 建议先运行 `/xnews setup` 完成配置，再运行 `/xnews run` 测试

---

## License

MIT
