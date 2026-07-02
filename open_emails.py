import argparse
import csv
import time
import urllib.parse
import webbrowser

DEFAULT_LEADS = [
    {
        "name": "R2 Roof Guys",
        "email": "r2roofguys@gmail.com",
        "reviews": "great"
    },
    {
        "name": "Built To Last Roofing",
        "email": "info@btolroofing.com",
        "reviews": "great"
    },
    {
        "name": "T Rock Roofing & Contracting",
        "email": "info@dallasroofer.com",
        "reviews": "great"
    }
]

template = """Hi there,

I was looking for roofers in Dallas and noticed that while you have a website, it's not linked properly on your Google Business profile, and your online presence could be generating a lot more leads. You've got great reviews on Google — but right now, you're probably losing customers to competitors who are easier to find online.

I build clean, professional websites for roofing businesses and help set up Google correctly so you actually get the calls you deserve. I can help fix this for you in under a week, starting at $399.

Want to see some examples of my work? I'd love to send you a few.

Danial Arif
https://danialarif923.github.io/webdesign
"""

def load_leads(csv_file):
    if not csv_file:
        return DEFAULT_LEADS

    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            leads = [row for row in reader if row.get('email') or row.get('Email')]
            return leads
    except FileNotFoundError:
        print(f"File {csv_file} not found. Falling back to default leads.")
        return DEFAULT_LEADS


def draft_emails(leads):
    print("Launching your email client with pre-filled drafts...")
    print("Please check your email client (Outlook, Mail app, or browser).")
    print("You just need to review them and hit SEND!\n")

    for lead in leads:
        name = lead.get('name') or lead.get('Business Name', 'there')
        email = lead.get('email') or lead.get('Email')
        if not email:
            print(f"Skipping {name}: no email address available.")
            continue

        print(f"Drafting email for {name} ({email})...")
        subject = f"{name} — showing up on Google?"
        body = template.replace("[Business Name]", name)
        
        mailto_url = f"mailto:{email}?subject={urllib.parse.quote(subject)}&body={urllib.parse.quote(body)}"
        webbrowser.open(mailto_url)
        time.sleep(3)

    print("\nDone! The drafts should be open on your screen right now. Go hit send and make that money!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Open mailto drafts for a list of leads.")
    parser.add_argument("--csv", default="", help="Optional CSV file with columns Email or email and Business Name")
    args = parser.parse_args()

    leads = load_leads(args.csv)
    draft_emails(leads)
