import smtplib
from email.mime.text import MIMEText
from email.header import Header
from app.config.settings import settings
from app.db import repository as repo

def send_pending_reports() -> None:
    if not settings.smtp_host or not settings.smtp_user or not settings.smtp_pass:
        raise RuntimeError("SMTP 未配置，请检查 .env")

    to_addr = settings.mail_to
    if not to_addr:
        raise RuntimeError("MAIL_TO 未配置，请检查 .env")

    reports = repo.get_pending_reports()
    if not reports:
        print("没有待发送报告")
        return

    with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port) as server:
        server.login(settings.smtp_user, settings.smtp_pass)
        for r in reports:
            body = r.get("content_html") or r.get("content_md")
            msg = MIMEText(body, "html", "utf-8")
            msg["From"] = Header(settings.smtp_from or settings.smtp_user, "utf-8")
            msg["To"] = Header(to_addr, "utf-8")
            msg["Subject"] = Header(r["title"], "utf-8")
            server.sendmail(settings.smtp_from or settings.smtp_user, [to_addr], msg.as_string())
            repo.mark_report_sent(r["id"], to_addr)
            print(f"发送成功 report_id={r['id']} -> {to_addr}")
