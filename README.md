# canvas-student-mcp

Canvas LMS MCP server for students

Set `CANVAS_API_BASE` to your Canvas origin (e.g. `https://canvas.ust.hk`) and
`CANVAS_API_TOKEN` to your access token in the environment or a local `.env`.
The server also accepts `CANVAS_ACCESS_TOKEN` as a fallback.

Run `uv run canvas-student-mcp` from the project directory to start the stdio
server. Use `get_me` for the authenticated user.

| List tool | Single tool | `order_by` options (default first) |
| --- | --- | --- |
| `get_courses` | `get_course` | `name`, `course_code`, `id` |
| `get_assignments` | `get_assignment` | `due_at`, `name`, `position` |
| `get_announcements` | `get_announcement` | `recent_activity`, `title`, `position` |
| `get_modules` | `get_module` | _(course order)_ |

Lists default to `page=1` and `per_page=20` (maximum 100). Courses default to
active enrollments and support `descending`. Assignments and announcements
require a `course_id` and accept an optional `search_term`.

`get_modules` and `get_module` accept `include_items` and
`include_content_details` (both default true), `search_term` on the list, and
pagination on the list. Items come back nested inside each module. Content
details add lock state for every item, plus points possible on assignment and
quiz items and display fields on file items, where Canvas provides them. Due
dates stay on the assignment itself, so use `get_assignment` for those.

Use `get_grade(course_id, assignment_id)` for your Canvas grade, numeric score
and points possible. Each assessed rubric criterion includes its description,
points, maximum, rating and comments when available. Canvas may release rubric
feedback while the overall score is still null.
