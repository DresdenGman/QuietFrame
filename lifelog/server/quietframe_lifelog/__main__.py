"""Command line entry point; serving requires an owner digest unless explicitly in dev mode."""
import argparse
import os
import re
import secrets
from pathlib import Path

from .auth import sha256_hex


def _new_owner_token() -> str:
    return "llo_" + secrets.token_urlsafe(32)


def main() -> None:
    from dotenv import load_dotenv
    load_dotenv(Path.cwd() / ".env")
    parser = argparse.ArgumentParser(prog="quietframe-lifelog")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("owner-token")
    serve = commands.add_parser("serve")
    serve.add_argument("--dev", action="store_true", help="Generate an ephemeral owner token when not configured")
    args = parser.parse_args()
    if args.command == "owner-token":
        token = _new_owner_token()
        print(token)
        print(f"LIFELOG_OWNER_TOKEN_SHA256={sha256_hex(token)}")
        return
    host = os.getenv("LIFELOG_HOST", "127.0.0.1")
    port = int(os.getenv("LIFELOG_PORT", "8090"))
    if args.dev and host not in {"127.0.0.1", "::1", "localhost"}:
        parser.error("--dev must bind to a loopback host")
    owner_hash = os.getenv("LIFELOG_OWNER_TOKEN_SHA256")
    if not owner_hash:
        if not args.dev:
            parser.error("LIFELOG_OWNER_TOKEN_SHA256 is required; create an owner-token or use --dev locally")
        token = _new_owner_token()
        owner_hash = sha256_hex(token)
        print(f"Development owner token (one time): {token}", flush=True)
    if not re.fullmatch(r"[a-fA-F0-9]{64}", owner_hash):
        parser.error("LIFELOG_OWNER_TOKEN_SHA256 must be a 64-character hex digest")
    import uvicorn

    from .app import create_app
    uvicorn.run(create_app(owner_token_sha256=owner_hash), host=host, port=port)


if __name__ == "__main__":
    main()
