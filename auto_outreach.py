#!/usr/bin/env python3
"""Automated outreach manager for web design leads.

This script sends cold outreach and follow-up emails to prospects from a CSV file
and tracks progress in an outreach status CSV.

IMPORTANT:
- Requires SMTP credentials set via environment variables.
- Use this only for ethical outreach and lawful communications.
- This does not automatically move money into your bank account.
"""

import argparse
import csv
import email
import email.policy
import imaplib
import os
import re
import smtplib
import ssl
from datetime import datetime, timedelta
from email.message import EmailMessage
from email.parser import BytesParser
from pathlib import Path
from typing import Optional

DEFAULT_STATUS_FILE = "outreach_status.csv"

INITIAL_TEMPLATE = """Hi {first_name},

I was looking for roofers in Dallas and noticed {business_name} doesn't have a website yet. You've got {reviews} great reviews on Google — but without a website, you're probably losing customers to competitors who do.

I build clean, professional websites for businesses like yours. I can have one live for you in under a week.

If you'd like, I can also send a quick example of what your site could look like.

Best,
Danial Arif
https://danialarif923.github.io/webdesign
"""

FOLLOW_UP_TEMPLATES = {
    1: """Hi {first_name},

Just bumping this to the top of your inbox. I know you're busy running {business_name} — totally understand.

If you'd like, I can put together a free mockup of what a website for {business_name} could look like. No strings attached.

Best,
Danial Arif
https://danialarif923.github.io/webdesign
""",
    2: """Hi {first_name},

Last follow-up from me — I don't want to be annoying.

I help businesses like {business_name} get more customers through a professional website. If the timing isn't right, no worries at all. But if you ever need this, I'm here.

Best,
Danial Arif
https://danialarif923.github.io/webdesign
""",
    3: """Hi {first_name},

I've reached out a few times about helping {business_name} with a website. I haven't heard back, so I'm guessing the timing isn't right — totally fine.

I'll go ahead and close your file on my end. If you ever want to revisit this, just reply to this email and I'll pick right back up.

Wishing you the best,
Danial Arif
https://danialarif923.github.io/webdesign
""",
}

FOLLOW_UP_DAYS = {
    1: 3,
    2: 5,
    3: 7,
}

FIELDNAMES = [
    "Business Name",
    "First Name",
    "Email",
    "Phone",
    "Rating",
    "Reviews",
    "Status",
    "FollowUpStage",
    "LastContacted",
    "NextAction",
    "LastReplyUID",
    "LastReplyAt",
    "Notes",
]


def load_env_file(path=".env"):
    env_path = Path(path)
    if not env_path.exists():
        return

    with env_path.open(encoding="utf-8") as f:
        for line in f:
            clean = line.strip()
            if not clean or clean.startswith("#") or "=" not in clean:
                continue
            key, value = clean.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


def parse_args():
    parser = argparse.ArgumentParser(description="Automate outreach and follow-up emails for web design leads.")
    parser.add_argument("--csv", default="prospects_roofers_Dallas,_TX.csv", help="Lead CSV file")
    parser.add_argument("--status", default=DEFAULT_STATUS_FILE, help="Outreach status CSV")
    parser.add_argument("--send", action="store_true", help="Send live emails instead of dry-run")
    parser.add_argument("--monitor", action="store_true", help="Monitor replies in the inbox and notify positive leads")
    parser.add_argument("--quiet", action="store_true", help="Minimize console output")
    return parser.parse_args()


def load_leads(csv_path):
    leads = []
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise FileNotFoundError(f"Lead file not found: {csv_path}")

    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            email = row.get("Email") or row.get("email") or ""
            business_name = row.get("Business Name") or row.get("BusinessName") or "Unknown Business"
            first_name = row.get("First Name") or row.get("FirstName") or row.get("Owner") or row.get("Contact") or "there"
            status = row.get("Status", "NEW").strip()
            reviews = row.get("Reviews", "great")
            rating = row.get("Rating", "N/A")
            phone = row.get("Phone", "N/A")

            leads.append({
                "Business Name": business_name,
                "First Name": first_name,
                "Email": email,
                "Phone": phone,
                "Rating": rating,
                "Reviews": reviews,
                "Status": status,
            })
    return leads


def load_status(status_path):
    status_path = Path(status_path)
    if not status_path.exists():
        return {}

    status = {}
    with status_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            business = row.get("Business Name")
            if business:
                status[business] = row
    return status


def save_status(status_path, records):
    status_path = Path(status_path)
    with status_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        for record in records:
            writer.writerow(record)


def to_iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S")


def from_iso(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def next_action_date(last_contacted, stage):
    if not last_contacted:
        return None
    days = FOLLOW_UP_DAYS.get(stage)
    if not days:
        return None
    return last_contacted + timedelta(days=days)


def get_payment_instruction():
    paypal_me = os.getenv("PAYPAL_ME_URL", "").strip()
    stripe_link = os.getenv("STRIPE_CHECKOUT_URL", "").strip()
    if paypal_me:
        return f"Pay a 50% deposit here: {paypal_me}"
    if stripe_link:
        return f"Reserve your spot with a 50% deposit here: {stripe_link}"
    return "I can send a deposit invoice or payment link once you reply."


def build_message(lead, stage):
    first_name = lead.get("First Name", "there")
    business_name = lead.get("Business Name", "your business")
    reviews = lead.get("Reviews", "great")
    template = INITIAL_TEMPLATE if stage == 0 else FOLLOW_UP_TEMPLATES.get(stage)
    if not template:
        return None

    body = template.format(
        first_name=first_name,
        business_name=business_name,
        reviews=reviews,
    )

    if stage >= 2:
        payment_text = get_payment_instruction()
        body += f"\n\nReady to reserve your spot? {payment_text}\n"

    return body


def build_subject(lead, stage):
    base_subject = f"{lead['Business Name']} — showing up on Google?"
    if stage == 0:
        return base_subject
    return f"Re: {base_subject}"


def get_smtp_settings():
    host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    from_address = os.getenv("EMAIL_FROM") or user
    if not user or not password or not from_address:
        raise EnvironmentError(
            "Missing SMTP credentials. Set SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, and EMAIL_FROM."
        )
    return host, port, user, password, from_address


def send_email(to_address, subject, body, send_live=False):
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = os.getenv("EMAIL_FROM")
    message["To"] = to_address
    message.set_content(body)

    if not send_live:
        print("--- DRY RUN ---")
        print(f"To: {to_address}")
        print(f"Subject: {subject}")
        print(body)
        print("--- END DRY RUN ---\n")
        return True

    host, port, user, password, _ = get_smtp_settings()
    context = ssl.create_default_context()
    with smtplib.SMTP(host, port) as server:
        server.starttls(context=context)
        server.login(user, password)
        server.send_message(message)
    return True


def get_imap_settings():
    host = os.getenv("IMAP_HOST", "imap.gmail.com")
    port = int(os.getenv("IMAP_PORT", "993"))
    user = os.getenv("IMAP_USER")
    password = os.getenv("IMAP_PASSWORD")
    if not user or not password:
        raise EnvironmentError(
            "Missing IMAP credentials. Set IMAP_HOST, IMAP_PORT, IMAP_USER, and IMAP_PASSWORD."
        )
    return host, port, user, password


def extract_text(msg):
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get_content_disposition())
            if content_type == "text/plain" and "attachment" not in content_disposition:
                return part.get_payload(decode=True).decode(part.get_content_charset() or "utf-8", errors="replace")
        return ""
    return msg.get_payload(decode=True).decode(msg.get_content_charset() or "utf-8", errors="replace")


def normalize_text(value: str) -> str:
    return re.sub(r"[^a-z0-9\s]", " ", value.lower())


def is_positive_reply(text: str) -> bool:
    positive_keywords = [
        "yes",
        "let's go",
        "lets go",
        "i'm in",
        "im in",
        "interested",
        "sounds good",
        "send me",
        "send over",
        "ready",
        "book",
        "start",
        "go ahead",
        "let's do",
        "lets do",
        "sign me up",
        "happy to",
        "would like",
    ]
    normalized = normalize_text(text)
    return any(keyword in normalized for keyword in positive_keywords)


def get_notify_email():
    return os.getenv("NOTIFY_EMAIL") or os.getenv("EMAIL_FROM")


def notify_positive_reply(lead, reply_subject, reply_body, send_live=False):
    notify_to = get_notify_email()
    if not notify_to:
        return False

    subject = f"Positive reply detected: {lead['Business Name']}"
    body = (
        f"Positive reply detected for {lead['Business Name']} ({lead['Email']}).\n\n"
        f"Reply subject: {reply_subject}\n\n"
        f"Reply body:\n{reply_body}\n\n"
        "Please review and respond immediately."
    )
    return send_email(notify_to, subject, body, send_live=send_live)


def parse_email_address(address):
    name, addr = email.utils.parseaddr(address)
    return addr.lower()


def monitor_replies(leads, status_map, send_live=False, quiet=False):
    host, port, user, password = get_imap_settings()
    if not quiet:
        print("Checking inbox for replies...")
    mail = imaplib.IMAP4_SSL(host, port)
    mail.login(user, password)
    mail.select("INBOX")

    status, data = mail.search(None, "UNSEEN")
    if status != "OK":
        if not quiet:
            print("No new messages found.")
        mail.logout()
        return status_map

    new_ids = data[0].split()
    if not new_ids:
        if not quiet:
            print("No new messages found.")
        mail.logout()
        return status_map

    for num in new_ids:
        status, msg_data = mail.fetch(num, "(RFC822)")
        if status != "OK":
            continue
        raw = msg_data[0][1]
        msg = BytesParser(policy=email.policy.default).parsebytes(raw)
        from_addr = parse_email_address(msg.get("From", ""))
        subject = msg.get("Subject", "")
        body = extract_text(msg)

        if parse_email_address(msg.get("To", "")) != user.lower() and parse_email_address(msg.get("Cc", "")) != user.lower():
            continue

        for business, status_record in status_map.items():
            lead_subject = f"{business} — showing up on Google?"
            if lead_subject.lower() in subject.lower() or f"re: {lead_subject.lower()}" in subject.lower():
                if status_record.get("Email") and parse_email_address(status_record.get("Email")) == from_addr:
                    if not quiet:
                        print(f"Found reply from {from_addr} for {business}")
                    if is_positive_reply(body + " " + subject):
                        status_record["Status"] = "INTERESTED"
                        status_record["Notes"] = "Positive reply detected"
                        status_record["LastReplyUID"] = num.decode("utf-8")
                        status_record["LastReplyAt"] = to_iso(datetime.utcnow())
                        notify_positive_reply(status_record, subject, body, send_live=send_live)
                    else:
                        status_record["Status"] = "REPLIED"
                        status_record["Notes"] = "Reply received"
                        status_record["LastReplyUID"] = num.decode("utf-8")
                        status_record["LastReplyAt"] = to_iso(datetime.utcnow())
                    break
    mail.logout()
    return status_map


def should_send(now, next_action):
    return next_action is None or next_action <= now


def maybe_update_status(lead, status_record, send_live, quiet):
    now = datetime.utcnow()
    if not lead.get("Email"):
        status_record.update({
            "FollowUpStage": "NO_EMAIL",
            "LastContacted": "",
            "NextAction": "",
            "Notes": "No email address available",
        })
        return status_record

    stage = int(status_record.get("FollowUpStage", "0") or "0")
    last_contacted = from_iso(status_record.get("LastContacted", ""))
    next_action = from_iso(status_record.get("NextAction", ""))

    if status_record.get("Status") == "CLOSED":
        return status_record

    if stage == 0:
        next_action = now

    if not should_send(now, next_action):
        return status_record

    subject = build_subject(lead, stage)
    body = build_message(lead, stage)
    if not body:
        return status_record

    if not quiet:
        print(f"Preparing stage {stage} email for {lead['Business Name']} ({lead['Email']})")

    sent = send_email(lead["Email"], subject, body, send_live=send_live)
    if not sent:
        return status_record

    stage = min(stage + 1, 3)
    next_contact = next_action_date(now, stage)

    status_record.update({
        "Business Name": lead["Business Name"],
        "First Name": lead["First Name"],
        "Email": lead["Email"],
        "Phone": lead.get("Phone", "N/A"),
        "Rating": lead.get("Rating", "N/A"),
        "Reviews": lead.get("Reviews", "N/A"),
        "Status": "SENT",
        "FollowUpStage": str(stage),
        "LastContacted": to_iso(now),
        "NextAction": to_iso(next_contact) if next_contact else "",
        "Notes": "Email sent" if send_live else "Dry-run email generated",
    })
    return status_record


def main():
    load_env_file()
    args = parse_args()
    leads = load_leads(args.csv)
    status_map = load_status(args.status)
    now = datetime.utcnow()
    updated_records = []

    for lead in leads:
        business = lead["Business Name"]
        current_status = status_map.get(business, {
            "Business Name": business,
            "First Name": lead.get("First Name", "there"),
            "Email": lead.get("Email", ""),
            "Phone": lead.get("Phone", "N/A"),
            "Rating": lead.get("Rating", "N/A"),
            "Reviews": lead.get("Reviews", "N/A"),
            "Status": "NEW",
            "FollowUpStage": "0",
            "LastContacted": "",
            "NextAction": "",
            "LastReplyUID": "",
            "LastReplyAt": "",
            "Notes": "",
        })

        updated_status = maybe_update_status(lead, current_status, args.send, args.quiet)
        if not updated_status.get("NextAction") and updated_status.get("FollowUpStage") == "0":
            updated_status["NextAction"] = to_iso(now)
        updated_records.append(updated_status)

    if args.monitor:
        status_map = {record["Business Name"]: record for record in updated_records}
        status_map = monitor_replies(leads, status_map, send_live=args.send, quiet=args.quiet)
        updated_records = list(status_map.values())

    save_status(args.status, updated_records)
    print(f"Processed {len(updated_records)} leads. Status saved to {args.status}.")


if __name__ == "__main__":
    main()
