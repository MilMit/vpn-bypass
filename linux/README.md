# Account Record Cleaner — Linux

[فارسی](README.fa.md) · [Repository](../README.md) · [Windows guide](../README.windows.md) · [Changelog](CHANGELOG.md)

**Linux version 1.0.0** | Python 3.9+ | no third-party Python packages | no root privileges

## 1. What this tool does

A standalone Python implementation for inspecting and maintaining the local Windscribe desktop configuration. It targets the account record in the POSIX client's Qt QSettings store. It is not a VPN, a modified client or a subscription manager. It does not change server-side account status, extend a subscription, or modify networking, firewall rules, binaries or privileged services.

Use it only for authorized maintenance of your own local settings and comply with Windscribe's terms. The client can recreate the record. Do not use it to evade service restrictions.

## 2. Supported environments and requirements

- Linux desktop; Ubuntu 26.04 local inspection, backup creation and record removal have been confirmed.
- Python 3.9 or newer; CI successfully tested Python 3.9, 3.12 and 3.14 on Ubuntu runners.
- Bash to use the optional shell launcher; alternatively use Python directly.
- Run as the same regular desktop user that runs Windscribe, **not root or sudo**.
- Disconnect the VPN and exit Windscribe before changes. Other distros, installation formats, CLI-only operation and a live VPN connection have not been verified.

Check Python:
```bash
python3 --version
```
If Python is missing, install it with your distribution's package manager. On Ubuntu/Debian:
```bash
sudo apt update
sudo apt install python3 git
```
Administrator access here is only for installing system packages, never for running this tool.

## 3. Download and install

### Option A — clone the repository (recommended for the latest docs)
```bash
git clone https://github.com/MilMit/vpn-bypass.git
cd vpn-bypass/linux
```

### Option B — download ZIP
Open [Releases](https://github.com/MilMit/vpn-bypass/releases), download the source ZIP for your preferred version, extract it, and open a terminal inside its `linux/` directory. The GitHub source archive includes Windows files too. There is no DEB/RPM package in version 1.0.0.

### Option C — already cloned
```bash
git pull --ff-only
cd linux
```
Run this from the root of your existing clone; don't overwrite local changes.

There is no separate installer or pip dependency. Enable the launcher if needed:
```bash
chmod +x clear-account-record.sh
./clear-account-record.sh --version
./clear-account-record.sh --help
```
If executable permissions are unavailable, use `bash clear-account-record.sh`, or directly `python3 windscribe_record.py`.

## 4. How to run

The examples assume you are in the repository's `linux/` folder. Every change command previews by default; `--apply` is explicit confirmation. Keep backups enabled.

### Step 1 — Inspect
```bash
./clear-account-record.sh status
```
Example output:
```text
Config: /home/USER/.config/Windscribe/location.conf
Record: present
```
`present` means the expected local record was identified. `not found` means it is absent from that file.

### Step 2 — Optional HEX preview
```bash
./clear-account-record.sh status --hex
```
Displays up to 32 stored bytes in hexadecimal and reports the total stored byte length. This is the Qt-encoded representation, not decrypted account information. Do not publish its output.

### Step 3 — Preview a local maintenance operation
```bash
./clear-account-record.sh clear
```
Expected: `Preview only. No changes made. Use --apply to confirm.` No backup or modification is made during preview.

### Step 4 — Apply an authorized local repair
Disconnect and exit the desktop app first. For an authorized local repair, `clear --apply` performs the selected operation using the default backup. `--kill-client` can be used with a change action only when `--apply` is present; it requests graceful exit, waits up to ten seconds, and refuses to write if the client is still running or the configuration changed while closing it. It does not force-kill or stop root-owned services. Keep backups enabled. Verify the outcome with `status`. The target record may be recreated later by Windscribe.

## 5. Command and option reference

Syntax: `./clear-account-record.sh [status|clear|restore] [options]`

| Action | Behavior |
|---|---|
| No action / `status` | Read-only inspection |
| `clear` | Preview the targeted record removal; requires `--apply` to write |
| `restore` | Preview restoration of the target record from a specified backup; requires `--from-backup` and `--apply` to write |

| Option | Description |
|---|---|
| `-h`, `--help` | Show CLI help |
| `--version` | Show application version |
| `--config PATH` | Explicit path to a regular, user-owned configuration file |
| `--backup-dir PATH` | Choose a backup directory |
| `--from-backup PATH` | Source backup for the restore action |
| `--hex` | Optional limited HEX preview of stored encoded value |
| `--kill-client` | Request graceful shutdown before an applied change |
| `--no-backup` | Opt out of backup for an explicitly applied clear operation; not recommended, no recovery copy is created |
| `--apply` | Authorize writing; otherwise the action previews only |

### Custom configuration path

```bash
./clear-account-record.sh status --config "$HOME/.config/Windscribe/location.conf"
```
If `XDG_CONFIG_HOME` is set to an absolute path, the default configuration location follows it. Non-absolute values are rejected. Sandbox packages may store settings somewhere else; the utility does not automatically discover every packaging format.

## 6. Backup, restore and verification

By default backups go to:
```text
~/.local/state/windscribe-record/backups/
```
File names have the pattern `location-YYYYMMDDTHHMMSS-<random>.conf.bak` (UTC timestamp). The file contains the full configuration as it was before a change. The tool will not write if backup creation fails unless the user explicitly disables them.

List backups locally:
```bash
ls -lah "$HOME/.local/state/windscribe-record/backups"
```

To restore, choose the exact filename of your own backup and substitute it in the command below. Close the desktop client before applying restoration.
```bash
BACKUP="/absolute/path/to/location.conf.bak"
./clear-account-record.sh restore --from-backup "$BACKUP"
./clear-account-record.sh restore --from-backup "$BACKUP" --apply
./clear-account-record.sh status
```
This restores the target record, not the entire backup file over current settings. The existing configuration must still exist; a fresh backup of its current contents is made before writing. Keep backup files private and out of Git repositories.

## 7. What happens internally?

- Resolves the default configuration under the current user's Qt configuration directory.
- Validates file ownership and rejects symbolic links or duplicate target entries.
- Inspects or previews the requested change.
- Writes a backup before applied edits (unless explicitly disabled for clear).
- Preserves unrelated lines and file mode, replaces via a temporary file, and verifies the result.
- Reports a successful local change, not a successful VPN connection or changed entitlement.

## 8. Troubleshooting

| Message | Meaning / next step |
|---|---|
| `Configuration not found. No files changed.` | The candidate path is absent; check your actual client installation and configuration directory. |
| `Record: not found` | The expected record is absent in that file; no local removal is needed. |
| `Preview only` | No changes were made. |
| `Permission denied` / not owned by current user | Ensure you are the correct desktop user. Do not use sudo to run the utility. |
| `Disconnect and exit` | Close the client after disconnecting, then retry authorized maintenance. |
| `Client did not exit gracefully` | Exit manually; the utility did not force termination. |
| `Configuration changed` | Another process updated the file; exit the client and inspect again. |
| `Duplicate record` | The tool refuses ambiguous data; retain the original file and investigate. |
| `Backup does not contain the target record` | Choose an appropriate backup from before the desired change. |
| VPN still cannot connect | A successful local inspection or repair is not a connection test; check the app's diagnostics or contact Windscribe support. |

Exit codes: `0` means successful inspection, preview, successful write or no change needed (including a missing file during status); `1` means a processing error or missing file for clear/restore; `2` means invalid usage or running as root.

## 9. Tests and limitations

```bash
python3 -m unittest -v
bash -n clear-account-record.sh
```
- Seven unit tests passed; [GitHub Actions](https://github.com/MilMit/vpn-bypass/actions) also passed on Python 3.9, 3.12 and 3.14.
- Real Ubuntu 26.04 local test: path identification, HEX preview, dry run, backup creation and confirmed removal.
- Restoration was tested against temporary files, not the user's live installation.
- Graceful shutdown is covered by mocked tests; actual shutdown of a running client remains unverified.
- Live connectivity, all distro variants, macOS, alternative packaging and CLI-only installation are not certified.
- No server-side changes or subscription changes.

## 10. Sources and license

Original project: [Alirezaaliniya/vpn-bypass](https://github.com/Alirezaaliniya/vpn-bypass). The fork preserves the Windows files and [MIT license](../LICENSE). Upstream [POSIX implementation](https://github.com/Windscribe/Desktop-App/blob/master/src/client/frontend/frontend-common/multipleaccountdetection/multipleaccountdetection_posix.cpp) and [branding/QSettings configuration](https://github.com/Windscribe/Desktop-App/blob/master/cmake/integrations/windscribe.cmake) were used to verify the Linux storage model. No personal configuration is shipped with this source.
