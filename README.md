# W10M Fluentify

[简体中文](README.zh-CN.md) · **English**

<p align="center"><img src="assets/screenshots/wp_ss_20261218_0001.png" width="24%" alt=""> <img src="assets/screenshots/wp_ss_20261218_0002.png" width="24%" alt=""> <img src="assets/screenshots/wp_ss_20261218_0003.png" width="24%" alt=""> <img src="assets/screenshots/wp_ss_20261218_0004.png" width="24%" alt=""></p>

Optional app cleanup and Fluent-style customization for **Windows 10 Mobile 1709**. Tested on a dual-SIM Lumia 950 XL running build 10.0.15254.603.

> [!WARNING]
> Unlocking, replacing protected files, and editing offline databases can break apps, Start, or boot. Back up MainOS, Data, the tile database, and personal data. Confirm that you can re-enter Mass Storage and restore those backups. The project covers cleanup and appearance. It offers no performance, battery, stability, or security optimization.

The [manual guide](docs/manual.en.md) covers backups, file replacement, and rollback.

## Preparation

Use an unlocked phone running Windows 10 Mobile 1709, with working Mass Storage access, and a Windows PC. WPI handles device unlock and Mass Storage on supported models. Interop Tools provides access to supported operations inside the running OS. [WPI](https://github.com/ReneLergner/WPinternals) · [Interop Tools](https://github.com/InteropTools/InteropTools)

Examples use **D:** for MainOS. Confirm the actual volume with **Get-Volume**. Use an administrator session and **robocopy /B** for protected backups. Where an individual write needs elevated access, the reference setup used PowerRun with TrustedInstaller while preserving the file's permissions. [PowerRun](https://www.sordum.org/9416/powerrun-v1-9-run-with-highest-privileges/)

All four steps are optional. Take a fresh offline snapshot for each database change. Keep SQLite files with their matching WAL and SHM, and back up the entire ESE tile database directory. [SQLite WAL](https://sqlite.org/wal.html)

## 1. Remove unused apps or hide Storage (optional)

Preinstalled apps vary by model and sales-region ROM. Identify the full package name, AUMID, installation location, and dependencies, then try a normal uninstall. Offline removal requires acting on the app files, package registration, and Start references together. In separate database copies, confirm the scope, update matching references and counts, and verify the resulting state before writing back.

Most removed apps can be installed again if a compatible package, dependencies, and authorization are available. A regular Store or sideloaded installation can usually be uninstalled again. Keep **Gadgets** if you still use compatible Nokia accessories locally. This project does not include a replacement icon for it. [Gadgets listing](https://apps.microsoft.com/detail/9wzdncrfj3df)

To hide **Storage**, remove its reference from All apps and adjust its tile's reference count. Keep registration, other view references, and the **ms-settings-storagesense** protocol. Storage remains accessible under **Settings → System → Storage**, where it can also be pinned by long-pressing. This inherited Windows Phone 8.1 component may open without a page transition.

## 2. Replace interface symbols (optional)

The tested **segmdl2.ttf** candidate derives from Windows 11 Segoe Fluent Icons, with internal names matching Segoe MDL2 Assets. It covers all 1,433 private-use code points in the original device font. Back up the original TTF and verify names and code-point coverage before replacing it. Action Center, Settings, and app command bars change where they use this font. Some status indicators use separate resources. [Segoe Fluent Icons](https://learn.microsoft.com/en-us/windows/apps/design/iconography/segoe-fluent-icons-font)

## 3. Replace Emoji artwork (optional)

The tested flat **seguiemj.ttf** version **1.35** uses **COLRv0/CPALv0**, like the phone's original 1.15. Check the actual font tables and back up the TTF before replacing it. This changes the artwork. It does not add keyboard keys or upgrade system support for new Emoji sequences. The tested candidate lacks 13 code points present in the original. [DirectWrite color fonts](https://learn.microsoft.com/en-us/windows/win32/directwrite/color-fonts)

## 4. Replace app icons and tile backgrounds (optional)

Update apps to their latest compatible versions before customizing them. Updates and reinstallations may restore stock images. If Microsoft Store is unusable, keep a recovery package before removing it and use a compatible non-WebView build. Avoid updating Microsoft Store itself to a WebView build that the phone cannot run. Live Store is a separate community catalog for compatible apps. [Live Store for Windows 10 / Mobile](https://store.live.net.co/app/580)

- **Static icons**: Check the current package version and registered installation location. Locate the scale and target-size variants in the package or its resources. Keep filename, dimensions, and transparency, and verify each write against a backup. Phone and Cortana keep their stock artwork.
- **Tile backgrounds**: News and Word, Excel, PowerPoint, and OneNote use transparent Shell backgrounds on the reference device. Office keeps its original artwork. Compare the target **Tile.VISUALPROPS** with a transparent entry on the same phone. Replace the complete background property block in an offline ESE copy and validate it before writing back.
- **Dynamic tiles**: Messaging's **IconWithBadge** template was observed displaying the new silhouette in white. The replacement uses a complete white bubble with transparent emoticon cutouts and preserves the white SIM 1/2 numbers. The notification templates stay intact. [Microsoft special tile templates](https://learn.microsoft.com/en-us/windows/uwp/launch-resume/special-tile-templates-catalog)

## Resources and credits

The tracked **assets/icon-index.json** lists 565 exact-version PNG paths and hashes. **tools/check_assets.py** verifies locally available PNGs. **tools/list_apps.py** reads a PC copy of StateRepository. The reference phone was checked read-only. All 565 replacement PNGs and both candidate fonts matched, and all 18 Phone resources matched stock.

Git ignores **assets/local/** and **work/**. A fresh checkout requires compatible local assets. Publish only assets with verified redistribution rights, and keep device database snapshots private.

- Windows, Segoe fonts, and most system and application artwork belong to Microsoft. [Microsoft font FAQ](https://learn.microsoft.com/en-us/typography/fonts/font-faq)
- Most colored artwork was adapted from HaydenReeve's Windows icon collection. Check redistribution rights per asset. [WindowsIcons](https://github.com/HaydenReeve/WindowsIcons)
- A small number of assets were redrawn or composited locally. WPI, Interop Tools, and PowerRun belong to their respective authors.
