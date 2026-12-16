import typing

import httpx
import pytest

import rcs.environment
from rcs.client import AsyncPinnacle, Pinnacle, _accept_base_url


def _recording_transport(seen: typing.List[httpx.URL]) -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.url)
        return httpx.Response(500, json={})

    return httpx.MockTransport(handler)


def test_base_url_receives_requests() -> None:
    seen: typing.List[httpx.URL] = []
    client = Pinnacle(
        api_key="test",
        base_url="https://proxy.example",
        httpx_client=httpx.Client(transport=_recording_transport(seen)),
    )
    with pytest.raises(Exception):
        client.webhooks.get(identifiers=["+14155550123"], request_options={"max_retries": 0})
    assert [url.host for url in seen] == ["proxy.example"]


async def test_async_base_url_receives_requests() -> None:
    seen: typing.List[httpx.URL] = []
    client = AsyncPinnacle(
        api_key="test",
        base_url="https://proxy.example",
        httpx_client=httpx.AsyncClient(transport=_recording_transport(seen)),
    )
    with pytest.raises(Exception):
        await client.webhooks.get(identifiers=["+14155550123"], request_options={"max_retries": 0})
    assert [url.host for url in seen] == ["proxy.example"]


class _MultiHostEnvironment:
    def __init__(self, *, base: str, voice: str):
        self.base = base
        self.voice = voice


class _MultiHostClient:
    def __init__(self, *, environment: typing.Any = None, api_key: str):
        pass


def test_base_url_becomes_an_environment_for_multi_host_clients(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(rcs.environment, "PinnacleEnvironment", _MultiHostEnvironment)
    kwargs = _accept_base_url(_MultiHostClient, {"api_key": "test", "base_url": "https://proxy.example"})
    assert "base_url" not in kwargs
    environment = kwargs["environment"]
    assert (environment.base, environment.voice) == ("https://proxy.example", "https://proxy.example")


def test_unset_base_url_keeps_the_default_environment() -> None:
    assert _accept_base_url(_MultiHostClient, {"api_key": "test", "base_url": None}) == {"api_key": "test"}
    assert _accept_base_url(_MultiHostClient, {"api_key": "test"}) == {"api_key": "test"}
