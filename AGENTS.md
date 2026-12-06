# Agent notes

This repository is the standard every jmmana repository follows. Read
[STANDARD.md](STANDARD.md) before creating a repository or changing a README.

- The drawing code is stdlib-only Python 3.11+, because the action runs on the runner's
  `python3` with no installs. Do not add dependencies to `showcase/`.
- Run `uv run --group dev pytest` and `uv run --group dev ruff check showcase tests`.
- A change that renames files, inputs or config keys is breaking: tag it `v2`, not `v1`
  (STANDARD.md section 7).
- Never put a contact or a name in `showcase/author.toml` that the owner has not given.
