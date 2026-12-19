# Canvas Student MCP

A read-only Model Context Protocol (MCP) server for Canvas LMS student accounts. It gives AI assistants access to your courses, assignments, grades, announcements, modules, pages, files, and navigation tabs, and converts Canvas HTML content into plain text before returning results.

Every tool reads from the Canvas REST API without modifying course data, retries rate-limited (`429`) responses, and runs either locally over stdio or remotely over HTTP with optional OpenID Connect (OIDC) authentication.

## Requirements

- Python 3.14 or newer and [`uv`](https://docs.astral.sh/uv/) (or Docker for containerized HTTP deployment)
- A Canvas LMS account and a personal access token (created in Canvas under Account -> Settings -> Approved Integrations -> New Access Token, or see [this guide](https://tsun1031.xyz/posts/retrieving-instructure-canvas-lms-token) if your school disables token creation in the web UI)

## Quick start

Clone the repository and configure your Canvas URL and token:

```bash
git clone https://github.com/ckt1031/canvas-student-mcp.git
cd canvas-student-mcp
cp .env.example .env
```

Set `CANVAS_API_BASE` to your Canvas origin (for example `https://canvas.ust.hk`) and `CANVAS_API_TOKEN` to your personal access token in `.env` or your environment. `CANVAS_ACCESS_TOKEN` is also accepted as a fallback.

Start the stdio server from the project directory:

```bash
uv run canvas-student-mcp
```

To connect an MCP client such as Claude Desktop or Cursor over stdio, add a server entry pointing to the repository directory:

```json
{
  "mcpServers": {
    "canvas": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/canvas-student-mcp",
        "run",
        "canvas-student-mcp"
      ],
      "env": {
        "CANVAS_API_BASE": "https://canvas.example.edu",
        "CANVAS_API_TOKEN": "your-canvas-token"
      }
    }
  }
}
```

If `.env` is already configured in the repository directory, you can omit the `env` block.

## HTTP deployment with OIDC

HTTP authentication is turned on by default. Stdio ignores all HTTP settings. Because everyone who signs in through the HTTP endpoint uses the same configured Canvas token, restrict access to the OIDC application at your identity provider.

1. Fill in the HTTP settings in `.env` (starting from `.env.example`). Set `MCP_BASE_URL` to the public server URL without `/mcp`, such as `https://mcp.example.com`. For local Docker Compose testing, use `http://localhost:8015`.
2. Register a confidential web client at your OIDC provider with the callback `${MCP_BASE_URL}/auth/callback`. Set `MCP_OIDC_CLIENT_ID`, `MCP_OIDC_CLIENT_SECRET`, and `MCP_OIDC_CONFIG_URL` (the provider's discovery document URL). Set `MCP_OIDC_AUDIENCE` if your provider requires an API audience. The default verifier expects JWT access tokens.
3. Build and start the container:

```bash
docker compose up -d --build
```

Docker Compose binds `127.0.0.1:${MCP_HOST_PORT:-8015}` to container port `8000` and serves the MCP endpoint at `${MCP_BASE_URL}/mcp`. Put a TLS reverse proxy in front of it for public deployments. Without Docker, run:

```bash
uv run fastmcp run server.py:mcp --transport http --port 8015
```

`MCP_OIDC_SCOPES` lists the space-separated scopes advertised to clients (default: `openid offline_access`). Turn on refresh tokens at your provider and make sure the client requests the scopes your provider requires.

FastMCP encrypts OAuth state, including issued refresh tokens, on disk. Docker Compose keeps it in the `oauth-data` volume across container replacements. Keep `MCP_OIDC_CLIENT_SECRET` stable: rotating it or deleting the volume requires clients to sign in again. Run a single server instance with this file store.

For trusted local use only, setting `MCP_HTTP_AUTH_ENABLED=false` disables HTTP authentication and lets anyone who can reach the endpoint read the configured Canvas account.

## Environment variables

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `CANVAS_API_BASE` | Yes | — | Canvas origin or API base URL (normalized to `/api/v1`) |
| `CANVAS_API_TOKEN` | Yes | — | Canvas personal access token (`CANVAS_ACCESS_TOKEN` accepted as fallback) |
| `MCP_HOST_PORT` | No | `8015` | Host port mapped by Docker Compose to container port `8000` |
| `MCP_HTTP_AUTH_ENABLED` | No | `true` | Turn HTTP OIDC authentication on (`true`) or off (`false`) |
| `MCP_BASE_URL` | HTTP auth | — | Public server URL without `/mcp` |
| `MCP_OIDC_CLIENT_ID` | HTTP auth | — | OIDC client ID |
| `MCP_OIDC_CLIENT_SECRET` | HTTP auth | — | OIDC client secret (also keys FastMCP's encrypted OAuth store) |
| `MCP_OIDC_CONFIG_URL` | HTTP auth | — | Provider `.well-known/openid-configuration` URL |
| `MCP_OIDC_SCOPES` | No | `openid offline_access` | Space-separated OAuth scopes advertised to clients |
| `MCP_OIDC_AUDIENCE` | No | — | Optional API audience passed to the OIDC verifier |

## Available tools

| List tool | Single tool | `order_by` options (default first) |
| --- | --- | --- |
| _(none)_ | `get_me` | Authenticated Canvas user |
| `get_courses` | `get_course` | `name`, `course_code`, `id` |
| `get_tabs` | _(none)_ | _(position order)_ |
| `get_assignments` | `get_assignment`, `get_grade`, `get_rubric_assessment` | `due_at`, `name`, `position` |
| `get_rubrics` | `get_rubric` | _(course order)_ |
| `get_announcements` | `get_announcement` | `recent_activity`, `title`, `position` |
| `get_modules` | `get_module` | _(course order)_ |
| `get_pages` | `get_page`, `get_home_page` | `updated_at`, `title`, `created_at` |
| `get_files` | `get_file`, `get_folder` | `created_at`, `name`, `size`, `updated_at`, `content_type` |

Paginated list tools default to `page=1` and `per_page=20` (max `100`). Assignments, announcements, modules, pages, and files accept `search_term`.

- `get_courses` defaults to active enrollments (`enrollment_state="active"`) and supports `descending`.
  Course summaries include the term name and enrollment grades when available.
- `get_assignments` lists availability, deadlines, submission options, status and grades. Use `get_assignment` for instructions, rubrics and score statistics.
- `get_announcements` keeps full message text, author name, posting time, link, pinned and read status.
- `get_tabs` returns the full visible tab list with no pagination.
- `get_pages` defaults to `descending=True` and `published=True` (`false` for unpublished, `null` for all). `get_page` takes a slug or numeric `page_id`, and `get_home_page` returns the course front page even when the Pages tab is disabled (returning `404` if none is set).
- `get_files` lists metadata and access dates with `descending=True` by default. Use `get_file` for signed downloads. Courses that hide the Files tab return `403` on `get_files` and `get_folder`, whereas `get_file` still works for module-linked files and returns a pre-signed URL (keep the `verifier` query parameter intact, and no Canvas token is needed to download it).
- `get_modules` includes item links by default. Set `include_content_details=True` for dates and lock details or `include_items=False` for headers only. `get_module` still includes full items and content details by default.
- `list_recent_grade_changes` scans all pages of active available courses or explicit `course_ids`. It returns the latest visible grade per assignment since an inclusive timezone-aware `since` (default 7 days ago), newest first. Check `failed_courses` for incomplete coverage. Among `checked_course_ids`, `empty_course_ids` had no visible dated grades even before filtering. Earlier revisions of a grade are unavailable.
- `get_grade` returns your grade, score, and points possible for an assignment. Use `get_rubric_assessment` for your per-criterion rubric feedback (feedback may appear while `score` is still `null`), and `get_rubrics` / `get_rubric` for rubric definitions themselves.

## Development

Install dependencies (including dev tools) and run linting, formatting, and type checks:

```bash
uv sync
uv run ruff check .
uv run ruff format .
uv run ty check .
```

Run the offline MCP and Canvas API tests with:

```bash
uv run pytest
```

Live smoke tests for `get_me` and `get_courses` use the configured Canvas credentials and run only when explicitly requested:

```bash
uv run pytest --live -m live
```

## License

Apache License 2.0. See [LICENSE](LICENSE).
