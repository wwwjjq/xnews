#!/usr/bin/env python3
"""
X (Twitter) AI 日报摘要工具
每天自动抓取关注账号的推文，用 Claude AI 生成中文摘要，发送到邮箱
数据源：TwitterAPI.io
"""

import time
import smtplib
import requests
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from config import CONFIG

# ── 抓取推文 ──────────────────────────────────────────────────────────────────

def fetch_tweets_for_account(username: str, max_tweets: int = 20) -> list[dict]:
    """通过 TwitterAPI.io 抓取账号最新推文"""
    url = "https://api.twitterapi.io/twitter/user/last_tweets"
    headers = {
        "X-API-Key": CONFIG["twitterapi_key"],
        "Content-Type": "application/json",
    }
    params = {
        "userName": username,
        "count": max_tweets,
    }

    try:
        resp = requests.get(url, headers=headers, params=params, timeout=15)
        if resp.status_code != 200:
            print(f"  ❌ @{username}: HTTP {resp.status_code} — {resp.text[:200]}")
            return []

        data = resp.json()

        # 实际结构：data.tweets 数组
        tweets_raw = data.get("data", {}).get("tweets", [])

        tweets = []
        for t in tweets_raw:
            text = t.get("text", "").strip()
            # 过滤转推、过短内容
            if text.startswith("RT @") or len(text) < 10:
                continue
            tweets.append({
                "author": username,
                "text": text,
                "date": t.get("createdAt", datetime.now().strftime("%Y-%m-%d")),
                "likes": t.get("likeCount", 0),
                "retweets": t.get("retweetCount", 0),
                "views": t.get("viewCount", 0),
                "url": t.get("url", ""),
            })

        print(f"  ✅ @{username}: 获取到 {len(tweets)} 条推文")
        return tweets[:max_tweets]

    except Exception as e:
        print(f"  ❌ @{username}: 请求失败 — {e}")
        return []


# ── Claude AI 摘要 ─────────────────────────────────────────────────────────────

def generate_summary(accounts_tweets: dict[str, list[dict]]) -> str:
    """调用 Claude API 生成中文摘要"""

    # 构建输入文本（含互动数据）
    sections = []
    for username, tweets in accounts_tweets.items():
        if not tweets:
            continue
        tweet_texts = "\n".join(
            f"- [{t.get('likes',0)}赞/{t.get('views',0)}浏览] {t['text']}"
            for t in tweets[:15]
        )
        sections.append(f"【@{username}】\n{tweet_texts}")

    if not sections:
        return "今日没有抓取到任何推文内容。"

    all_content = "\n\n".join(sections)
    today = datetime.now().strftime("%Y年%m月%d日")

    prompt = f"""以下是 {today} 从 X (Twitter) 上抓取的推文内容，每条推文附有点赞数和浏览量，请为我生成一份简洁的中文日报摘要。

要求：
1. 整体用 2-4 句话概括其今日重点内容，加一个"⭐ 今日亮点"小节，总结最值得关注的 2-3 条内容
2. 优先关注点赞数和浏览量高的推文，这些往往更重要
3. 提炼关键信息、观点或事件，去除重复和无意义内容
4. 语言简洁专业，适合快速阅读


推文内容：
{all_content}
"""

    base_url = CONFIG.get("anthropic_base_url", "https://api.anthropic.com").rstrip("/")
    response = requests.post(
        f"{base_url}/v1/messages",
        headers={
            "x-api-key": CONFIG["anthropic_api_key"],
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 2000,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=60,
    )

    if response.status_code != 200:
        raise RuntimeError(f"Claude API 错误: {response.status_code} {response.text}")

    data = response.json()
    return data["content"][0]["text"]


# ── 发送邮件 ──────────────────────────────────────────────────────────────────

def build_email_html(summary: str, accounts: list[str]) -> str:
    """生成好看的 HTML 邮件"""
    today = datetime.now().strftime("%Y年%m月%d日 %A")
    accounts_str = "、".join(f"@{a}" for a in accounts)

    # 将摘要文本转为 HTML（处理换行和标题）
    lines = summary.split("\n")
    html_lines = []
    for line in lines:
        line = line.strip()
        if not line:
            html_lines.append("<br>")
        elif line.startswith("【") and line.endswith("】"):
            html_lines.append(f'<h3 style="color:#1da1f2;margin:20px 0 8px;">{line}</h3>')
        elif line.startswith("**今日亮点") or line.startswith("今日亮点"):
            html_lines.append(f'<h3 style="color:#e0245e;margin:24px 0 8px;">⭐ {line.strip("*").strip()}</h3>')
        elif line.startswith("- ") or line.startswith("• "):
            html_lines.append(f'<p style="margin:4px 0 4px 12px;">• {line[2:]}</p>')
        else:
            html_lines.append(f'<p style="margin:6px 0;">{line}</p>')

    body_html = "\n".join(html_lines)

    return f"""<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
</head>
<body style="margin:0;padding:0;background:#f0f2f5;font-family:'PingFang SC','Hiragino Sans GB',sans-serif;">
  <div style="max-width:640px;margin:32px auto;background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 4px 24px rgba(0,0,0,0.08);">

    <!-- Header -->
    <div style="background:linear-gradient(135deg,#1da1f2 0%,#0d8ecf 100%);padding:32px 36px 28px;">
      <div style="font-size:13px;color:rgba(255,255,255,0.75);letter-spacing:2px;text-transform:uppercase;margin-bottom:8px;">Daily X Digest</div>
      <div style="font-size:26px;font-weight:700;color:#fff;margin-bottom:6px;">📰 今日推文摘要</div>
      <div style="font-size:14px;color:rgba(255,255,255,0.85);">{today}</div>
    </div>

    <!-- Tracked accounts -->
    <div style="background:#f8fafc;padding:14px 36px;border-bottom:1px solid #e8ecf0;">
      <span style="font-size:12px;color:#8899a6;">追踪账号：</span>
      <span style="font-size:12px;color:#657786;">{accounts_str}</span>
    </div>

    <!-- Body -->
    <div style="padding:28px 36px 36px;line-height:1.8;color:#333;font-size:15px;">
      {body_html}
    </div>

    <!-- Footer -->
    <div style="background:#f8fafc;border-top:1px solid #e8ecf0;padding:16px 36px;text-align:center;">
      <p style="margin:0;font-size:12px;color:#aab8c2;">由 X AI 日报工具自动生成 · Powered by Claude AI</p>
    </div>
  </div>
</body>
</html>"""


def send_email(subject: str, html_body: str):
    """通过 Gmail SMTP 发送邮件"""
    cfg = CONFIG["email"]

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = cfg["sender"]
    msg["To"] = cfg["recipient"]
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(cfg["sender"], cfg["app_password"])
        server.sendmail(cfg["sender"], cfg["recipient"], msg.as_string())

    print(f"✅ 邮件已发送至 {cfg['recipient']}")


# ── 主流程 ────────────────────────────────────────────────────────────────────

def run():
    print(f"\n{'='*50}")
    print(f"🚀 X AI 日报 — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*50}")

    accounts = CONFIG["accounts"]
    print(f"\n📋 追踪账号: {', '.join('@'+a for a in accounts)}\n")

    # 1. 抓取推文
    accounts_tweets = {}
    for username in accounts:
        print(f"🔍 抓取 @{username} ...")
        tweets = fetch_tweets_for_account(username)
        accounts_tweets[username] = tweets
        time.sleep(2)  # 避免频率过快

    total = sum(len(v) for v in accounts_tweets.values())
    print(f"\n📊 共抓取 {total} 条推文\n")

    if total == 0:
        print("⚠️  没有抓取到内容，请检查网络或账号名称")
        return

    # 2. AI 摘要
    print("🤖 正在生成 AI 摘要...")
    summary = generate_summary(accounts_tweets)
    print(f"\n--- 摘要预览 ---\n{summary[:300]}...\n")

    # 3. 发送邮件
    today_str = datetime.now().strftime("%m月%d日")
    subject = f"📰 X 日报 {today_str} | {len(accounts)} 个账号更新"
    html = build_email_html(summary, accounts)

    print("📧 正在发送邮件...")
    send_email(subject, html)
    print("\n✅ 完成！")


if __name__ == "__main__":
    run()
