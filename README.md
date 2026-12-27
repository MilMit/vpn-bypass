# Account Record Cleaner — Windows & Linux

[English](#english) · [فارسی](#persian)

## English

A local maintenance and inspection utility for Windscribe desktop account records. This fork preserves the original Windows PowerShell scripts and adds a Python implementation for Linux.

> [!IMPORTANT]
> This project does not activate or extend any subscription, change server-side account status, or modify the VPN client binary. Use it only for authorized local maintenance and comply with the service's terms. It is not affiliated with Windscribe.

| Platform | Requirements | Documentation |
|---|---|---|
| Windows 10/11 | PowerShell 5.1+ | [Original Windows guide](README.windows.md#english) |
| Linux | Python 3.9+, Bash (optional) | [Linux guide](linux/README.md) |

### Linux quick start

For the full installation, all CLI options, backups, restoration, troubleshooting and test results, see the [complete Linux guide](linux/README.md).

```bash
git clone https://github.com/MilMit/vpn-bypass.git
cd vpn-bypass/linux
bash clear-account-record.sh status
bash clear-account-record.sh --help
```

The default action is read-only. Changes require explicit confirmation and backups are enabled by default. Do not use sudo. Disconnect the VPN before local maintenance.

### Verification

Seven unit tests passed in the build environment, and the local inspection, backup and record removal were verified on a real Ubuntu 26.04 installation. Live VPN connectivity and automatic shutdown of a running client have not been verified. Other distributions and packaging formats remain untested.

```bash
cd linux
python3 -m unittest -v
```

## فارسی

این ابزار برای بررسی و نگهداری رکورد محلی کلاینت Windscribe است. نسخه اصلی ویندوز بدون تغییر حفظ شده و نسخه مستقل پایتون برای لینوکس به آن اضافه شده است.

**این پروژه اشتراک را فعال یا تمدید نمی‌کند و هیچ محدودیت یا وضعیت سمت سرور را تغییر نمی‌دهد.** فقط برای نگهداری مجاز تنظیمات محلی و مطابق شرایط استفاده سرویس استفاده کنید.

- [راهنمای فارسی لینوکس](linux/README.fa.md)
- [مستندات اصلی ویندوز](README.windows.md#persian)
- [تغییرات نسخه لینوکس](linux/CHANGELOG.md)

### اجرای اولیه روی لینوکس

برای نصب مرحله‌به‌مرحله، تمام دستورها و پارامترها، بازیابی بکاپ، عیب‌یابی و نتیجه تست‌ها، [راهنمای کامل فارسی لینوکس](linux/README.fa.md) را ببینید.

```bash
git clone https://github.com/MilMit/vpn-bypass.git
cd vpn-bypass/linux
bash clear-account-record.sh status
```

هفت تست خودکار و عملیات بررسی، بکاپ و پاک‌سازی محلی روی Ubuntu 26.04 موفق بودند. تست اتصال زنده VPN و خروج خودکار از کلاینت در حال اجرا هنوز تأیید نشده است.

هرگز فایل‌های تنظیمات یا بکاپ‌های شخصی خود را در مخزن منتشر نکنید.

## Credits & License

Original Windows project: [Alirezaaliniya/vpn-bypass](https://github.com/Alirezaaliniya/vpn-bypass). Linux implementation and documentation are added in this fork. Original license and attribution are preserved: [MIT](LICENSE).
