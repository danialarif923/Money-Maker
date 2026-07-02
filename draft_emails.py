import argparse
import csv
import os

TEMPLATE = """Subject: [Business Name] — showing up on Google?

Hi there,

I was looking for roofers in Dallas and noticed [Business Name] doesn't have a website yet. You've got [Reviews] great reviews on Google — but without a website, you're probably losing customers to competitors who do.

I build clean, professional websites for roofing businesses. I can have one live for you in under a week, starting at $399.

Want to see some examples? I'd love to send you a few.

Danial Arif
https://danialarif923.github.io/webdesign
"""

def generate_emails(csv_file, output_file="drafted_emails.txt"):
    if not os.path.exists(csv_file):
        print(f"File {csv_file} not found.")
        return
        
    count = 0
    
    with open(csv_file, 'r', encoding='utf-8') as f, open(output_file, 'w', encoding='utf-8') as out:
        reader = csv.DictReader(f)
        for row in reader:
            business_name = row.get("Business Name", "your business")
            reviews = row.get("Reviews", "some")
            phone = row.get("Phone", "N/A")
            
            email_body = TEMPLATE.replace("[Business Name]", business_name).replace("[Reviews]", reviews)
            
            out.write("====================================================\n")
            out.write(f"TO: Phone: {phone} (Look up their email via their Facebook page or call them!)\n")
            out.write("====================================================\n")
            out.write(email_body + "\n\n")
            count += 1
            
    print(f"Generated {count} personalized email drafts in {output_file}.")
    print(f"Open {output_file} to copy and paste the drafts into your email client!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate personalized email drafts from a prospects CSV.")
    parser.add_argument("--csv", default="prospects_roofers_Dallas,_TX.csv", help="CSV file with prospect data")
    parser.add_argument("--output", default="drafted_emails.txt", help="Output file for email drafts")
    args = parser.parse_args()

    generate_emails(args.csv, args.output)
