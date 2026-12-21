"""SMTP adapter for Astra. Read a single message as JSON from stdin."""
import argparse
import json
import os
import smtplib
import ssl
import sys
from email.headerregistry import Address
from email.message import EmailMessage
from email.utils import make_msgid, formatdate
from pathlib import Path


def configure_iitb():
    from dotenv import dotenv_values
    config = dotenv_values(Path.home() / "Cold_mailing/backend/.env", interpolate=False)
    if config.get("SMTP_SERVER") != "smtp-auth.iitb.ac.in" or config.get("SMTP_PORT") != "587":
        raise ValueError("Check IITB SMTP settings")
    os.environ.update(SMTP_HOST="smtp-auth.iitb.ac.in", SMTP_PORT="587",
                      SMTP_USER=config.get("SSO_EMAIL") or "",
                      SMTP_LOGIN=config.get("SSO_EMAIL") or "",
                      SMTP_AUTH="app-password", ASTRA_TOKEN_ENV="SSO_TOKEN",
                      SSO_TOKEN=config.get("SSO_TOKEN") or "")


def required(key):
    if not os.environ.get(key):
        raise ValueError("Missing " + key)
    return os.environ[key]


def compose(sender, data):
    msg = EmailMessage()
    msg["From"] = Address(addr_spec=sender)
    msg["To"] = Address(addr_spec=data["to"])
    if not data["subject"].strip() or not data["body"].strip():
        raise ValueError("Subject and body required")
    msg["Subject"] = data["subject"]
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid()
    msg.set_content(data["body"])
    if data.get("attach_resume") is True:
        pdf = Path(required("ASTRA_RESUME")).expanduser().read_bytes()
        if not pdf.startswith(b"%PDF-"):
            raise ValueError("Expected PDF resume")
        msg.add_attachment(pdf, maintype="application", subtype="pdf",
                           filename="Abhav_Singh_Resume.pdf")
    return msg


def run(mode, data=None):
    user = required("SMTP_USER")
    msg = None if mode == "check" else compose(user, data)
    if mode == "preview":
        return {"status":"preview", "message":str(msg.get_body().get_content()),
                "to":str(msg["To"]), "subject":str(msg["Subject"]),
                "attachments":[p.get_filename() for p in msg.iter_attachments()]}
    if mode not in ("check","send"):
        raise ValueError("Invalid mode")
    host = required("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT","587"))
    ctx = ssl.create_default_context()
    token = required(os.getenv("ASTRA_TOKEN_ENV","SMTP_TOKEN"))
    auth = required("SMTP_AUTH")
    client = (smtplib.SMTP_SSL(host, port, timeout=25, context=ctx)
              if port == 465 else smtplib.SMTP(host, port, timeout=25))
    try:
        if port != 465:
            client.starttls(context=ctx)
        client.ehlo()
        if auth == "xoauth2":
            payload = f"user={user}\x01auth=Bearer {token}\x01\x01"
            client.auth("XOAUTH2", lambda challenge=None: payload if challenge is None else "")
        elif auth == "app-password":
            client.login(os.getenv("SMTP_LOGIN", user), token)
        else:
            raise ValueError("Use xoauth2 or app-password")
        if mode == "check":
            return {"status":"authenticated"}
        client.send_message(msg)
        return {"status":"accepted", "id":str(msg["Message-ID"])}
    finally:
        client.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["check","preview","send"])
    parser.add_argument("--iitb", action="store_true")
    args = parser.parse_args()
    mode = args.mode
    try:
        if args.iitb:
            configure_iitb()
        print(json.dumps(run(mode, None if mode=="check" else json.load(sys.stdin))))
    except Exception as exc:
        detail = str(exc) if type(exc) is ValueError else type(exc).__name__
        print(json.dumps({"error":detail,"smtp_code":getattr(exc,"smtp_code",None)}),file=sys.stderr)
        sys.exit(1)
