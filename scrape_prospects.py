import asyncio
from playwright.async_api import async_playwright
import csv
import time
import argparse

async def scrape_google_maps(search_term, location, max_results=20):
    query = f"{search_term} in {location}"
    print(f"Searching Google Maps for: {query}")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        # Go directly to the search URL to avoid search box timeouts
        search_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
        await page.goto(search_url, timeout=60000)
        
        print("Waiting for results to load...")
        # Wait for the results sidebar to appear
        try:
            await page.wait_for_selector('div[role="feed"]', timeout=20000)
        except Exception:
            print("Could not find results list. The page structure might have changed or no results were found.")
            await browser.close()
            return []

        # Scroll the results list to load more items
        sidebar = await page.query_selector('div[role="feed"]')
        
        items_count = 0
        last_count = -1
        retries = 0
        
        while items_count < max_results and retries < 5:
            # Scroll to the bottom of the feed
            await sidebar.evaluate("element => element.scrollTop = element.scrollHeight")
            await page.wait_for_timeout(2000)
            
            # Count how many results are loaded
            elements = await page.query_selector_all('div[role="feed"] > div > div > a')
            items_count = len(elements)
            
            if items_count == last_count:
                retries += 1
            else:
                retries = 0
                last_count = items_count
                print(f"   Loaded {items_count} results so far...")
                
            if await page.query_selector("text=You've reached the end of the list."):
                break
                
        elements = await page.query_selector_all('div[role="feed"] > div > div > a')
        print(f"\nFound {len(elements)} total businesses. Analyzing their profiles...")
        
        results = []
        
        for i, element in enumerate(elements[:max_results]):
            business_name = await element.get_attribute('aria-label')
            if not business_name:
                continue
                
            print(f"[{i+1}/{min(max_results, len(elements))}] Checking: {business_name}")
            
            # Click on the business to load details
            await element.click()
            await page.wait_for_timeout(2500) # Wait for details panel to update
            
            # Extract Phone Number
            phone = "N/A"
            try:
                phone_element = await page.query_selector('button[data-tooltip="Copy phone number"]')
                if phone_element:
                    aria_label = await phone_element.get_attribute('aria-label')
                    if aria_label:
                        phone = aria_label.replace("Phone: ", "").strip()
            except Exception:
                pass
                
            # Extract Website
            has_website = False
            website_url = "N/A"
            try:
                website_element = await page.query_selector('a[data-tooltip="Open website"]')
                if website_element:
                    has_website = True
                    website_url = await website_element.get_attribute('href')
            except Exception:
                pass
                
            # Extract Rating & Reviews
            rating = "N/A"
            reviews = "N/A"
            try:
                rating_element = await page.query_selector('div[class*="fontDisplayLarge"]')
                if rating_element:
                    rating = await rating_element.inner_text()
                    
                review_element = await page.query_selector('button[jsaction="pane.reviewChart.moreReviews"]')
                if review_element:
                    review_text = await review_element.inner_text()
                    reviews = review_text.replace("reviews", "").replace("review", "").replace("(", "").replace(")", "").strip()
            except Exception:
                pass

            # We are specifically looking for businesses WITHOUT websites
            if not has_website:
                print(f"   BINGO! No website found for {business_name}")
                results.append({
                    "Business Name": business_name,
                    "Phone": phone,
                    "Rating": rating,
                    "Reviews": reviews,
                    "Status": "NEW - No Website!"
                })
            else:
                print(f"   Has website: {website_url}")

        await browser.close()
        return results

def save_to_csv(results, filename):
    if not results:
        print("\nNo businesses found without websites in this search.")
        return
        
    keys = results[0].keys()
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(results)
    
    print(f"\nSaved {len(results)} high-quality prospects to {filename}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Find local businesses without websites on Google Maps.")
    parser.add_argument("--service", type=str, default="plumber", help="Type of business (e.g., plumber, landscaper, salon)")
    parser.add_argument("--location", type=str, default="New York", help="City or location")
    parser.add_argument("--max", type=int, default=20, help="Maximum number of results to process")
    
    args = parser.parse_args()
    
    filename = f"prospects_{args.service}_{args.location}.csv".replace(" ", "_")
    
    # Run the async scraper
    results = asyncio.run(scrape_google_maps(args.service, args.location, args.max))
    
    # Save to CSV
    save_to_csv(results, filename)
    
    print(f"\nNext step: Call them at the provided number, or look up their Facebook page to send them Email Template #2!")
