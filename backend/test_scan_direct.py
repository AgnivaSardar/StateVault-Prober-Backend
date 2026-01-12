"""Direct test of scan function"""
import asyncio
from main import scan, ScanRequest

async def test():
    request = ScanRequest(target="http://example.com")
    result = await scan(request)
    print(f"Result: {result}")

if __name__ == "__main__":
    asyncio.run(test())
