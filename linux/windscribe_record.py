#!/usr/bin/env python3
"""Inspect and repair the local Windscribe POSIX account record.

Requires Python 3.9+. No root privileges or external dependencies.
Does not change server account status or subscription.
"""
import argparse
import os
import re
import sys
import signal
import time
import tempfile
from datetime import datetime, timezone
from pathlib import Path

KEY = b"locationData2"
SECTION = b"General"


def record_lines(data):
    section = None
    matches = []
    offset = 0
    for line in data.splitlines(keepends=True):
        body = line.strip()
        if offset == 0:
            body = body.removeprefix(b"\xef\xbb\xbf")
        if body.startswith(b"[") and body.endswith(b"]"):
            section = body[1:-1]
        elif section == SECTION and re.match(rb"^locationData2\s*=", body):
            matches.append((offset, offset + len(line), line))
        offset += len(line)
    if len(matches) > 1:
        raise ValueError("Duplicate record: refusing to modify the file.")
    return matches


def current_config():
    base = Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))
    if not base.is_absolute():
        raise ValueError("XDG_CONFIG_HOME must be absolute.")
    return base / "Windscribe" / "location.conf"


def safe_read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Not a regular, non-symlink file: {path}")
    st = path.stat()
    if st.st_uid != os.getuid():
        raise ValueError(f"File is not owned by current user: {path}")
    return path.read_bytes()


def client_processes():
    result = []
    for p in Path("/proc").glob("[0-9]*/comm"):
        try:
            if p.stat().st_uid != os.getuid():
                continue
            name = p.read_text().strip().lower()
            if name not in {"windscribe", "windscribe-cli", "windscribe-gui"}:
                continue
            # Avoid signalling unrelated processes that only share a process name.
            executable = Path(os.readlink(p.parent / "exe")).name.lower()
            if executable in {"windscribe", "windscribe-cli", "windscribe-gui"}:
                result.append(int(p.parent.name))
        except (OSError, UnicodeError, ValueError):
            pass
    return result


def running():
    return bool(client_processes())


def close_client(timeout=10):
    for pid in client_processes():
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    deadline = time.monotonic() + timeout
    while running() and time.monotonic() < deadline:
        time.sleep(0.2)
    if running():
        raise ValueError("Client did not exit gracefully; no configuration changes made.")


def preview_hex(line):
    # Display the exact stored representation, not decrypted credentials.
    value = line.partition(b"=")[2].strip()
    prefix = value[:32].hex(" ").upper()
    return f"{prefix}{' ...' if len(value) > 32 else ''} ({len(value)} stored bytes; encoded)"


def backup(data, directory):
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    with tempfile.NamedTemporaryFile(
        prefix=f"location-{stamp}-", suffix=".conf.bak", dir=directory, delete=False
    ) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
        return Path(f.name)


def replace(path, expected, new):
    if safe_read(path) != expected:
        raise ValueError("Configuration changed since inspection. Retry after closing Windscribe.")
    mode = path.stat().st_mode & 0o777
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".location-", delete=False) as f:
            tmp = Path(f.name)
            os.fchmod(f.fileno(), mode)
            f.write(new)
            f.flush()
            os.fsync(f.fileno())
        if safe_read(path) != expected:
            raise ValueError("Configuration changed; no replacement performed.")
        os.replace(tmp, path)
        if safe_read(path) != new:
            raise ValueError("Verification failed; retain the backup.")
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def restore_record(data, line):
    found = record_lines(data)
    if found:
        start, end, prior = found[0]
        newline = b"\r\n" if prior.endswith(b"\r\n") else b"\n" if prior.endswith(b"\n") or end < len(data) else b""
        return data[:start] + line.rstrip(b"\r\n") + newline + data[end:]
    # Insert into the existing General group, or append a new group.
    match = re.search(rb"(?m)^\[General\][ \t]*\r?$", data)
    if match:
        end = match.end()
        newline = b"\r\n" if b"\r\n" in data else b"\n"
        if data[end:end + 1] == b"\n":
            end += 1
            return data[:end] + line.rstrip(b"\r\n") + newline + data[end:]
        return data[:end] + newline + line.rstrip(b"\r\n") + newline + data[end:]
    newline = b"\r\n" if b"\r\n" in data else b"\n"
    prefix = b"" if not data or data.endswith(b"\n") else newline
    return data + prefix + b"[General]" + newline + line.rstrip(b"\r\n") + newline


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["status", "clear", "restore"], nargs="?", default="status")
    p.add_argument("--config", type=Path, help="Explicit user-owned QSettings file")
    p.add_argument("--backup-dir", type=Path, default=Path.home() / ".local/state/windscribe-record/backups")
    p.add_argument("--from-backup", type=Path)
    p.add_argument("--kill-client", action="store_true", help="Request graceful exit of the current user's desktop client before applying")
    p.add_argument("--no-backup", action="store_true", help="Skip backup for clear only (requires --apply)")
    p.add_argument("--hex", action="store_true", help="Show a limited hex preview of the stored encoded value")
    p.add_argument("--version", action="version", version="Windscribe Record Maintenance 1.0.0")
    p.add_argument("--apply", action="store_true", help="Perform the requested change; otherwise preview only")
    args = p.parse_args()
    if args.no_backup and (args.action != "clear" or not args.apply):
        p.error("--no-backup requires clear --apply")
    if args.kill_client and (args.action == "status" or not args.apply):
        p.error("--kill-client requires a change action with --apply")
    if os.geteuid() == 0:
        p.error("Run as your normal desktop user, not root or sudo.")
    try:
        path = args.config or current_config()
        print(f"Config: {path}")
        if not path.exists() and not path.is_symlink():
            print("Configuration not found. No files changed.")
            return 0 if args.action == "status" else 1
        data = safe_read(path)
        found = record_lines(data)
        print("Record:", "present" if found else "not found")
        if args.hex and found:
            print("Stored HEX preview:", preview_hex(found[0][2]))
        if args.action == "status":
            return 0
        if args.action == "clear":
            if not found:
                print("No change needed.")
                return 0
            start, end, _ = found[0]
            new = data[:start] + data[end:]
        else:
            if not args.from_backup:
                raise ValueError("restore requires --from-backup PATH")
            source = record_lines(safe_read(args.from_backup))
            if not source:
                raise ValueError("Backup does not contain the target record.")
            new = restore_record(data, source[0][2])
        if new == data:
            print("No change needed.")
            return 0
        if not args.apply:
            print("Preview only. No changes made. Use --apply to confirm.")
            return 0
        if running():
            if not args.kill_client:
                raise ValueError("Disconnect and exit the Windscribe desktop app first.")
            close_client()
            if safe_read(path) != data:
                raise ValueError("Configuration changed while closing the client; run status and retry.")
        if args.no_backup:
            print("WARNING: backup explicitly disabled.")
        else:
            saved = backup(data, args.backup_dir)
            print(f"Backup: {saved} (private; do not share)")
        replace(path, data, new)
        print("Change verified. Server account status is unchanged.")
        return 0
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
