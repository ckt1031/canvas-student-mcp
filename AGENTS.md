## Agent Instructions

Do not add additional pytests unless specifically clarified or instructed, but if pytests are added, it means that the author added them for a reason, so do not remove them.

### Code Style and Cleanliness

- Minimal code is preferred. Avoid unnecessary complexity and over-engineering.
- Focus on clarity and maintainability.
- Follow PEP 8 style guidelines for Python code.
- Use meaningful variable and function names.
- Include brief comments on non-obvious code sections to explain their purpose.

### Pydantic Models

- Avoid defaulting fields to `T | None = None` unless Canvas conditionally omits the key.
- Use `T` for fields that are always present and non-null.
- Use `T | None` (without `= None`) for fields whose key Canvas always sends, even when the value can be `null`.
- Use `T | None = None` (or `Field(default_factory=...)`) only for conditionally omitted fields (e.g., `include[]` expansions, polymorphic/item-type-specific keys, permission-gated fields, or date-restricted course stubs), and add a brief comment when non-obvious.
- Only model important fields; rely on `extra="ignore"` to drop unneeded upstream fields.

### Code Verify (Mandatory)

You might not need to manually sort imports, run `uv run ruff format .` to automatically sort imports and fix formatting issues.

However, always run both checks before considering work complete:

```bash
uv run ty check <affected_files>   # Type checking
uv run ruff check <affected_files> # Linting
```

Fix all reported issues.

Common ruff issues:

- Unused imports, unused variables
- Formatting/style violations
