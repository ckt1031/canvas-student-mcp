import pytest
from fastmcp import Client

from canvas_student_mcp.server import mcp


@pytest.mark.live
async def test_live_get_me(live_canvas_credentials):
    async with Client(mcp) as client:
        result = await client.call_tool("get_me", {})

    assert result.data.id > 0
    assert result.data.name


@pytest.mark.live
async def test_live_get_courses(live_canvas_credentials):
    async with Client(mcp) as client:
        result = await client.call_tool("get_courses", {"per_page": 2})

    assert len(result.data) <= 2
    assert all(course.id > 0 for course in result.data)
