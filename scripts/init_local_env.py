"""Generate a secure local .env file without hand-editing placeholder secrets."""
from __future__ import annotations

import argparse
import secrets
from pathlib import Path


def generate_env_content(template: str) -> str:
    """Replace local credential placeholders with independent random secrets."""
    database_password = secrets.token_hex(32)  # URL-safe for PostgreSQL URLs.
    read_token = secrets.token_urlsafe(48)
    admin_token = secrets.token_urlsafe(48)
    replacements = {
        "POSTGRES_PASSWORD": database_password,
        "METRICGUARD_DATABASE_URL": (
            f"postgresql://metricguard:{database_password}@localhost:5432/metricguard"
        ),
        "METRICGUARD_DB_PASSWORD": database_password,
        "METRICGUARD_API_TOKEN": read_token,
        "METRICGUARD_ADMIN_TOKEN": admin_token,
    }
    output = []
    replaced = set()
    for line in template.splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key = line.split("=", 1)[0]
            if key in replacements:
                line = f"{key}={replacements[key]}"
                replaced.add(key)
        output.append(line)
    missing = set(replacements) - replaced
    if missing:
        raise ValueError(f"Environment template is missing required keys: {', '.join(sorted(missing))}")
    if len({database_password, read_token, admin_token}) != 3:
        raise RuntimeError("Secret generation did not produce independent credentials.")
    return "\n".join(output) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(".env"))
    parser.add_argument("--force", action="store_true", help="Replace an existing output file.")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[1]
    template_path = repo_root / ".env.example"
    if not template_path.is_file():
        parser.error(f"Environment template not found: {template_path}")
    if args.output.exists() and not args.force:
        parser.error(f"{args.output} already exists; use --force to replace it.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    content = generate_env_content(template_path.read_text(encoding="utf-8"))
    args.output.write_text(content, encoding="utf-8")
    try:
        args.output.chmod(0o600)
    except OSError:
        pass  # Windows may not support POSIX permission bits.
    print(f"Created {args.output}. Keep this file private; its secrets are not displayed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
