"""通知系统 — Telegram / Email / 终端提醒"""
import os
from typing import Optional


class Notifier:
    def __init__(self):
        self.telegram_token = os.environ.get("TELEGRAM_BOT_TOKEN")
        self.telegram_chat_id = os.environ.get("TELEGRAM_CHAT_ID")
        self.email_smtp = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
        self.email_port = int(os.environ.get("SMTP_PORT", "587"))

    def send_telegram(self, message: str) -> bool:
        if not (self.telegram_token and self.telegram_chat_id):
            print("  ⚠️ Telegram 未配置 (设置 TELEGRAM_BOT_TOKEN 和 TELEGRAM_CHAT_ID)")
            return False
        try:
            import requests
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
            resp = requests.post(url, json={
                "chat_id": self.telegram_chat_id,
                "text": message,
                "parse_mode": "Markdown",
            }, timeout=10)
            return resp.status_code == 200
        except Exception as e:
            print(f"  ❌ Telegram 发送失败: {e}")
            return False

    def send_email(self, to: str, subject: str, body: str) -> bool:
        from_addr = os.environ.get("SMTP_FROM")
        password = os.environ.get("SMTP_PASSWORD")
        if not (from_addr and password):
            print("  ⚠️ Email 未配置 (设置 SMTP_FROM 和 SMTP_PASSWORD)")
            return False
        try:
            import smtplib
            from email.mime.text import MIMEText
            msg = MIMEText(body, "plain", "utf-8")
            msg["Subject"] = subject
            msg["From"] = from_addr
            msg["To"] = to
            with smtplib.SMTP(self.email_smtp, self.email_port) as server:
                server.starttls()
                server.login(from_addr, password)
                server.send_message(msg)
            return True
        except Exception as e:
            print(f"  ❌ Email 发送失败: {e}")
            return False

    def alert_threshold(self, metric_name: str, value: float,
                       threshold: float, direction: str = "above") -> bool:
        """当指标超过阈值时发送提醒"""
        triggered = (direction == "above" and value > threshold) or \
                   (direction == "below" and value < threshold)
        if triggered:
            msg = f"🚨 {metric_name} 触发阈值!\n当前值: {value}\n阈值: {threshold}"
            print(f"\n  {msg}")
            self.send_telegram(msg)
        return triggered
