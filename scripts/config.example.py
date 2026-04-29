# ============================================================
#  X AI 日报配置文件
#  复制此文件为 config.py 并填写以下信息
#  cp config.example.py config.py
# ============================================================

CONFIG = {

    # ── 关注的 X 账号列表（不含 @ 符号）──────────────────────
    "accounts": [
        "sama",           # Sam Altman
        "karpathy",       # Andrej Karpathy
        "ylecun",         # Yann LeCun
        "AnthropicAI",
        "openAI",
        # 在这里添加更多账号 ↓
    ],

    # ── TwitterAPI.io Key ────────────────────────────────────
    # 申请地址：https://twitterapi.io
    "twitterapi_key": "YOUR_TWITTERAPI_KEY",

    # ── Anthropic API Key ────────────────────────────────────
    # 申请地址：https://console.anthropic.com/
    "anthropic_api_key": "YOUR_ANTHROPIC_API_KEY",

    # ── 自定义 API 接口地址（使用中转服务时填写，否则留空）───
    "anthropic_base_url": "",

    # ── 邮件配置（推荐使用 Gmail）────────────────────────────
    "email": {
        # 发件人 Gmail 地址
        "sender": "your-email@gmail.com",

        # Gmail App Password（非登录密码！）
        # 获取方式：Google账号 → 安全 → 两步验证 → 应用专用密码
        # 地址：https://myaccount.google.com/apppasswords
        "app_password": "YOUR_APP_PASSWORD",

        # 收件邮箱（可以是同一个 Gmail 或其他邮箱）
        "recipient": "your-email@gmail.com",
    },
}
