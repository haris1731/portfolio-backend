"""
Portfolio Contact Form — Email Server
Works on: Local PC  +  Render.com

LOCAL:
  pip install flask flask-cors
  python contact_server.py  →  runs on port 5001

RENDER.COM environment variables to set:
  GMAIL_ADDRESS  = harisahmed1731@gmail.com
  GMAIL_PASSWORD = your16charpassword   (no spaces!)
"""

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ── Credentials ───────────────────────────────────────────────────────────────
# On Render: set these as Environment Variables in the dashboard
# On local:  paste your values directly here
GMAIL    = os.environ.get("GMAIL_ADDRESS",  "harisahmed1731@gmail.com")
APP_PASS = os.environ.get("GMAIL_PASSWORD", "uickqzazafjejcxm").replace(" ", "")
# ─────────────────────────────────────────────────────────────────────────────


def build_html(sender_name, sender_email, subject, message):
    now = datetime.now().strftime("%d %b %Y, %I:%M %p")
    return f"""
<div style="font-family:'Segoe UI',Arial,sans-serif;max-width:600px;margin:0 auto;
            background:#0d1220;color:#e8eaf0;border-radius:12px;overflow:hidden;
            border:1px solid #1e2d47;">

  <div style="background:linear-gradient(135deg,#f5a623,#ffc84a);padding:28px 32px;">
    <h1 style="margin:0;font-size:1.3rem;color:#080c14;">&#128236; New Portfolio Message</h1>
    <p style="margin:6px 0 0;font-size:0.8rem;color:#3a2000;">haris1731.github.io &middot; {now}</p>
  </div>

  <div style="padding:22px 32px 0;">
    <table style="width:100%;border-collapse:collapse;">
      <tr>
        <td style="padding:9px 0;border-bottom:1px solid #1e2d47;width:80px;
                   font-size:0.68rem;letter-spacing:0.12em;text-transform:uppercase;color:#6b7a99;">From</td>
        <td style="padding:9px 0;border-bottom:1px solid #1e2d47;">
          <strong style="color:#f5a623;">{sender_name}</strong></td>
      </tr>
      <tr>
        <td style="padding:9px 0;border-bottom:1px solid #1e2d47;
                   font-size:0.68rem;letter-spacing:0.12em;text-transform:uppercase;color:#6b7a99;">Email</td>
        <td style="padding:9px 0;border-bottom:1px solid #1e2d47;">
          <a href="mailto:{sender_email}" style="color:#38bdf8;text-decoration:none;">{sender_email}</a></td>
      </tr>
      <tr>
        <td style="padding:9px 0;border-bottom:1px solid #1e2d47;
                   font-size:0.68rem;letter-spacing:0.12em;text-transform:uppercase;color:#6b7a99;">Subject</td>
        <td style="padding:9px 0;border-bottom:1px solid #1e2d47;
                   color:#e8eaf0;">{subject or "(no subject)"}</td>
      </tr>
    </table>
  </div>

  <div style="padding:20px 32px 26px;">
    <p style="font-size:0.68rem;letter-spacing:0.12em;text-transform:uppercase;
              color:#6b7a99;margin-bottom:10px;">Message</p>
    <div style="background:#111827;border-left:3px solid #f5a623;padding:16px 20px;
                font-size:0.92rem;line-height:1.8;color:#c8cce0;
                white-space:pre-wrap;">{message}</div>
  </div>

  <div style="padding:0 32px 26px;">
    <a href="mailto:{sender_email}?subject=Re: {subject or 'Your message'}"
       style="display:inline-block;background:#f5a623;color:#080c14;padding:10px 24px;
              font-weight:700;font-size:0.8rem;letter-spacing:0.08em;text-transform:uppercase;
              text-decoration:none;border-radius:4px;">
      &#8617; Reply to {sender_name}
    </a>
  </div>

  <div style="background:#080c14;padding:12px 32px;text-align:center;
              font-size:0.7rem;color:#3d4a63;border-top:1px solid #1e2d47;">
    Sent via portfolio contact form &middot; harisahmed1731@gmail.com
  </div>
</div>"""


def send_email(sender_name, sender_email, subject, message):
    msg = MIMEMultipart("alternative")
    msg["Subject"]  = f"[Portfolio] {subject or 'New message'} — from {sender_name}"
    msg["From"]     = GMAIL
    msg["To"]       = GMAIL
    msg["Reply-To"] = f"{sender_name} <{sender_email}>"
    msg.attach(MIMEText(
        f"FROM:    {sender_name}\nEMAIL:   {sender_email}\n"
        f"SUBJECT: {subject}\n\n{message}", "plain"))
    msg.attach(MIMEText(build_html(sender_name, sender_email, subject, message), "html"))

    # Try SSL port 465 first, fall back to STARTTLS port 587
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as s:
            s.login(GMAIL, APP_PASS)
            s.sendmail(GMAIL, GMAIL, msg.as_string())
    except smtplib.SMTPAuthenticationError:
        raise
    except Exception:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as s:
            s.ehlo()
            s.starttls()
            s.ehlo()
            s.login(GMAIL, APP_PASS)
            s.sendmail(GMAIL, GMAIL, msg.as_string())


@app.route("/send", methods=["POST"])
def send():
    d       = request.get_json(silent=True) or {}
    name    = (d.get("name")    or "").strip()
    email   = (d.get("email")   or "").strip()
    subject = (d.get("subject") or "").strip()
    message = (d.get("message") or "").strip()

    if not name or not email or not message:
        return jsonify({"ok": False,
                        "error": "Name, email and message are required."}), 400
    try:
        send_email(name, email, subject, message)
        return jsonify({"ok": True})

    except smtplib.SMTPAuthenticationError:
        return jsonify({"ok": False,
            "error": "Gmail auth failed — check App Password (16 chars, no spaces)."}), 500

    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/health")
def health():
    return jsonify({"ok": True, "service": "Harish Portfolio Mailer"})


# ── Run locally ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))   # Render sets PORT automatically
    print(f"\n  📬 Contact server running on port {port}\n")
    app.run(host="0.0.0.0", port=port, debug=False)
