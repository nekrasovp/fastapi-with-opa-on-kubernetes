import asyncio

import httpx

from app.adapters.opa_adapter import OPAAdapter, OPAUnavailableError


def run(coroutine):
    return asyncio.run(coroutine)


def test_adapter_returns_policy_decision() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/data/sample"
        return httpx.Response(200, json={"result": {"allow": True}})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    adapter = OPAAdapter(
        "http://opa/v1/data/sample",
        "http://opa/health",
        client=client,
    )

    try:
        assert run(adapter.check_permission({"method": "GET"})) is True
    finally:
        run(adapter.close())


def test_adapter_fails_closed_on_invalid_decision() -> None:
    async def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"result": {}})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    adapter = OPAAdapter(
        "http://opa/v1/data/sample",
        "http://opa/health",
        client=client,
    )

    try:
        try:
            run(adapter.check_permission({"method": "POST"}))
        except OPAUnavailableError:
            pass
        else:
            raise AssertionError("an invalid OPA response must not allow a request")
    finally:
        run(adapter.close())


def test_adapter_fails_closed_on_non_object_response() -> None:
    async def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=[{"allow": True}])

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    adapter = OPAAdapter(
        "http://opa/v1/data/sample",
        "http://opa/health",
        client=client,
    )

    try:
        try:
            run(adapter.check_permission({"method": "POST"}))
        except OPAUnavailableError:
            pass
        else:
            raise AssertionError("a non-object OPA response must fail closed")
    finally:
        run(adapter.close())


def test_readiness_reflects_opa_health() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        status_code = 200 if request.url.params.get("ready") == "true" else 503
        return httpx.Response(status_code)

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    adapter = OPAAdapter(
        "http://opa/v1/data/sample",
        "http://opa/health?ready=true",
        client=client,
    )
    unavailable_adapter = OPAAdapter(
        "http://opa/v1/data/sample",
        "http://opa/health?ready=false",
        client=client,
    )

    try:
        assert run(adapter.is_ready()) is True
        assert run(unavailable_adapter.is_ready()) is False
    finally:
        run(adapter.close())
