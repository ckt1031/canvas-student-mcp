# canvas-student-mcp

Canvas LMS MCP server for students

Set `CANVAS_API_BASE` to your Canvas origin (e.g. `https://canvas.ust.hk`) and
`CANVAS_API_TOKEN` to your access token in the environment or a local `.env`.
The server also accepts `CANVAS_ACCESS_TOKEN` as a fallback.

Run `uv run canvas-student-mcp` from the project directory to start the stdio
server. Use `get_me` for the authenticated user.

## HTTP with OIDC

HTTP authentication defaults to enabled. Stdio ignores the HTTP settings.
Everyone who signs in uses the same Canvas token, so restrict access to the
OIDC application at your provider.

1. Copy the HTTP settings from `.env.example` into `.env`. Set `MCP_BASE_URL`
   to the public server URL without `/mcp`, such as `https://mcp.example.com`.
   For local Compose development, use `http://localhost:8015`.
2. Register a confidential web client with the callback
   `${MCP_BASE_URL}/auth/callback`. Set `MCP_OIDC_CLIENT_ID`,
   `MCP_OIDC_CLIENT_SECRET`, and `MCP_OIDC_CONFIG_URL` (the provider's
   discovery document URL). Set `MCP_OIDC_AUDIENCE` if your provider requires
   an API audience. The default verifier expects JWT access tokens.
3. Run `docker compose up -d --build` and connect your MCP client to
   `${MCP_BASE_URL}/mcp`. Without Docker, run
   `uv run fastmcp run server.py:mcp --transport http --port 8015`.

`MCP_OIDC_SCOPES` lists the space-separated scopes advertised to clients.
The default is `openid offline_access`. Enable refresh tokens at your provider
and ensure the client requests the scopes your provider requires.

FastMCP encrypts OAuth state, including issued refresh tokens, on disk.
Compose keeps it in the `oauth-data` volume across container replacements.
Keep the client secret stable. Rotating it or deleting the volume requires
clients to sign in again. Use a single server instance with this file store.

For trusted local use only, `MCP_HTTP_AUTH_ENABLED=false` allows anyone who
can reach the HTTP endpoint to read the configured Canvas account.

## Tools

| List tool | Single tool | `order_by` options (default first) |
| --- | --- | --- |
| `get_courses` | `get_course` | `name`, `course_code`, `id` |
| `get_assignments` | `get_assignment` | `due_at`, `name`, `position` |
| `get_announcements` | `get_announcement` | `recent_activity`, `title`, `position` |
| `get_modules` | `get_module` | _(course order)_ |
| `get_pages` | `get_page` | `updated_at`, `title`, `created_at` |
| `get_files` | `get_file` | `created_at`, `name`, `size`, `updated_at`, `content_type` |
| _(none)_ | `get_home_page` | _(single only)_ |
| `get_tabs` | _(none)_ | _(position order)_ |

Lists default to `page=1` and `per_page=20` (maximum 100). Courses default to
active enrollments and support `descending`. Assignments and announcements
require a `course_id` and accept an optional `search_term`.

`get_tabs(course_id)` returns the full navigation tab list in position order
with no pagination parameters, because Canvas ignores them on this endpoint.
Hidden tabs do not appear for students.

`get_home_page(course_id)` returns the course front page with its body
converted to plain text, using the same shape as `get_page`. Courses without
a front page set return a Canvas 404 error. On some courses this works even
where the `get_pages` list returns 404 because pages are disabled, and the
same page is also reachable with `get_page` by its slug.

`get_files(course_id)` defaults to `order_by="created_at"` with
`descending=True`, plus `search_term` and pagination. Courses that hide the
files tab return a Canvas 403 error from `get_files`, while `get_folder`
also returns a Canvas 403 error there. `get_file(course_id, file_id)`
works in every course, including files linked from modules, and returns a
signed download URL. Download that URL exactly as returned, including the
`verifier` query parameter, and no Canvas token is needed. Stripping the
verifier makes Canvas return a login page instead of the file. Pair it with
`get_folder(course_id, folder_id)` for folder metadata and file counts in
courses that allow the files tab.

Pages work the other way around from courses. `get_pages(course_id)` defaults
to `order_by="updated_at"` with `descending=True`, `published=True`, and the
shared pagination. Set `published` to `false` for unpublished pages only or to
null for all pages, and combine it with `search_term` and pagination as needed.
`get_page(course_id, page_url)` accepts the page URL slug from a list result
or its numeric `page_id` as text, and returns the body converted to plain
text. Courses with pages disabled return a Canvas 404 error from both tools.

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
