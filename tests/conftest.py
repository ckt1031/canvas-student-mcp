import os
from collections.abc import AsyncIterator
from typing import Any

import httpx
import pytest
from fastmcp import Client

from canvas_student_mcp.server import mcp


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--live", action="store_true", help="run live Canvas tests")


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    if config.getoption("--live"):
        return
    skip_live = pytest.mark.skip(reason="pass --live to use the real Canvas API")
    for item in items:
        if "live" in item.keywords:
            item.add_marker(skip_live)


@pytest.fixture
async def mcp_client() -> AsyncIterator[Client]:
    async with Client(mcp) as client:
        yield client


@pytest.fixture
def canvas_transport(monkeypatch: pytest.MonkeyPatch) -> list[httpx.Request]:
    requests: list[httpx.Request] = []

    def respond(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.url.path.endswith("/users/self"):
            return httpx.Response(
                200,
                json={
                    "id": 42,
                    "name": "Test Student",
                    "short_name": "Test",
                    "sortable_name": "Student, Test",
                },
            )
        if request.url.path.endswith("/courses"):
            return httpx.Response(
                200,
                json=[
                    {
                        "id": 2,
                        "name": "Zoology",
                        "course_code": "BIO2",
                        "access_restricted_by_date": False,
                    },
                    {"id": 1, "access_restricted_by_date": True},
                ],
            )
        if "/courses/7" in request.url.path:
            return httpx.Response(
                200,
                json={
                    "id": 7,
                    "name": "Course",
                    "access_restricted_by_date": False,
                    "syllabus_body": "<p>Welcome <strong>students</strong></p>",
                },
            )
        return httpx.Response(
            404, json={"errors": [{"message": "Unexpected fixture request"}]}
        )

    def make_client(**kwargs: Any) -> httpx.AsyncClient:
        return httpx.AsyncClient(transport=httpx.MockTransport(respond), **kwargs)

    monkeypatch.setattr("canvas_student_mcp.api.base.AsyncClient", make_client)
    monkeypatch.setenv("CANVAS_API_BASE", "https://canvas.example.edu")
    monkeypatch.setenv("CANVAS_API_TOKEN", "fixture-token")
    return requests


@pytest.fixture
def live_canvas_credentials(pytestconfig: pytest.Config) -> None:
    if not pytestconfig.getoption("--live"):
        pytest.skip("pass --live to use the real Canvas API")
    from dotenv import find_dotenv, load_dotenv

    load_dotenv(find_dotenv(usecwd=True))
    if not os.getenv("CANVAS_API_BASE") or not (
        os.getenv("CANVAS_API_TOKEN") or os.getenv("CANVAS_ACCESS_TOKEN")
    ):
        pytest.fail("Live tests require CANVAS_API_BASE and a Canvas API token")
