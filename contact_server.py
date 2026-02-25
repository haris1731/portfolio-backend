"""
Portfolio Contact Form — Email Server
======================================
Run this file to receive messages from your portfolio
and deliver them directly to harisahmed1731@gmail.com

HOW TO SET YOUR APP PASSWORD (read carefully):
───────────────────────────────────────────────
STEP 1 — Enable 2-Step Verification on your Google account
  → Open this URL in your browser:
    https://myaccount.google.com/security
  → Scroll to "How you sign in to Google"
  → Click "2-Step Verification" → Turn it ON

STEP 2 — Create an App Password
  → Open this URL directly:
    https://myaccount.google.com/apppasswords
  → If you don't see this page, 2-Step Verification is NOT enabled yet
  → In the "App name" box type:  Portfolio
  → Click "Create"
  → Google shows a 16-character password like:  abcd efgh ijkl mnop
  → COPY IT NOW — you cannot see it again

STEP 3 — Paste it below (remove the spaces!)
  Google shows:   abcd efgh ijkl mnop
  You must paste: abcdefghijklmnop   ← NO spaces

STEP 4 — Run this file
  python contact_server.py

STEP 5 — Test it
  python test_email.py
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

app = Flask(__name__)
CORS(app)

# ══════════════════════════════════════════════
#   PASTE YOUR DETAILS HERE
# ══════════════════════════════════════════════
YOUR_GMAIL        = "harisahmed1731@gmail.com"
YOUR_APP_PASSWORD = "uickqzazafjejcxm"   # ← NO spaces! e.g. "abcdefghijklmnop"
# ══════════════════════════════════════════════


def clean_password(pw: str) -> str:
    """Remove spaces from App Password — Google shows it with spaces but SMTP needs none."""
    return pw.replace(" ", "").strip()


def send_email(sender_name: str, sender_email: str, subject: str, message: str) -> None:
    now = datetime.now().strftime("%d %b %Y, %I:%M %p")

    html_body = f"""
    <div style="font-family:'Segoe UI',Arial,sans-serif;max-width:600px;margin:0 auto;background:#0d1220;color:#e8eaf0;border-radius:12px;overflow:hidden;border:1px solid #1e2d47;">

      <div style="background:linear-gradient(135deg,#f5a623,#ffc84a);padding:28px 32px;">
        <h1 style="margin:0;font-size:1.3rem;color:#080c14;letter-spacing:0.05em;">
          &#128236; New Portfolio Message
        </h1>
        <p style="margin:6px 0 0;font-size:0.82rem;color:#3a2000;">
          haris1731.github.io &nbsp;&middot;&nbsp; {now}
        </p>
      </div>

      <div style="padding:24px 32px 0;">
        <table style="width:100%;border-collapse:collapse;">
          <tr>
            <td style="padding:10px 0;border-bottom:1px solid #1e2d47;width:90px;font-size:0.7rem;letter-spacing:0.12em;text-transform:uppercase;color:#6b7a99;">From</td>
            <td style="padding:10px 0;border-bottom:1px solid #1e2d47;"><strong style="color:#f5a623;">{sender_name}</strong></td>
          </tr>
          <tr>
            <td style="padding:10px 0;border-bottom:1px solid #1e2d47;font-size:0.7rem;letter-spacing:0.12em;text-transform:uppercase;color:#6b7a99;">Email</td>
            <td style="padding:10px 0;border-bottom:1px solid #1e2d47;"><a href="mailto:{sender_email}" style="color:#38bdf8;text-decoration:none;">{sender_email}</a></td>
          </tr>
          <tr>
            <td style="padding:10px 0;border-bottom:1px solid #1e2d47;font-size:0.7rem;letter-spacing:0.12em;text-transform:uppercase;color:#6b7a99;">Subject</td>
            <td style="padding:10px 0;border-bottom:1px solid #1e2d47;color:#e8eaf0;">{subject or "(no subject)"}</td>
          </tr>
        </table>
      </div>

      <div style="padding:22px 32px 28px;">
        <p style="font-size:0.7rem;letter-spacing:0.12em;text-transform:uppercase;color:#6b7a99;margin-bottom:12px;">Message</p>
        <div style="background:#111827;border-left:3px solid #f5a623;padding:18px 22px;font-size:0.93rem;line-height:1.8;color:#c8cce0;white-space:pre-wrap;">{message}</div>
      </div>

      <div style="padding:0 32px 28px;">
        <a href="mailto:{sender_email}?subject=Re: {subject or 'Your message'}"
           style="display:inline-block;background:#f5a623;color:#080c14;padding:11px 26px;font-weight:700;font-size:0.82rem;letter-spacing:0.08em;text-transform:uppercase;text-decoration:none;border-radius:4px;">
          &#8617; Reply to {sender_name}
        </a>
      </div>

      <div style="background:#080c14;padding:14px 32px;text-align:center;font-size:0.72rem;color:#3d4a63;border-top:1px solid #1e2d47;">
        Sent via portfolio contact form &nbsp;&middot;&nbsp; harisahmed1731@gmail.com
      </div>
    </div>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"]  = f"[Portfolio] {subject or 'New message'} — from {sender_name}"
    msg["From"]     = YOUR_GMAIL
    msg["To"]       = YOUR_GMAIL
    msg["Reply-To"] = f"{sender_name} <{sender_email}>"
    msg.attach(MIMEText(
        f"FROM:    {sender_name}\nEMAIL:   {sender_email}\nSUBJECT: {subject}\n\n{message}",
        "plain"
    ))
    msg.attach(MIMEText(html_body, "html"))

    pw = clean_password(YOUR_APP_PASSWORD)

    # Try SSL first (port 465), fall back to STARTTLS (port 587)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as smtp:
            smtp.login(YOUR_GMAIL, pw)
            smtp.sendmail(YOUR_GMAIL, YOUR_GMAIL, msg.as_string())
    except smtplib.SMTPAuthenticationError:
        raise  # re-raise so the route can catch it specifically
    except Exception:
        # Fallback: STARTTLS on port 587
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as smtp:
            smtp.ehlo()
            smtp.starttls()
            smtp.ehlo()
            smtp.login(YOUR_GMAIL, pw)
            smtp.sendmail(YOUR_GMAIL, YOUR_GMAIL, msg.as_string())


@app.route("/send", methods=["POST"])
def send():
    data    = request.get_json(silent=True) or {}
    name    = (data.get("name")    or "").strip()
    email   = (data.get("email")   or "").strip()
    subject = (data.get("subject") or "").strip()
    message = (data.get("message") or "").strip()

    if not name or not email or not message:
        return jsonify({"ok": False, "error": "Name, email and message are required."}), 400

    try:
        send_email(name, email, subject, message)
        return jsonify({"ok": True})

    except smtplib.SMTPAuthenticationError:
        return jsonify({"ok": False, "error":
            "Gmail authentication failed. See CHECKLIST below in the terminal."}), 500

    except smtplib.SMTPException as e:
        return jsonify({"ok": False, "error": f"SMTP error: {e}"}), 500

    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/health")
def health():
    return jsonify({"ok": True, "gmail": YOUR_GMAIL})


# ── Startup checks ────────────────────────────────────────────────────────────
def startup_check():
    pw = clean_password(YOUR_APP_PASSWORD)
    print()
    print("=" * 58)
    print("  📬  Portfolio Contact Server")
    print("=" * 58)
    print(f"  Gmail  : {YOUR_GMAIL}")
    print(f"  Port   : http://localhost:5001")
    print()

    issues = []

    if "your16charpassword" in pw or "xxxx" in pw:
        issues.append("❌  App Password not set  →  Edit YOUR_APP_PASSWORD")

    elif len(pw) != 16:
        issues.append(f"❌  App Password is {len(pw)} chars — should be exactly 16 (no spaces)")
        issues.append("    Google shows:  abcd efgh ijkl mnop")
        issues.append("    You must type: abcdefghijklmnop")

    else:
        print("  ✅  App Password looks correct (16 chars, no spaces)")

    if issues:
        print()
        print("  ⚠️   AUTHENTICATION CHECKLIST")
        print("  " + "─" * 50)
        for i in issues:
            print(f"  {i}")
        print()
        print("  FIX STEPS:")
        print("  1. Go to  https://myaccount.google.com/security")
        print("     → Enable 2-Step Verification if not done")
        print()
        print("  2. Go to  https://myaccount.google.com/apppasswords")
        print("     → Create a new App Password named 'Portfolio'")
        print("     → You get 16 chars like:  abcd efgh ijkl mnop")
        print()
        print("  3. Paste into contact_server.py — NO spaces:")
        print("     YOUR_APP_PASSWORD = \"abcdefghijklmnop\"")
        print()
        print("  4. Restart this server:  python contact_server.py")
        print()
        print("  NOTE: Your normal Gmail password will NOT work here.")
        print("        You MUST use a Google App Password.")
        print()
    else:
        print("  Run test_email.py to verify sending works.")
        print()

    print("=" * 58)
    print()


if __name__ == "__main__":
    startup_check()
    app.run(host="0.0.0.0", port=5001, debug=False)