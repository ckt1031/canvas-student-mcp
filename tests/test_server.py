import pytest


async def test_tool_discovery(mcp_client, canvas_transport):
    tools = await mcp_client.list_tools()

    assert len(tools) == 20
    assert all(tool.annotations.read_only_hint for tool in tools)
    assert "api" not in tools[0].input_schema["properties"]


async def test_get_me_uses_injected_canvas_api(mcp_client, canvas_transport):
    result = await mcp_client.call_tool("get_me", {})

    assert result.data.id == 42
    assert result.data.name == "Test Student"
    assert len(canvas_transport) == 1


async def test_get_courses_projects_restricted_stub(mcp_client, canvas_transport):
    result = await mcp_client.call_tool("get_courses", {})

    assert [course.id for course in result.data] == [1, 2]
    assert result.data[0].name is None
    assert result.data[0].access_restricted_by_date is True
    assert "enrollment_state=active" in str(canvas_transport[0].url)


async def test_get_course_converts_html(mcp_client, canvas_transport):
    result = await mcp_client.call_tool("get_course", {"course_id": 7})

    assert "Welcome students" in result.data.syllabus_body


async def test_invalid_page_size_fails_before_request(mcp_client, canvas_transport):
    result = await mcp_client.call_tool(
        "get_courses", {"per_page": 101}, raise_on_error=False
    )

    assert result.is_error
    assert canvas_transport == []


@pytest.mark.parametrize("course_id", [0, -1])
async def test_invalid_course_id_fails_before_request(
    mcp_client, canvas_transport, course_id
):
    result = await mcp_client.call_tool(
        "get_course", {"course_id": course_id}, raise_on_error=False
    )

    assert result.is_error
    assert canvas_transport == []
