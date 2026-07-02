import argparse
import csv
import urllib.parse
import os

def generate_dashboard(csv_file, html_file="leads_dashboard.html"):
    if not os.path.exists(csv_file):
        print(f"File {csv_file} not found.")
        return
        
    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Money Maker — Leads Dashboard</title>
    <style>
        body { font-family: 'Inter', sans-serif; background: #0a0a0f; color: #fff; padding: 40px; }
        .header { margin-bottom: 30px; border-bottom: 1px solid #333; padding-bottom: 20px; }
        .header h1 { margin: 0; color: #6366f1; }
        .lead-card { background: #1a1a2e; border: 1px solid #333; border-radius: 12px; padding: 24px; margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center; }
        .lead-info h2 { margin: 0 0 10px 0; font-size: 1.4rem; }
        .lead-meta { color: #a0a0b8; font-size: 0.9rem; margin-bottom: 15px; }
        .actions { display: flex; gap: 12px; }
        .btn { padding: 10px 20px; border-radius: 8px; text-decoration: none; font-weight: 600; font-size: 0.9rem; transition: 0.2s; }
        .btn-call { background: #10b981; color: white; }
        .btn-call:hover { background: #059669; }
        .btn-fb { background: #3b5998; color: white; }
        .btn-fb:hover { background: #2d4373; }
        .btn-google { background: #fff; color: #000; }
        .btn-google:hover { background: #ddd; }
    </style>
</head>
<body>
    <div class="header">
        <h1>💰 Money Maker — Leads Dashboard</h1>
        <p>Your scraped prospects are below. Click the buttons to take immediate action.</p>
    </div>
    <div class="leads-container">
"""

    count = 0
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get("Business Name", "Unknown")
            phone = row.get("Phone", "N/A")
            rating = row.get("Rating", "N/A")
            reviews = row.get("Reviews", "N/A")
            
            fb_search = f"https://www.facebook.com/search/top?q={urllib.parse.quote(name)}"
            google_search = f"https://www.google.com/search?q={urllib.parse.quote(name)}"
            phone_link = f"tel:{phone}" if phone != "N/A" else "#"
            
            html += f"""
        <div class="lead-card">
            <div class="lead-info">
                <h2>{name}</h2>
                <div class="lead-meta">
                    <strong>Phone:</strong> {phone} | <strong>Rating:</strong> {rating} ({reviews} reviews)<br>
                    <strong>Status:</strong> NO WEBSITE DETECTED 🎯
                </div>
            </div>
            <div class="actions">
                <a href="{phone_link}" class="btn btn-call">📞 Call</a>
                <a href="{fb_search}" target="_blank" class="btn btn-fb">📘 Find on Facebook</a>
                <a href="{google_search}" target="_blank" class="btn btn-google">🔍 Google Search</a>
            </div>
        </div>
"""
            count += 1
            
    html += """
    </div>
</body>
</html>
"""

    with open(html_file, 'w', encoding='utf-8') as out:
        out.write(html)
        
    print(f"✅ Dashboard generated with {count} leads! Open {html_file} in your browser.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate an HTML leads dashboard from a prospects CSV.")
    parser.add_argument("--csv", default="prospects_roofers_Dallas,_TX.csv", help="CSV file with prospect data")
    parser.add_argument("--output", default="leads_dashboard.html", help="Output HTML file")
    args = parser.parse_args()

    generate_dashboard(args.csv, args.output)
