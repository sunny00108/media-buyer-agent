"""
Email sender for Media Buyer Agent.
Sends client reports via SendGrid or SMTP.
"""

import os
import json
import argparse
import sys
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

EMAIL_PROVIDER = os.environ.get("EMAIL_PROVIDER", "smtp")
SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASS = os.environ.get("SMTP_PASS", "")
SENDGRID_API_KEY = os.environ.get("SENDGRID_API_KEY", "")
FROM_EMAIL = os.environ.get("FROM_EMAIL", "reports@theadmiralmedia.com")
FROM_NAME = os.environ.get("FROM_NAME", "Admiral Media Reports")

CLIENT_EMAILS = {}
clients_file = Path("config/clients.json")
if clients_file.exists():
    with open(clients_file) as f:
        CLIENT_EMAILS = json.load(f)


def _load_client_recipients(client):
    """Load recipient emails from config."""
    client_config = CLIENT_EMAILS.get(client, {})
    return client_config.get("report_recipients", [])


def _build_subject(client, report_type, date=None):
    date = date or datetime.now().strftime("%B %d, %Y")
    templates = {
        "daily": f"[Daily Report] {client} — {date}",
        "weekly": f"[Weekly Performance Report] {client} — Week of {date}",
        "monthly": f"[Monthly Report] {client} — {date}",
        "optimization": f"[Optimization Update] {client} — {date}",
        "pitch": f"[Media Strategy Proposal] {client}",
    }
    return templates.get(report_type, f"[Report] {client} — {date}")


def _build_html_body(client, report_type, report_path=None):
    """Build HTML email body with report content."""
    report_content = ""
    if report_path and Path(report_path).exists():
        with open(report_path, "r", encoding="utf-8") as f:
            raw = f.read()
        # Basic markdown → HTML conversion for email
        report_content = raw.replace("\n## ", "\n<h2>").replace("\n### ", "\n<h3>")
        report_content = report_content.replace("\n# ", "\n<h1>")
        lines = report_content.split("\n")
        html_lines = []
        in_table = False
        for line in lines:
            if line.startswith("|"):
                if not in_table:
                    html_lines.append("<table border='1' style='border-collapse:collapse;width:100%;font-size:13px;'>")
                    in_table = True
                cells = [c.strip() for c in line.split("|")[1:-1]]
                html_lines.append("<tr>" + "".join(f"<td style='padding:6px 10px;'>{c}</td>" for c in cells) + "</tr>")
            else:
                if in_table:
                    html_lines.append("</table>")
                    in_table = False
                html_lines.append(line)
        if in_table:
            html_lines.append("</table>")
        report_content = "<br>".join(html_lines)

    return f"""
    <html><body style="font-family: Arial, sans-serif; max-width: 900px; margin: 0 auto; color: #1a1a1a;">
    <div style="background: #1c1c8c; padding: 24px 32px; border-radius: 8px 8px 0 0;">
        <h1 style="color: white; margin: 0; font-size: 22px;">Admiral Media</h1>
        <p style="color: #aaaaff; margin: 4px 0 0 0; font-size: 14px;">{_build_subject(client, report_type)}</p>
    </div>
    <div style="padding: 24px 32px; background: #fafafa; border: 1px solid #e0e0e0; border-top: none; border-radius: 0 0 8px 8px;">
        {report_content if report_content else f"<p>Please find your {report_type} report for {client} attached.</p>"}
        <hr style="margin: 32px 0; border: none; border-top: 1px solid #e0e0e0;">
        <p style="font-size: 12px; color: #888;">
            This report was generated automatically by Admiral Media's AI Media Buyer.<br>
            Questions? Reply to this email or contact your account manager.
        </p>
    </div>
    </body></html>
    """


def send_via_smtp(to_emails, subject, html_body, attachments=None):
    """Send email via SMTP."""
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{FROM_NAME} <{FROM_EMAIL}>"
    msg["To"] = ", ".join(to_emails)

    msg.attach(MIMEText(html_body, "html"))

    for attachment_path in (attachments or []):
        path = Path(attachment_path)
        if path.exists():
            with open(path, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f"attachment; filename={path.name}")
            msg.attach(part)

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.sendmail(FROM_EMAIL, to_emails, msg.as_string())


def send_via_sendgrid(to_emails, subject, html_body, attachments=None):
    """Send email via SendGrid API."""
    import base64
    import urllib.request
    import urllib.error

    message_attachments = []
    for attachment_path in (attachments or []):
        path = Path(attachment_path)
        if path.exists():
            with open(path, "rb") as f:
                content = base64.b64encode(f.read()).decode()
            message_attachments.append({
                "content": content,
                "filename": path.name,
                "type": "application/pdf" if path.suffix == ".pdf" else "text/markdown",
                "disposition": "attachment",
            })

    payload = json.dumps({
        "personalizations": [{"to": [{"email": e} for e in to_emails]}],
        "from": {"email": FROM_EMAIL, "name": FROM_NAME},
        "subject": subject,
        "content": [{"type": "text/html", "value": html_body}],
        "attachments": message_attachments,
    }).encode()

    req = urllib.request.Request(
        "https://api.sendgrid.com/v3/mail/send",
        data=payload,
        headers={
            "Authorization": f"Bearer {SENDGRID_API_KEY}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        urllib.request.urlopen(req)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"SendGrid error {e.code}: {e.read().decode()}")


def send_report(client, report_type, report_path=None, recipients=None, date=None):
    """Main function to send a client report."""
    if recipients:
        to_emails = recipients.split(",") if isinstance(recipients, str) else recipients
    else:
        to_emails = _load_client_recipients(client)

    if not to_emails:
        print(json.dumps({"status": "error", "message": f"No recipients found for client {client}"}))
        sys.exit(1)

    subject = _build_subject(client, report_type, date)
    html_body = _build_html_body(client, report_type, report_path)
    attachments = [report_path] if report_path and Path(report_path).exists() else []

    if EMAIL_PROVIDER == "sendgrid" and SENDGRID_API_KEY:
        send_via_sendgrid(to_emails, subject, html_body, attachments)
    else:
        send_via_smtp(to_emails, subject, html_body, attachments)

    print(json.dumps({
        "status": "sent",
        "to": to_emails,
        "subject": subject,
        "report_type": report_type,
        "client": client,
        "timestamp": datetime.now().isoformat(),
    }))


def main():
    parser = argparse.ArgumentParser(description="Email sender for reports")
    parser.add_argument("--client", required=True)
    parser.add_argument("--report_type", required=True)
    parser.add_argument("--report_path", default=None)
    parser.add_argument("--recipients", default=None)
    parser.add_argument("--date", default=None)
    args = parser.parse_args()

    send_report(args.client, args.report_type, args.report_path, args.recipients, args.date)


if __name__ == "__main__":
    main()
