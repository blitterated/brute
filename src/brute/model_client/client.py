from openai import OpenAI, AsyncOpenAI

import brute.secrets as api
from brute.config import BruteSettings


def create(settings: BruteSettings):
    client = OpenAI(
        base_url=settings.model_client.base_url,
        api_key=api.get_key(settings),
    )
    return client


def create_async(settings: BruteSettings):
    async_client = AsyncOpenAI(
        base_url=settings.model_client.base_url,
        api_key=api.get_key(settings),
    )
    return async_client
