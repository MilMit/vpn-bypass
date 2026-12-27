# Windscribe local record maintenance — Linux

Standalone Python 3.9+ implementation for Linux, based on the configuration format used by the upstream Windscribe POSIX desktop client. No root access or third-party Python libraries required.

Sources:
- https://github.com/Alirezaaliniya/vpn-bypass
- https://github.com/Windscribe/Desktop-App/blob/master/src/client/frontend/frontend-common/multipleaccountdetection/multipleaccountdetection_posix.cpp
- https://github.com/Windscribe/Desktop-App/blob/master/cmake/integrations/windscribe.cmake

## Usage

Run as your regular user. Disconnect and exit the desktop client before modifying the configuration.

```bash
python3 windscribe_record.py status
python3 windscribe_record.py clear
python3 windscribe_record.py clear --apply
```

Without --apply, change operations only preview. A backup is enabled by default before writing; backups contain potentially private settings and must not be published. To restore the record from a backup:

```bash
python3 windscribe_record.py restore --from-backup /path/to/location.conf.bak
python3 windscribe_record.py restore --from-backup /path/to/location.conf.bak --apply
```

The default location follows the standard Linux QSettings user directory. Use --config to inspect a different verified user-owned configuration file. This tool does not modify the VPN binary, firewall, network routing, entitlement or server-side restrictions. Use it for authorized local maintenance only; comply with the service's conditions. The client can recreate its record.

## Verification

```bash
python3 -m unittest -v
```

Tested on synthetic configuration files and on local configuration from a real Ubuntu 26.04 installation. Live VPN connection, real graceful shutdown, and other distribution or packaging formats remain unverified.

## Version 1.0.0 options

Use `./clear-account-record.sh --help` to list commands. Launching without
arguments is read-only. If the archive extractor did not keep execution mode, run
`chmod +x clear-account-record.sh` or use `bash clear-account-record.sh`.

- `--hex`: limited hex preview of the *stored Qt-encoded value*, not decrypted data.
- `--kill-client`: with a change action and `--apply`, requests graceful termination
  of the current user's identified Windscribe application processes. It never
  forces termination or stops privileged services. Disconnect manually first.
- `--no-backup`: with `clear --apply`, explicitly skips backups. Not recommended.
- Backups remain mandatory by default. Do not run as root.
- Desktop file managers may require enabling execution of trusted shell scripts.

A private real-world configuration sample was checked on a temporary copy; no personal configuration is included in this release. The actual installed VPN and live connection
could not be tested in the build environment.
