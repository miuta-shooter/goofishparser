import os
import asyncio
from apify_client import ApifyClient

ACTOR_ID = "moggedhq/goofish-xianyu-scraper"


def run_search(keywords):
    token = os.getenv("APIFY_TOKEN")

    if not token:
        raise RuntimeError("Не задан APIFY_TOKEN")

    client = ApifyClient(token)

    run_input = {
        "searchTerms": keywords,
        "maxItems": 10,
        "feedPages": 1,
        "priceMax": 2000,
        "includeDetails": False,
        "newListingsOnly": False
    }

    run = client.actor(ACTOR_ID).call(
        run_input=run_input
    )

    if not run:
        raise RuntimeError("Apify не вернул результат запуска")

    dataset = client.dataset(
        run["defaultDatasetId"]
    )

    return list(dataset.iterate_items())


async def search_goofish(keywords):
    return await asyncio.to_thread(
        run_search,
        keywords
    )