# 💰 $1,000 in 7 Days — Web Design Sprint System

**Goal:** Close 2–3 small business website clients at $350–$500 each within 7 days.  
**Service:** Professional 3–5 page website for local small businesses.  
**Start Date:** June 27, 2026

## 📁 What's Inside

| File | Purpose |
|------|---------|
| `BATTLE_PLAN.md` | Day-by-day action plan with hourly breakdowns |
| `EMAIL_TEMPLATES.md` | 5 battle-tested cold email templates + follow-up sequence |
| `PROSPECT_GUIDE.md` | Step-by-step guide to finding businesses without websites |
| `PRICING_PROPOSAL.md` | Professional proposal template to send clients |
| `CLOSING_CHECKLIST.md` | One-page closing playbook to book clients fast |
| `OBJECTION_HANDLING.md` | Scripts for the 7 most common objections |
| `portfolio/index.html` | Your professional portfolio landing page (ready to deploy) |
| `portfolio/style.css` | Styles for the portfolio page |
| `draft_emails.py` | Generate personalized outreach drafts from prospects CSV |
| `generate_dashboard.py` | Build an HTML dashboard from your prospect list |
| `open_emails.py` | Open mailto drafts for targeted leads |
| `scrape_prospects.py` | Scrape Google Maps for local businesses without websites || `auto_outreach.py` | Automated outreach and follow-up email manager |
| `env.example` | Example environment variable configuration for email and payments |
| `.github/workflows/auto_outreach.yml` | GitHub Actions workflow to run outreach on schedule || `requirements.txt` | Python dependencies for scraping and dashboard generation |

## 🧰 Setup

1. Install Python 3.11+ if needed.
2. Open a terminal in this folder.
3. Run `pip install -r requirements.txt`.
4. Run `python -m playwright install chromium`.

## 🧪 Script Workflow

- `python scrape_prospects.py --service roofer --location "Dallas, TX" --max 20`
  - Scrapes Google Maps for local prospects and saves the CSV.
- `python generate_dashboard.py prospects_roofers_Dallas,_TX.csv`
  - Generates `leads_dashboard.html` for easy lead review.
- `python draft_emails.py --csv prospects_roofers_Dallas,_TX.csv`
  - Generates `drafted_emails.txt` using the prospect CSV.
- `python open_emails.py --csv prospects_roofers_Dallas,_TX.csv`
  - Opens mailto drafts with prospect emails from CSV if available.
- `python auto_outreach.py --csv prospects_roofers_Dallas,_TX.csv --status outreach_status.csv --send`
  - Sends outreach and follow-up emails via SMTP based on the status file.

## ⚙️ Automation Notes

- The project now includes `auto_outreach.py` for scheduled outreach.
- A GitHub Actions workflow is defined at `.github/workflows/auto_outreach.yml`.
- To enable it, set secrets in the repository for:
  - `SMTP_HOST`
  - `SMTP_PORT`
  - `SMTP_USER`
  - `SMTP_PASSWORD`
  - `EMAIL_FROM`
  - `IMAP_HOST`
  - `IMAP_PORT`
  - `IMAP_USER`
  - `IMAP_PASSWORD`
  - `NOTIFY_EMAIL`
  - `PAYPAL_ME_URL` (optional)
  - `STRIPE_CHECKOUT_URL` (optional)
- You must provide valid SMTP and IMAP credentials before live sending and reply monitoring can work.
- The workflow now runs `auto_outreach.py` with `--send --monitor` to send live outreach and check for replies.

## 💡 The Math

| Metric | Target |
|--------|--------|
| Emails sent per day | 20 |
| Total emails (7 days) | 140 |
| Expected reply rate | 8–12% |
| Expected replies | 11–17 |
| Close rate on replies | 15–25% |
| Expected clients | 2–4 |
| Revenue per client | $350–$500 |
| **Total projected revenue** | **$700–$2,000** |
