"""Quick test of Playwright browser"""
import asyncio
from playwright.async_api import async_playwright

async def test():
    async with async_playwright() as p:
        print("Launching browser...")
        browser = await p.chromium.launch(headless=True)
        print(f"Browser launched: {browser}")
        
        page = await browser.new_page()
        print("Page created")
        
        await page.goto("http://example.com")
        print(f"Navigated to example.com, title: {await page.title()}")
        
        await browser.close()
        print("Browser closed successfully")

if __name__ == "__main__":
    asyncio.run(test())
