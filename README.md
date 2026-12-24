# W10M Fluentify

[简体中文](README.zh-CN.md) · **English**

|  |  |  |
| :---: | :---: | :---: |
| [![Screenshot 1](assets/screenshots/previews/wp_1.png)](assets/screenshots/wp_1.png) | [![Screenshot 2](assets/screenshots/previews/wp_2.png)](assets/screenshots/wp_2.png) | [![Screenshot 3](assets/screenshots/previews/wp_3.png)](assets/screenshots/wp_3.png) |
| [![Screenshot 4](assets/screenshots/previews/wp_4.png)](assets/screenshots/wp_4.png) | [![Screenshot 5](assets/screenshots/previews/wp_5.png)](assets/screenshots/wp_5.png) | [![Screenshot 6](assets/screenshots/previews/wp_6.png)](assets/screenshots/wp_6.png) |

App cleanup and Fluent-style customization for Windows 10 Mobile 1709.

Tested only on a dual-SIM Lumia 950 XL running Windows 10 Mobile 1709 (10.0.15254.603). Icon sizing depends heavily on screen resolution and system scaling. The included icons are for reference on other devices.

> [!WARNING]
> Unlocking, replacing system files, and editing offline databases can prevent apps or the phone from starting, leave Start blank, or cause updates to fail. Back up **MainOS, Data, the tile database, and personal data**. Confirm that you can re-enter Mass Storage and have a rollback plan. A MainOS-only backup cannot restore apps and layouts stored on Data. This project covers app cleanup and appearance. It does not provide performance, battery life, stability, or security improvements.

The [manual guide](docs/manual.en.md) covers drive identification, backups, single-file replacement, app cleanup, and rollback.

## Preparation

- Use an unlocked phone running Windows 10 Mobile 1709 that can enter **Mass Storage**, and a Windows PC. Confirm that the phone can return to normal boot.
- **Windows Phone Internals (WPI)** unlocks the bootloader and enables Mass Storage on compatible devices. Follow the project instructions for your model, as unlock and recovery procedures vary. [WPI project](https://github.com/ReneLergner/WPinternals)
- **Interop Unlock** grants additional permissions inside the phone OS. Interop Tools is commonly used to inspect the registry and perform supported on-device operations. WPI provides offline partition access separately. [Interop Tools project](https://github.com/InteropTools/InteropTools)
- This guide uses **D:** for mounted MainOS. **D:\Data** points to the phone's Data volume. Use **Get-Volume** to verify the label and drive letter. Paths on a normally booted phone generally start with **C:**.
- To copy protected directories to the PC, use an administrator session and **robocopy /B**. If a write is still denied, the reference setup used a TrustedInstaller session through PowerRun. Elevate only for the files you have identified, preserve their permissions, and avoid recursively taking ownership of Windows or WindowsApps. [PowerRun](https://www.sordum.org/9416/powerrun-v1-9-run-with-highest-privileges/)
- **Sections 1–5 are optional.** Back up the original files and relevant databases before each group of changes. For the next database edit, take a fresh copy so an older snapshot does not overwrite a newer tile layout.

### Backup and rollback

| Target | Back up | Roll back |
|---|---|---|
| Fonts | Target TTF, original filename, hash, and permissions | Restore the original file offline |
| App icons and manifests | Files to overwrite from the installed version, preserving their relative paths | Restore individual files to the same package version |
| AppX registration database | Relevant databases with matching WAL and SHM files under **D:\Data\ProgramData\Microsoft\Windows\AppRepository** | Restore the complete set from the same point in time offline, and verify the target app's files and data |
| Start screen | The entire **D:\Data\Users\DefApps\AppData\Local\TileDataLayer\Database** directory | Restore the original directory offline with its ESE logs, checkpoints, and permissions |

SQLite WAL files can contain committed writes. Keep the entire TileDataLayer directory and its database companion files together. Back up the files before editing a working copy. [SQLite WAL documentation](https://sqlite.org/wal.html)

## 1. Replace interface symbols with Fluent glyphs (optional)

**D:\Windows\Fonts\segmdl2.ttf** is Segoe MDL2 Assets. The replacement uses Windows 11 Segoe Fluent Icons with adjusted internal names. Renaming the file alone leaves its internal font family unchanged. [Microsoft Segoe Fluent Icons documentation](https://learn.microsoft.com/en-us/windows/apps/design/iconography/segoe-fluent-icons-font) Download the original font from [Microsoft's official Segoe Fluent Icons ZIP](https://aka.ms/SegoeFluentIcons). The standalone download can lag behind the Windows 11 version.

Back up the original TTF offline, replace it with the candidate under the same filename. Action Center, Settings, system buttons, and app command bars show Fluent glyphs wherever they use this font. Only status bar symbols that call it will change. Components with independent resources may look the same. Restore the original TTF if needed.

## 2. Replace Emoji artwork with Fluent Emoji (optional)

**D:\Windows\Fonts\seguiemj.ttf** is Segoe UI Emoji. The reference device had **1.15**, and the replacement uses the early flat **1.35**. Both use **COLRv0/CPALv0**. Do not assume the full colors and gradients of newer COLRv1 fonts work on Mobile 1709. [Microsoft DirectWrite color fonts](https://learn.microsoft.com/en-us/windows/win32/directwrite/color-fonts) Download [seguiemj-1.35-flat.ttf](https://github.com/popemkt/segoe-ui-emoji/blob/main/seguiemj-1.35-flat.ttf) from the community repository.

Use the same backup and replacement procedure as in section 1. This changes Emoji artwork. It does not add keyboard keys or extend OS support for new sequences. The candidate may contain additional code points, but display depends on the app and OS. Version 1.35 also lacks 13 code points present in the original. [Microsoft font redistribution FAQ](https://learn.microsoft.com/en-us/typography/fonts/font-faq)

The [included repaired font](assets/fonts/seguiemj-1.35-flat-ninjacat-fixed.ttf) fixes the ninja-cat emoji.

## 3. Replace system and Microsoft app icons (optional)

### Prepare the Store and update apps

If the built-in **Microsoft Store** cannot update, or updates to a build that requires a newer WebView and no longer opens on Windows 10 Mobile 1709, have a recovery package and its dependencies ready before uninstalling it. Use the [Live Store portal](https://store.live.net.co/) to obtain its Windows 10 Mobile client, and choose a compatible **non-WebView build of Microsoft Store** that opens on the phone. Live Store is a third-party channel, and Microsoft Store is a separate app. [Live Store for Windows 10 / Mobile](https://store.live.net.co/app/580)

Once the compatible Store is installed, you can try updating some installed UWP apps or downloading apps that still provide a Mobile-compatible UWP package. Availability depends on the app and device. **Do not update the Microsoft Store app itself**, as it may switch back to an unusable WebView build. If the queue includes updates for the Store and other apps, cancel the Store update and handle the other apps separately.

### Replace an app's icons

[Icon comparison](docs/package-logo-comparison.md) · [Final installation plan](docs/final-installation-plan.md)

1. Locate the app by its full package name, version, and **InstalledLocation**. Back up every PNG you plan to overwrite, preserving relative paths. Back up the relevant manifest and tile database if you are also changing background colors.
2. Find the resources for each surface. Cover each surface used by the installed app.

   | Resource | Where it appears and what to check |
   | --- | --- |
   | Package logo | Check **Properties → Logo**. Settings → Apps → Apps & features and management tools may also display an entry's small icon. |
   | Small app icons and tiles | Check **VisualElements** and **DefaultTile** for each application entry. The app list, Start tile sizes, and some management tools can use different images. Keep the artwork specific to each entry in a shared package. |
   | Splash logo | Check **SplashScreen**, **resources.pri**, and separate resource packages. Generate each variant on its original transparent canvas. |
   | Monochrome notification badge | Check **LockScreen/BadgeLogo**, resource aliases, contrast variants, and hard links shared with app-list icons. Use monochrome artwork for badges and distinct colored artwork for app icons. |

3. Use the indexed PNG for the exact package version and relative path. When making your own replacements, downscale from high-resolution artwork for each target size. Preserve each filename, canvas size, and location, including `scale-*` and `targetsize-*` variants and split packages. App updates or reinstalls can restore the original images.

Check hard links before replacing files. MiracastView and PrintDialog use detached, independent icon paths; RingtoneApp stays unchanged. Other compatible shared generic logos retain their original links. Where a badge shares a file with a colored app icon, back up the complete group and separate only the required paths, as described in the [manual guide](docs/manual.en.md). The two retained RingtoneApp logos are in [assets/shared-icons/](assets/shared-icons/).

Storage uses six DLL images covering on/off states for All apps, small tiles, and medium tiles. Match the device's resolution-specific UIXMobileAssets DLL and back it up before editing its resources. The project supplies PNG assets, with additional optional resources in **assets/optional-icons/**. Adapt the installed DLL locally using the procedure in the manual guide.

### System rendering and legacy apps

Phone is a system component and retains its stock app icons, tiles, and notification badge. Special system templates render some dynamic Phone and Messaging tile states, so PNG replacement cannot control every state. Messaging uses the adapted static Fluent artwork while retaining system-rendered dynamic states.

Transfer my Data retains its original icons and splash background. Its Windows Phone Silverlight legacy entry uses WM Iconic tiles, which render colored artwork as a monochrome mask. Repinned tiles continued to use those legacy resources after the Appx images were replaced. Color rendering would require changing the template and registration behavior, so the final scheme retains the original implementation.

## 4. Remove tile, app-list, and splash background declarations (optional)

Background adjustments are independent of uninstalling apps, hiding apps, and replacing icons. Back up the relevant manifests and databases before changing backgrounds.

Remove app-defined tile backgrounds where they clash with colored Fluent icons. Let Windows choose the splash background for a consistent appearance. Update the relevant manifest, application registration, and pinned tile record together. Edge's Apps & features background also requires its ContentProcess and BCHost entries. Xbox Console Companion uses white SVG artwork with **#107C10** green tile and splash backgrounds. See the [manual guide](docs/manual.en.md) for the procedure.

## 5. Remove broken or unused apps (optional)

Many Windows 10 Mobile apps have partially or completely stopped working. Replacing their icons changes their appearance and cannot restore any lost functionality.

### Uninstall apps (optional)

Preinstalled apps vary by model, sales region, and ROM. Decide what to remove based on how you use the apps on your device and what depends on them.

1. Identify the target by full package name, AUMID, and installation location. Distinguish the main package from resource packages and shared dependencies. Try the system uninstall option or an on-device package management tool first. If uninstall is blocked, check the deployment logs before deciding whether offline work is needed. [Microsoft AppX error codes](https://learn.microsoft.com/en-us/windows/win32/appxpkg/troubleshooting)
2. If forced removal is necessary, back up the app files, app data, registration database, and tile database. Handle the target's installation directory, package registration, and Start references together in one offline operation.
3. In a copy of **vedatamodel.edb**, match **Tile.APPREF** and **TILEHASH** to **TileView.TILESINVIEWEX**. Remove the relevant references and update their counts before handling unreferenced target records. Use an ESE interface to edit the copy and keep the original database and companion files for rollback.

Most apps can be reinstalled after forced removal if a compatible package, dependencies, and authorization are available. Reinstalling through a store or sideloading as a regular app usually leaves it removable through the system's uninstall option. Flashing or provisioning it as a preinstalled app can restore the original uninstall restrictions.

Take special care with **Gadgets**. Removing it can affect local use of some discontinued Nokia accessories whose online services are no longer available. Keep Gadgets if you still use them. You can try reinstalling it after removal. Microsoft still lists it, but download and installation depend on the device and Store service. [Gadgets on Microsoft Store](https://apps.microsoft.com/detail/9wzdncrfj3df)

### Hide apps (optional)

Back up the entire tile database directory. In an ESE working copy, find the target tile by AUMID or actual APPREF and identify the All apps TileView. Remove the target reference from that view, then update its count and the tile's VIEWREFCOUNT. Preserve app registration, files, protocols, and references in other views.

A hidden app can still open through its retained Settings entry, protocol, or other entry point. Pinning it again depends on the entry points the app provides.

## Resources

| Path | Purpose |
|---|---|
| assets/icon-index.json | Destination paths and SHA-256 hashes for the primary PNG collection |
| assets/icons/ | PNGs organized by destination package and folder |
| assets/optional-icons/, assets/shared-icons/ | Optional icons and shared generic artwork |
| assets/optional-badges/ | Monochrome notification badges and their separate index |
| docs/package-logo-comparison.md | Start tiles, All apps, Apps & features, and notification badges |
| assets/local/fonts/ | Storage for your own fonts |
| tools/check_assets.py | Check local PNGs against the asset index |
| tools/list_apps.py | Read package and icon information from a local copy of the registration database |

Keep local fonts, source ICO files, and device backups in the Git-ignored **assets/local/** or **work/** directories.

## Sources and credits

- Windows, Segoe fonts, and most system and application icons come from Microsoft. Check the terms for each asset before redistribution. [Microsoft font FAQ](https://learn.microsoft.com/en-us/typography/fonts/font-faq)
- Most colored app icons were adapted from HaydenReeve's collection of Windows 11 ICOs and converted for Lumia. The collection documents provenance. Redistribution rights may vary by icon. [WindowsIcons](https://github.com/HaydenReeve/WindowsIcons)
- Some icons were redrawn or composited locally. Some use or reference artwork from Fluent UI System Icons, which is available under the MIT license. [Microsoft Fluent UI System Icons](https://github.com/microsoft/fluentui-system-icons) · [MIT license](assets/licenses/fluentui-system-icons.txt)
- WPI, Interop Tools, and PowerRun belong to their respective authors. Obtain them from their project pages or authors.
