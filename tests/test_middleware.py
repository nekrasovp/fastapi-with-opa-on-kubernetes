from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.adapters.opa_adapter import OPAUnavailableError
from app.infrastructure.middleware import OPAMiddleware


class FakeOPAAdapter:
    def __init__(self, *, allowed: bool = True, available: bool = True) -> None:
        self.allowed = allowed
        self.available = available
        self.last_input = None

    async def check_permission(self, input_data):
        self.last_input = input_data
        if not self.available:
            raise OPAUnavailableError
        return self.allowed


def make_client(adapter: FakeOPAAdapter) -> TestClient:
    app = FastAPI()
    app.add_middleware(OPAMiddleware, opa_adapter=adapter)

    @app.get("/health/liveness")
    async def health():
        return {"status": "alive"}

    @app.post("/v1/admin/users/alice")
    async def update_user():
        return {"status": "updated"}

    @app.get("/healthcare")
    async def non_health_route():
        return {"status": "protected"}

    return TestClient(app)


def test_health_endpoint_bypasses_authorization() -> None:
    adapter = FakeOPAAdapter(allowed=False)

    with make_client(adapter) as client:
        response = client.get("/health/liveness")

    assert response.status_code == 200
    assert adapter.last_input is None


def test_health_prefix_does_not_bypass_authorization() -> None:
    adapter = FakeOPAAdapter(allowed=False)

    with make_client(adapter) as client:
        response = client.get("/healthcare")

    assert response.status_code == 403
    assert adapter.last_input is not None


def test_denied_request_returns_forbidden() -> None:
    with make_client(FakeOPAAdapter(allowed=False)) as client:
        response = client.post("/v1/admin/users/alice")

    assert response.status_code == 403
    assert response.json() == {"detail": "Forbidden"}


def test_unavailable_opa_returns_service_unavailable() -> None:
    with make_client(FakeOPAAdapter(available=False)) as client:
        response = client.post("/v1/admin/users/alice")

    assert response.status_code == 503
    assert response.json() == {"detail": "Authorization service unavailable"}


def test_request_context_is_normalized_for_opa() -> None:
    adapter = FakeOPAAdapter()

    with make_client(adapter) as client:
        response = client.post(
            "/v1/admin/users/alice",
            headers={"X-User-Roles": "READER, ADMIN_ROLE "},
        )

    assert response.status_code == 200
    assert adapter.last_input == {
        "path": ["v1", "admin", "users", "alice"],
        "roles": ["READER", "ADMIN_ROLE"],
        "method": "POST",
    }
