# W10M Fluentify

[简体中文](README.zh-CN.md) · **English**

<p align="center"><img src="assets/screenshots/wp_ss_20261218_0001.png" width="24%" alt=""> <img src="assets/screenshots/wp_ss_20261218_0002.png" width="24%" alt=""> <img src="assets/screenshots/wp_ss_20261218_0003.png" width="24%" alt=""> <img src="assets/screenshots/wp_ss_20261218_0004.png" width="24%" alt=""></p>

App cleanup and Fluent-style customization for Windows 10 Mobile 1709.

Tested on a dual-SIM Lumia 950 XL running Windows 10 Mobile 1709 (10.0.15254.603).

> [!WARNING]
> Unlocking, replacing system files, and editing offline databases can prevent apps or the phone from starting, leave Start blank, or cause updates to fail. Back up **MainOS, Data, the tile database, and personal data**. Confirm that you can re-enter Mass Storage and have a rollback plan. A MainOS-only backup cannot restore apps and layouts stored on Data. This project covers app cleanup and appearance. It does not provide performance, battery life, stability, or security improvements.

The [manual guide](docs/manual.en.md) covers drive identification, backups, single-file replacement, app cleanup, and rollback.

## Preparation

- Use an unlocked phone running Windows 10 Mobile 1709 that can enter **Mass Storage**, and a Windows PC. Confirm that the phone can return to normal boot.
- **Windows Phone Internals (WPI)** unlocks the bootloader and enables Mass Storage on compatible devices. Follow the project instructions for your model, as unlock and recovery procedures vary. [WPI project](https://github.com/ReneLergner/WPinternals)
- **Interop Unlock** grants additional permissions inside the phone OS. Interop Tools is commonly used to inspect the registry and perform supported on-device operations. WPI provides offline partition access separately. [Interop Tools project](https://github.com/InteropTools/InteropTools)
- This guide uses **D:** for mounted MainOS. **D:\Data** points to the phone's Data volume. Use **Get-Volume** to verify the label and drive letter. Paths on a normally booted phone generally start with **C:**.
- To copy protected directories to the PC, use an administrator session and **robocopy /B**. If a write is still denied, the reference setup used a TrustedInstaller session through PowerRun. Elevate only for the files you have identified, preserve their permissions, and avoid recursively taking ownership of Windows or WindowsApps. [PowerRun](https://www.sordum.org/9416/powerrun-v1-9-run-with-highest-privileges/)
- **Sections 1–4 are optional.** Boot normally and verify each group of changes before continuing. For the next database edit, take a fresh copy so an older snapshot does not overwrite a newer tile layout.

### Backup and rollback

| Target | Back up | Roll back |
|---|---|---|
| Fonts | Target TTF, original filename, hash, and permissions | Restore the original file offline |
| App icons and manifests | Files to overwrite from the installed version, preserving their relative paths | Restore individual files to the same package version |
| AppX registration database | Relevant databases with matching WAL and SHM files under **D:\Data\ProgramData\Microsoft\Windows\AppRepository** | Restore the complete set from the same point in time offline, and verify the target app's files and data |
| Start screen | The entire **D:\Data\Users\DefApps\AppData\Local\TileDataLayer\Database** directory | Restore the original directory offline with its ESE logs, checkpoints, and permissions |

SQLite WAL files can contain committed writes. Keep the entire TileDataLayer directory and its database companion files together. Copy and verify the files before editing a working copy. [SQLite WAL documentation](https://sqlite.org/wal.html)

## 1. Remove broken or unused apps (optional)

### Uninstall apps

Preinstalled apps vary by model, sales region, and ROM. Decide what to remove based on how you use the apps on your device and what depends on them.

1. Identify the target by full package name, AUMID, and installation location. Distinguish the main package from resource packages and shared dependencies. Try the system uninstall option or an on-device package management tool first. If uninstall is blocked, check the deployment logs before deciding whether offline work is needed. [Microsoft AppX error codes](https://learn.microsoft.com/en-us/windows/win32/appxpkg/troubleshooting)
2. If forced removal is necessary, back up the app files, app data, registration database, and tile database. Handle the target's installation directory, package registration, and Start references together in one offline operation. Before writing back, verify the target identifiers in both databases and check for leftover list references.
3. In a copy of **vedatamodel.edb**, match **Tile.APPREF** and **TILEHASH** to **TileView.TILESINVIEWEX**. Remove the relevant references and update their counts before handling unreferenced target records. Use an ESE interface to write to the copy, read it back to confirm the changes, and run **esentutl /g**. After booting, verify the app is absent from the registration database and All apps, and that other apps, tiles, and groups work as before.

Most apps can be reinstalled after forced removal if a compatible package, dependencies, and authorization are available. Reinstalling through a store or sideloading as a regular app usually leaves it removable through the system's uninstall option. Flashing or provisioning it as a preinstalled app can restore the original uninstall restrictions.

Take special care with **Gadgets**. Removing it can affect local use of some discontinued Nokia accessories whose online services are no longer available. Keep Gadgets if you still use them. This project does not include a replacement icon for it. You can try reinstalling it after removal. Microsoft still lists it, but download and installation depend on the device and Store service. [Gadgets on Microsoft Store](https://apps.microsoft.com/detail/9wzdncrfj3df)

### Hide Storage

Keep Storage's app registration, **ms-settings-storagesense** protocol, and system DLLs. On the reference phone, only the tile reference in the All apps view was removed, and the tile's **VIEWREFCOUNT** was reduced by one. Identify the correct reference using your phone's APPREF and view contents. Do not reuse another device's GUID.

After booting, verify that Storage is absent from All apps and still opens via **Settings → System → Storage**. You can press and hold Storage in Settings to pin it to Start. This component was inherited from Windows Phone 8.1 and integrated into Windows 10 Mobile's UWP Settings app. It can open without a page transition from Settings, as can similar legacy components. The entry may return if the Shell rebuilds the view. To recover an affected layout, restore the entire original tile database directory offline.

## 2. Replace interface symbols with Fluent glyphs (optional)

**D:\Windows\Fonts\segmdl2.ttf** is Segoe MDL2 Assets. The tested candidate was made from Windows 11 Segoe Fluent Icons with adjusted internal names. It covered all **1,433 private-use code points** in the phone's original font. Renaming the file alone leaves its internal font family unchanged. [Microsoft Segoe Fluent Icons documentation](https://learn.microsoft.com/en-us/windows/apps/design/iconography/segoe-fluent-icons-font) Download the original font from [Microsoft's official Segoe Fluent Icons ZIP](https://aka.ms/SegoeFluentIcons). The standalone download can lag behind the Windows 11 version.

Compare internal names, cmap, and glyph coverage. Back up the original TTF offline, replace it with the candidate under the same filename, and check the file contents and permissions. Action Center, Settings, system buttons, and app command bars show Fluent glyphs wherever they use this font. Only status bar symbols that call it will change. Components with independent resources may look the same. Restore the original TTF if needed.

## 3. Replace Emoji artwork with Fluent Emoji (optional)

**D:\Windows\Fonts\seguiemj.ttf** is Segoe UI Emoji. The reference device had **1.15**, and the tested candidate was the early flat **1.35**. Both use **COLRv0/CPALv0**. Inspect the actual color tables. Do not assume the full colors and gradients of newer COLRv1 fonts work on Mobile 1709. [Microsoft DirectWrite color fonts](https://learn.microsoft.com/en-us/windows/win32/directwrite/color-fonts) The tested file matches [seguiemj-1.35-flat.ttf](https://github.com/popemkt/segoe-ui-emoji/blob/main/seguiemj-1.35-flat.ttf) in the community repository.

Use the same backup and replacement procedure as in section 2. This changes Emoji artwork. It does not add keyboard keys or extend OS support for new sequences. The candidate may contain additional code points, but display depends on the app and OS. The tested 1.35 also lacks 13 code points present in the original. [Microsoft font redistribution FAQ](https://learn.microsoft.com/en-us/typography/fonts/font-faq)

## 4. Replace system and Microsoft app icons (optional)

### Prepare the Store and update apps

If the built-in **Microsoft Store** cannot update, or updates to a build that requires a newer WebView and no longer opens on Windows 10 Mobile 1709, have a recovery package and its dependencies ready before uninstalling it. Use the [Live Store portal](https://store.live.net.co/) to obtain its Windows 10 Mobile client, and choose a compatible **non-WebView build of Microsoft Store** that opens on the phone. Live Store is a third-party channel, and Microsoft Store is a separate app. [Live Store for Windows 10 / Mobile](https://store.live.net.co/app/580)

Once the compatible Store is installed, you can try updating some installed UWP apps or downloading apps that still provide a Mobile-compatible UWP package. Availability depends on the app and device. **Do not update the Microsoft Store app itself**, as it may switch back to an unusable WebView build. If the queue includes updates for the Store and other apps, cancel the Store update and handle the other apps separately.

### App list and static tiles

1. **Update the apps you want to customize to the latest versions compatible with the device.** Keep the working non-WebView Microsoft Store build as described above. App updates, reinstallation, and repair can bring back the original artwork. Use the **InstalledLocation** in the registration database. The following command queries a PC copy.

   > python tools/list_apps.py work/AppRepository/StateRepository-Machine.srd --contains BingNews

2. Check **VisualElements** and **DefaultTile** in the manifest, then locate the actual **scale-*** and **targetsize-*** variants, resource packages, and dedicated subdirectories. For the indexed app versions, use the supplied PNGs directly. Preserve canvas dimensions, filename, and directory structure. All apps and small, medium, and wide tiles can each use a different image.
3. Match the local PNGs to the current package name and version. Back up each target and record its hash before overwriting it. Read the files back to verify the hashes. Boot normally, check the tile sizes, and launch the app. Replacing an icon adds no app features. Keep splash screens, notification badges, and high-contrast variants out of the standard icon replacement.
4. Cortana has a separate **custom-Cortana** resource path. Keep its stock art to preserve the original dynamic tile behavior. Use the registration and package resources to determine the actual scale variant on your phone. [Microsoft UWP resource management](https://learn.microsoft.com/en-us/windows/uwp/app-resources/resource-management-system)

### Remove app-defined tile background colors

Word, Excel, PowerPoint, and OneNote keep their stock icons. Their gray backgrounds come from **#404040**, and MSN News uses **#EB0000**. Set the required **VisualElements.BackgroundColor** attribute in the manifest to **transparent**. Keep **SplashScreen.BackgroundColor** as it is. Editing a signed manifest can affect later updates or re-registration. [Microsoft VisualElements manifest schema](https://learn.microsoft.com/uwp/schemas/appxpackage/uapmanifestschema/element-uap-visualelements)

Update the **Shell's tile background records** for existing Start tiles and All apps entries.

1. Back up the current TileDataLayer database directory in full. In the **Tile** table of a **vedatamodel.edb** copy, find the target by AUMID and a transparent reference tile on the same device, such as the main Edge app.
2. Compare the background property in **VISUALPROPS**. On the reference device, its ID is **0x000F003A**. The block contains a little-endian length, property ID, UTF-16LE content, and other fields. Replace the old color property with the complete **transparent** block from the reference, including its length. Preserve other properties and TileView.
3. Use an ESE interface to edit the copy and read it back to confirm only the intended background field changed. Run **esentutl /g** and confirm the database closed cleanly and needs no log replay. Before a trial, rename the original directory on the phone to keep it for rollback. Use the candidate with its matching files and keep the original logs with the original database.
4. Start with one app. Check All apps, Start, and whether the app launches. Once the background takes effect, repeat for the remaining apps. If a later update restores the color, recheck both records.

### Why dynamic tiles stay monochrome

Phone and **Messaging** showed the replacement silhouettes in white during dynamic updates. Messaging uses the **IconWithBadge** notification template. The XML does not specify white, and the observed behavior points to the template or Shell applying a single color during rendering. The app list and the static art briefly shown while resizing a tile can use different resource paths. Standard image templates can display color. This guide preserves the existing Phone and Messaging notification templates, which handle SIM entries, unread counts, and missed calls. [Microsoft special tile templates](https://learn.microsoft.com/en-us/windows/uwp/launch-resume/special-tile-templates-catalog)

Messaging uses a **complete white speech bubble, transparent cutouts of the original emoticons, and white SIM 1/2 numbers**, with shadows removed. Phone keeps the stock system icon and is outside this project's replacement set.

## Local resources and read-only verification

| Path | Purpose |
|---|---|
| assets/icon-index.json | Target relative paths and SHA-256 hashes for 565 PNGs |
| assets/icons/ | PNGs organized by target package and directory |
| assets/local/fonts/ | Optional location for font candidates you supply |
| tools/check_assets.py | Check PNGs against the resource index on the PC |
| tools/list_apps.py | List package and icon details from a read-only PC copy of the registration database |

The icon set covers Edge, Weather, MSN News, Podcasts, Messaging, People, Photos, File Explorer, Settings, Alarms & Clock, Calculator, Camera, Voice Recorder, Microsoft Store, Groove Music, Movies & TV, Continuum, Mail, and Calendar. **The first local version was checked against the mounted phone in read-only mode.** All 565 PNGs and both fonts matched the phone's hashes. MSN News and the four Office apps had transparent tile backgrounds, Storage was hidden from All apps, and the 18 Phone resources matched the original backup. The verification made no writes to the phone.

Ready-to-use PNGs are included in **assets/icons/**. Git ignores **assets/local/** and **work/**, where local fonts, source ICOs, and private device backups can be kept.

## Sources and credits

- Windows, Segoe fonts, and most system and application icons come from Microsoft. Check the terms for each asset before redistribution. [Microsoft font FAQ](https://learn.microsoft.com/en-us/typography/fonts/font-faq)
- Most colored app icons were adapted from HaydenReeve's collection of Windows 11 ICOs and converted for Lumia. The collection documents provenance. Redistribution rights may vary by icon. [WindowsIcons](https://github.com/HaydenReeve/WindowsIcons)
- A small number of assets were redrawn or composited locally.
- WPI, Interop Tools, and PowerRun belong to their respective authors. Obtain them from their project pages or authors.
