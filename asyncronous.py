import asyncio
import time


async def fetch_source(name: str, delay: float) -> str:
    print(f"{name}: starting...")
    await asyncio.sleep(delay)
    print(f"{name}: finished after {delay}s")
    return f"{name}-data"


async def main1() -> None:
    start = time.perf_counter()
    results = await asyncio.gather(
        fetch_source("API_A", 2),
        fetch_source("API_B", 2),
    )
    elapsed = time.perf_counter() - start
    print(f"Results: {results} in ~{elapsed:.1f}s")


# asyncio.run(main1())

async def fetch_weather():
    await asyncio.sleep(2)
    return "Weather Data"

async def fetch_currency():
    await asyncio.sleep(2)
    return "Currency Data"

async def fetch_news():
    await asyncio.sleep(2)
    return "News Data"
    
    
async def main2():
    start = time.perf_counter()
    weather = await fetch_weather()
    currency = await fetch_currency()
    news = await fetch_news()
    elapsed = time.perf_counter() - start
    print("elapsed time: ", round(elapsed,2))
    return weather, currency, news

# asyncio.run(main2())


async def main3():
    start = time.perf_counter()
    weather, currency, news = await asyncio.gather(
        fetch_weather(),
        fetch_currency(),
        fetch_news()
    )
    elapsed = time.perf_counter() - start
    print("elapsed time: ", round(elapsed,2))
    return weather, currency, news

asyncio.run(main3())