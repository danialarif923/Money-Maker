import csv
import html
from pathlib import Path

DEFAULT_STATUS_FILE = "outreach_status.csv"
DEFAULT_OUTPUT_FILE = "status_dashboard.html"

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Outreach Status Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; background: #111; color: #f3f4f6; margin: 0; padding: 20px; }
        h1 { margin-bottom: 10px; }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 12px 10px; text-align: left; border-bottom: 1px solid #333; }
        th { background: #1f2937; }
        tr:nth-child(even) { background: #111827; }
        .status-SENT { color: #38bdf8; }
        .status-REPLIED { color: #facc15; }
        .status-INTERESTED { color: #22c55e; font-weight: bold; }
        .status-CLOSED { color: #8b5cf6; font-weight: bold; }
        .status-NO_EMAIL { color: #f87171; }
        .meta { color: #9ca3af; font-size: 0.95rem; }
    </style>
</head>
<body>
    <h1>Outreach Status Dashboard</h1>
    <p>Generated from <strong>{status_file}</strong>.</p>
    <table>
        <thead>
            <tr>
                <th>Business</th>
                <th>Email</th>
                <th>Status</th>
                <th>Stage</th>
                <th>Next Action</th>
                <th>Last Contacted</th>
                <th>Last Reply</th>
                <th>Notes</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
</body>
</html>
"""


def render_row(row):
    status = html.escape(row.get("Status", ""))
    stage = html.escape(row.get("FollowUpStage", ""))
    return """<tr>
        <td>{business}</td>
        <td>{email}</td>
        <td class="status-{status}">{status}</td>
        <td>{stage}</td>
        <td>{next_action}</td>
        <td>{last_contacted}</td>
        <td>{last_reply_at}</td>
        <td>{notes}</td>
    </tr>""".format(
        business=html.escape(row.get("Business Name", "")),
        email=html.escape(row.get("Email", "")),
        status=status,
        stage=stage,
        next_action=html.escape(row.get("NextAction", "")),
        last_contacted=html.escape(row.get("LastContacted", "")),
        last_reply_at=html.escape(row.get("LastReplyAt", "")),
        notes=html.escape(row.get("Notes", "")),
    )


def generate_dashboard(status_file=DEFAULT_STATUS_FILE, output_file=DEFAULT_OUTPUT_FILE):
    status_path = Path(status_file)
    if not status_path.exists():
        print(f"Status file not found: {status_file}")
        return

    rows = []
    with status_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(render_row(row))

    html_content = HTML_TEMPLATE.format(status_file=status_file, rows="\n".join(rows))
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"Generated {output_file} with {len(rows)} records.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate an HTML dashboard from outreach status.")
    parser.add_argument("--status", default=DEFAULT_STATUS_FILE, help="Outreach status CSV")
    parser.add_argument("--output", default=DEFAULT_OUTPUT_FILE, help="Output HTML file")
    args = parser.parse_args()

    generate_dashboard(args.status, args.output)
