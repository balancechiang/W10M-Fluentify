# Manual guide

[简体中文](手动操作.md) · **English** · [Project home](../README.md)

Run the examples on a **Windows PC**. Back up MainOS, Data, and personal files before changing the phone. Confirm WPI can enter Mass Storage and return to normal boot. Use a separate backup directory for each batch. The final reference installation keeps all components. App cleanup, hiding, and background adjustments are independent options.

## Preparation

### Identify the phone and create a backup directory

Open PowerShell in the project root. The example uses D. Confirm your drive letter each time you mount the phone. The timestamp identifies which operation a backup belongs to.

```powershell
Get-Volume | Format-Table DriveLetter, FileSystemLabel, Path
$drive = 'D'
if ((Get-Volume -DriveLetter $drive -ErrorAction Stop).FileSystemLabel -ne 'MainOS') {
    throw 'The drive is not the phone MainOS'
}
$phone = $drive + ':\'
$repo = (Get-Location).Path
$work = Join-Path $repo ('work\' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $work | Out-Null
```

The examples below reuse these variables. If you need a new administrator or TrustedInstaller PowerShell session, check the drive letter again and use the same recorded backup path. Try reading with regular permissions first. If access is denied, run the backup as administrator. Use PowerRun for trusted local writes only if a protected file still denies access. Keep the system directory ownership intact.

### Copy and query the app registration database

Use this section when removing apps or replacing app icons.

Run the following in an administrator PowerShell session. Robocopy exit codes 0–7 are non-fatal. A code of 8 or higher indicates a copy failure. AppRepository snapshots can contain device and user information. Keep them on your PC.

```powershell
$appRepo = Join-Path $phone 'Data\ProgramData\Microsoft\Windows\AppRepository'
$snapshot = Join-Path $work 'AppRepository'
robocopy $appRepo $snapshot /E /B /COPY:DAT /R:0 /W:0
if ($LASTEXITCODE -ge 8) { throw 'Registry backup failed' }

python tools/list_apps.py (Join-Path $snapshot 'StateRepository-Machine.srd') --contains BingNews
```

Record the package full name, AUMID, and registered installation location. Replace the phone's original C drive prefix with the MainOS root you confirmed above. Inspect separate resource packages when present. Keep the SQLite files and matching WAL and SHM together.

### Back up and edit the tile database

```powershell
$tileDir = Join-Path $phone 'Data\Users\DefApps\AppData\Local\TileDataLayer\Database'
$tiles = Join-Path $work 'TileDatabase'
robocopy $tileDir $tiles /E /B /COPY:DAT /R:0 /W:0
if ($LASTEXITCODE -ge 8) { throw 'Tile database backup failed' }
esentutl /mh (Join-Path $tiles 'vedatamodel.edb')
```

- **Validate the working copy**: Edit another copy through an ESE write interface. Read it back and compare the target fields and other rows before running **esentutl /g**. The trial copy must be cleanly closed and require no log replay. You need an ESE-capable write tool and must verify the record format. The SQLite listing tool cannot write to ESE.
- **Trial and rollback**: Keep the phone in Mass Storage. Rename the original **Database** directory in place and preserve it as a rollback set. Put the verified candidate database and its matching files in the active directory with equivalent permissions. Keep old logs with their original database. After boot, check Start, All apps, and relevant app entry points. If necessary, return to Mass Storage, move the trial directory aside and rename the original directory back to **Database**.

## 1. Replace interface symbols with Fluent glyphs

For font replacements, use the backup, verification, write, and rollback commands under “Replace one file and roll it back” in step 3. Set `$relative` and `$replacement` for the font, then recompute `$target` and `$backup`. Replace one font at a time. Store your own fonts in `assets/local/fonts/`.

Set `$relative` to `Windows\Fonts\segmdl2.ttf` and `$replacement` to the full path of your adapted Segoe Fluent Icons TTF.

### App-private icon fonts: final device verification

The seven verified [app-private icon fonts](../assets/fonts/app-glyphs/README.md) are supplied in per-app folders; use the installed versions recorded in the manifest.

In addition to the system `segmdl2.ttf`, the scheme replaces the app-private icon fonts below: **7 TTF files, 8 application paths, and 542 updated codepoints**. The user confirmed successful glyph display in all affected apps. Backup, written-file hashes, file identities, permissions, and hard links passed readback checks. These are icon glyphs; they do not replace body-text fonts or Phone's stock shell artwork.

| App | Candidate folder / font | Version | Package name / version (ARM) | Path inside package | Updated codepoints |
| --- | --- | --- | --- | --- | ---: |
| Alarms & Clock | `Alarms/AlarmMDL2.ttf` | 1.37 | `Microsoft.WindowsAlarms_10.1702.333.0` | `Assets/AlarmMDL2.ttf` | 7 |
| Camera | `Camera/CamMDL2.ttf` | 1.92 | `Microsoft.WindowsCamera_2017.125.41.0` | `Assets/Icons/CamMDL2.ttf` | 51 |
| MessagingLite | `MessagingLite/MsgMDL2.ttf` | 2.07 | `Microsoft.MessagingLite_3.26.24002.0` | `Assets/Fonts/MsgMDL2.ttf` | 56 |
| Phone | `Phone/CallMDL2.ttf` | 2.07 | `Microsoft.CommsPhone_3.43.20002.1000` | `Assets/CallMDL2.ttf` | 68 |
| Photos | `Photos/PhtoMDL2.2.08.ttf` | 2.08 | `Microsoft.Windows.Photos_17.531.10022.2000` | `AppCS/Assets/PhtoMDL2.2.08.ttf` | 116 |
| Groove Music / Movies & TV | `Zune/SegMVR2.ttf` | 2.57 | `Microsoft.ZuneMusic_10.18052.11112.0 / Microsoft.ZuneVideo_10.18052.10712.0` | `Resources/Fonts/SegMVR2.ttf` | 190 |
| Block and Filter | `BlockAndFilter/CallMDL2.ttf` | 1.35 | `Microsoft.BlockandFilter_10.1505.21601.0` | `Assets/CallMDL2.ttf` | 54 |

Package names omit the common `_arm__8wekyb3d8bbwe` suffix. Match the full installed identity rather than overwriting every file with the same name. **Phone/CallMDL2.ttf 2.07 and BlockAndFilter/CallMDL2.ttf 1.35 are different fonts and must not be interchanged.** On the reference phone, Groove Music and Movies & TV share a hard-linked SegMVR2.ttf: write it in place once, read back both aliases, and preserve the link. If another device has independent files, back up, replace, and verify both separately.

Check the supplied manifest's targets, versions, and old/new hashes. Verify that font names, cmap, glyph order, advance widths, and all undeclared glyphs remain unchanged before using the single-file backup and rollback workflow. Retain the per-app candidate folders. The six regenerated earlier candidates differed from the installed fonts only in their head tables, with identical glyphs and metrics; they were not rewritten when Block and Filter was added. The consolidated manifest records the actual installed hashes.

The system Fluent and Emoji fonts remained unchanged during both batches. This update is independent of the abandoned Filled-font experiment. Rollback restores each app's own original TTF while preserving both Zune aliases. See the [consolidated plan](final-installation-plan.md#app-private-fluent-glyph-fonts).

## 2. Replace Emoji artwork with Fluent Emoji

Set `$relative` to `Windows\Fonts\seguiemj.ttf` and `$replacement` to the full path of your Segoe UI Emoji 1.35 flat TTF. Use the same single-file backup and replacement procedure as in step 1.

The [included repaired font](../assets/fonts/seguiemj-1.35-flat-ninjacat-fixed.ttf) fixes the ninja-cat emoji.

## 3. Replace system and Microsoft app icons

The [icon comparison](package-logo-comparison.md) covers Start tiles, All apps, Apps & features, and monochrome notification badges. Preview canvases and padding are standardized. Use the original-sized PNGs from the resource folders for installation.

### Find package logos, app icons, tiles, splash logos, and notification badges

1. On a fresh, read-only copy of the phone's StateRepository, identify the full package name, installed location, and AUMID. In the installed manifest, read **Properties/Logo** for the package logo, **VisualElements/Square44x44Logo** for the application small icon, and **Square150x150Logo** and **DefaultTile** for the tile images. Some legacy entries, including Advanced info and the user PLMN list, declare a direct file path.
2. For a startup image, check **SplashScreen@Image** or **Application.SplashScreenImage**. Look in the registered resource packages as well as the main package. For Voice Recorder on the reference phone, the matching file is **Assets/VoiceRecorderSplashScreen.scale-200.png** in the package whose full name ends in **neutral_split.scale-200_8wekyb3d8bbwe**. The main package supplies scale-100. A desktop Windows SDK includes MakePri, which can dump a copy of a supported PRI with the following command. If it rejects a standalone split PRI, check the split package identity and actual assets.
3. Match the exact package version, existing relative filename, scale and dimensions. Use the corresponding PNG in **assets/icons/**. Match the destination paths in the asset index. Use the original transparent canvas and visible footprint when adapting assets. Size widescreen artwork against the shorter edge. Generate each variant from the high-resolution source. Mail and Calendar use distinct application and startup images. Handle the actual normal, contrast-black, and contrast-white variants separately. Weather uses all three 200% notification badge variants.

```powershell
makepri dump /if (Join-Path $work 'resources.pri') /of (Join-Path $work 'resources.xml') /dt detailed /o
```

### Check for hard links

Run **fsutil hardlink list** on each target PNG before replacing it. For files with multiple paths, follow the optional shared icon procedure below. In the original Lumia backup, MiracastView, PrintDialog, and RingtoneApp shared the package **StoreLogo.png**. The three apps also shared a separate **Logo.png** group. RingtoneApp has an independent **SmallLogo.png**, whose bell artwork can appear in Apps & features. Use the results for your own device.

### Independent MiracastView and PrintDialog icons

The final primary **assets/icons/** collection provides separate Logo, SmallLogo and StoreLogo PNGs for each app. Back up every original hard-link name and its permissions. Detach only the two apps' target names, then install independent files with the original permissions. Preserve RingtoneApp's existing bytes and separate bell icon. Do not overwrite a shared file in place with different artwork. Rollback restores both original bytes and link relationships.

**assets/shared-icons/** now contains only the two retained RingtoneApp logo files; it is no longer the common image source for MiracastView and PrintDialog. Both independent designs were verified on the phone; RingtoneApp was unchanged.

### Separate monochrome notification badges

Locate each badge through **LockScreen/BadgeLogo** and registered resources, then inspect PRI aliases and hard links. Outlook uses **OutlookMailBadge** aliases in addition to **HxMailBadge** and **HxCalendarBadge**. PNG destinations are listed in **assets/optional-badges/icon-index.json**.

When a link group serves both colored app icons and monochrome badges, back up the original file, every path, permissions, and link relationships. Move only the paths that need independent artwork out of the shared group, then install separate files with the original permissions at those paths. Preserve the other aliases on the original file. Record every separated path. Rollback restores both the original contents and link relationships. Use the actual paths on the mounted phone for each group.

Messaging/MessagingLite tiles use the white cutout expression. Their app-list icons and notification badges use the simplified bubble. Outlook Mail and Calendar retain distinct artwork. Phone retains its stock badge.

### Final notification badge results on the reference device

These corrections were written, read back, and confirmed after reboot.

| App | Resources and correction | Device result |
| --- | --- | --- |
| Alarms & Clock | Replaced three 200% AlarmsBadge variants covering normal, contrast-black, and contrast-white. Separated badge paths from the original six-path and three-path hard-link groups while preserving app-list artwork and other aliases. | Fluent monochrome badge confirmed. |
| Outlook Calendar | Rendered 15 images from Calendar-2.svg across five scales and three color variants. | Revised size confirmed. |
| Weather | Rendered three 200% monochrome variants from weather-mono-2.svg. | Revised size confirmed. |
| Xbox Console Companion | Downscaled high-resolution transparent artwork for four 24 px badges, increasing the visible sphere from about 19 px to 23 px. | Revised size confirmed. |
| Microsoft Store | Replaced three 200% StoreBadgeLogo variants covering normal, contrast-black, and contrast-white. The three files are independent on the reference installation. | Fluent monochrome badge confirmed after reboot. |

Calendar and Weather increased from about 75% to about 96% of the canvas along the longest visible edge, using Phone, MessagingLite, and Outlook Mail as size references while retaining a small margin. Each variant keeps its original canvas and monochrome color, rendered down from SVG or high-resolution artwork. The Phone, MessagingLite, and Mail reference files retain their contents. Microsoft Store had been omitted from the earlier write lists and is now included.

### Verified contrast, source quality and final resource selection

| Scope | Final scheme and device result |
| --- | --- |
| Excel, OneNote, Word, Microsoft News, Microsoft Store | Main-entry and tile contrast variants use the corresponding Fluent artwork. OneNote notebook, section and page graphics retain their separate roles. |
| Messaging / MessagingLite | Isolated pixel specks were removed from static artwork. MessagingLite's 13 contrast images match their corrected ordinary white images, including cutout expressions, canvas, size and SIM indicators. Skip classic Messaging when absent; do not invent undeclared contrast paths. Private fonts and embedded XBF artwork are outside this change. |
| Microsoft Solitaire Collection | Artwork uses the maximum native 256 px ICO frame, with the required scale candidates registered in PRI. Large-tile/splash images at 300/400% can exceed source detail. Clarity was confirmed on the reference phone after correcting resource selection. |
| Xbox Console Companion | White SVG artwork uses the **#107C10** brand background. App icons, tiles, package logos, splash and contrast variants share this style; the dedicated small-tile artwork is centered. |

**A high-resolution PNG does not prove that an existing tile selected it.** Read-only inspection found **Tile.CACHEDPROPS** pointing to **scale-200.png** for normal Calculator and Alarms entries, but still to **scale-100.png** for Xbox and Solitaire. In a fresh ESE working copy, update only the corresponding property blocks for these two APPREFs. Xbox's small tile now uses SmallTile instead of MedTile, with #107C10 in VISUALPROPS. Preserve logical resource URIs and let PRI handle scale/contrast selection; do not hard-code every manifest URI to a physical filename.

Declare Xbox's dedicated small tile consistently in its package manifest, registered manifest copy, **Application.Square71x71Logo**, and **MrtApplication.Square71x71LogoReference**. The ordinary/contrast resource sets include registered **100/200/240/300/400%** candidates. Added PNGs require corresponding PRI candidates while preserving original strings, qualifier priorities and embedded data. Keep the manifest Resources scale union consistent as well.

The reference edit retained 98 Tile and 11 TileView rows. Only the intended columns of two tile rows and two Xbox small-tile registration fields changed. No cache directory was wiped, and no component was removed or hidden. Files, hard links, permissions and rollback were checked. After reboot, the user confirmed normal Xbox/Solitaire clarity and a centered Xbox small tile. **The density/cache correction leaves both apps' monochrome notification badges unchanged.** Compare a normal app on another phone before choosing its scale; never reuse the reference device's record IDs or cached absolute paths.

See the [final installation plan](final-installation-plan.md) and [assets/installation-plan.json](../assets/installation-plan.json) for ordering, property keys and backup scope. Personal databases and backups stay local. Messaging private-font artwork remains excluded. File Explorer package/certificate file icons are now included as described below.

### Maps and Field Test splash corrections

Both corrections were written, read back, and confirmed after reboot.

| App | Actual resource | Correction |
| --- | --- | --- |
| Maps 5.1808.2912.0 | `Assets/AppTiles/contrast-black/MapsSplashScreen.scale-200.png` and `contrast-white/MapsSplashScreen.scale-200.png` | The PRI references only these two 200% images, with no normal variant. Both use colored Fluent artwork on the original 1240 × 600 canvas, retaining the original artwork height and center. |
| Field Test 1.0.11.2 | `Assets/SplashScreen.scale-240.png` | Replaced the solid green image with a transparent canvas and the purple Fluent flask. The 1152 × 1920 canvas is retained. The visible artwork height is 230 px, approximately 96 logical pixels at 240%, matching the scale of Calculator, Alarms & Clock, and File Explorer splash artwork. |

The Maps manifest already declared a transparent splash background, but the registration still retained a white value. Match its full AUMID and change **Application.SplashScreenBackgroundColor** from **16777215** to **0** alongside the image replacement. Back up the PNGs, registration database, and matching WAL/SHM files before writing, and restore the same batch together when rolling back. Both corrections preserve the existing app-list icons, tiles, and PRI files.

### Verified startup sizing and theme variants

The final resources include the confirmed OneDrive, Tips, Lumia Highlights, and Get Help startup replacements, followed by 59 startup PNG corrections across 54 file groups. After reboot, the device owner confirmed the startup artwork sizes and both light and dark theme appearances.

OneDrive is larger, Calculator slightly larger, and Podcasts smaller. Startup contrast-black/contrast-white variants now use the corresponding colored Fluent artwork for Money, Microsoft News, Weather, Edge, Alarms & Clock, Calculator, Outlook Mail and Calendar, Voice Recorder, Microsoft Store, and Xbox Console Companion. Tips and Voice Recorder also require their registered scale resource packages. Select exact paths from the asset index.

Word, Excel, PowerPoint, OneNote, Paint 3D, the unmodified legacy Microsoft.Wallet_1.0.16328.0 package, and transparent startup resources retain their existing artwork. The newer Microsoft.MicrosoftWallet_2.3.17311.0 entry already uses the confirmed colored Microsoft Wallet logo. Continuum retains its nonstandard square startup canvas. Existing background settings remain unchanged.

Before writing, back up every member of each actual hard-link group. Startup aliases sharing app-list, tile, or notification resources must be separated only where their required artwork differs, retaining the other aliases and original permissions. This verified startup batch backed up 62 paths and checked 231 protected files; the single-color notification badges remain intact. Read back image hashes and verify link groups. Restore batches in reverse order when rolling back.

### File Explorer in-app folder artwork

The six files under **Windows/SystemApps/Microsoft.Windows.FileExplorer_cw5n1h2txyewy/Assets/** are **Folder_Large.scale-100.png**, **Folder_Large.scale-200.png**, **Folder_Large.scale-400.png**, and the matching three **Folder_Small** variants. They use the supplied Fluent folder artwork, preserving the original transparent canvases and centering the aspect-correct image within the stock bounds.

The ICO source is 256 × 256, with a visible 224 × 176 image. The Large 400% candidate keeps that native resolution instead of upscaling, so it has additional padding on its 384 × 384 canvas. The other five variants fit at native resolution or smaller. All six device paths were independent files. Back up each original, write the matching indexed PNG, and verify hashes and links. The six replacements and 27 unchanged app files were checked; the owner confirmed the folder display after reboot. This change leaves File Explorer's app icon, tiles, startup image, executable, font, and PRI unchanged.

### File Explorer internal file-type icons

Package and enterprise-certificate file icons come from PNG resources in **Windows/System32/EnterpriseIconsAssets<resolution>.dll**, independently of folder artwork and system fonts. Use the [PNG index](../assets/enterprise-file-icons/index.json) and [packing method](enterprise-file-icons-packing.md) to replace six named RT_RCDATA (type 10), language 1033 resources in a local copy of the device's original DLL: **XAPFILEICON_LARGE/MEDIUM/SMALL** and **AETXFILEICON_LARGE/MEDIUM/SMALL**.

The reference Lumia 950 XL had only **EnterpriseIconsAssets1440x2560.dll**, so only that existing file was written. The supplied emulator DLL was x86 and was not deployed. The phone's original ARM DLL retained its machine type, non-resource sections, other resources, canvases and transparency. The backup hash and a local write/restore exercise were checked before deployment. Readback verified the written hash, file identity, hard link and permissions. After reboot, the owner confirmed normal file-icon display in both light and dark themes. No caches, databases or components were removed or changed.

The repository supplies 36 PNGs across six resolutions and a local packing method, with no original or patched DLLs. Other resolutions were not tested on this reference phone. Rollback restores the complete device-specific backup DLL and verifies its hash, permissions and links; never substitute an emulator or another phone's DLL.

### Storage state artwork

Back up the resolution-specific DLL used by the device. The Lumia 950 XL reference file is **Windows/System32/UIXMobileAssets1440x2560.dll**. Locate the six PNG resources in a local working copy, replace them by name, and preserve resource types, languages, and all other content. Use distinct artwork for the on/off states.

| Surface | Resource names |
| --- | --- |
| All apps | `allapp.storagesense.off.png`, `allapp.storagesense.on.png` |
| Small tile | `start.tile.storagesense.off.small.png`, `start.tile.storagesense.on.small.png` |
| Medium tile | `start.tile.storagesense.off.png`, `start.tile.storagesense.on.png` |

The medium artwork is centered against Calculator's vertical padding, with a visible height of approximately 32% of the reference canvas. PNG artwork is kept in the project and the DLL is built locally. Use resources matching the installed device and artwork. Restore the original DLL from the same batch to roll back.

### Replace one file and roll it back

Use the example below for a file with a single path. Back up the original before writing the replacement.

```powershell
$relative = 'Data\Programs\WindowsApps\Microsoft.BingNews_4.31.12124.0_arm__8wekyb3d8bbwe\Assets\AppTiles\News_LogoSmall.scale-200.png'
$target = Join-Path $phone $relative
$replacement = Join-Path (Join-Path $repo 'assets\icons') $relative
$backup = Join-Path (Join-Path $work 'original') $relative

if (!(Test-Path -LiteralPath $target -PathType Leaf) -or
    !(Test-Path -LiteralPath $replacement -PathType Leaf) -or
    (Test-Path -LiteralPath $backup)) {
    throw 'Missing target or replacement, or a backup already exists'
}
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $backup) | Out-Null
Copy-Item -LiteralPath $target -Destination $backup -ErrorAction Stop
if ((Get-FileHash -LiteralPath $backup).Hash -ne (Get-FileHash -LiteralPath $target).Hash) {
    throw 'Backup hash mismatch'
}
try {
    [IO.File]::WriteAllBytes($target, [IO.File]::ReadAllBytes($replacement))
    if ((Get-FileHash -LiteralPath $target).Hash -ne (Get-FileHash -LiteralPath $replacement).Hash) {
        throw 'Replacement hash mismatch'
    }
} catch {
    [IO.File]::WriteAllBytes($target, [IO.File]::ReadAllBytes($backup))
    throw
}
```

To roll back, confirm that the package version is unchanged and the target still matches your replacement. Restore the backup and compare the hashes.

```powershell
if ((Get-FileHash -LiteralPath $target).Hash -ne (Get-FileHash -LiteralPath $replacement).Hash) {
    throw 'The target has changed. Check the package version and current file'
}
[IO.File]::WriteAllBytes($target, [IO.File]::ReadAllBytes($backup))
if ((Get-FileHash -LiteralPath $target).Hash -ne (Get-FileHash -LiteralPath $backup).Hash) {
    throw 'Restore hash mismatch'
}
```

Additional optional artwork is in **assets/optional-icons/**. Match the installed version and existing path, and back up each original file before replacement.

### System rendering and legacy apps

Phone is a system component and retains its stock app icons, tiles, and notification badge. Special system templates render some dynamic Phone and Messaging tile states, so PNG replacement cannot control every state. Messaging uses the adapted static Fluent artwork while retaining system-rendered dynamic states.

Transfer my Data retains its original icons and splash background. Its Windows Phone Silverlight legacy entry uses WM Iconic tiles, which render colored artwork as a monochrome mask. Repinned tiles continued to use those legacy resources after the Appx images were replaced. Color rendering would require changing the template and registration behavior, so the final scheme retains the original implementation.

## 4. Remove tile, app-list, and splash background declarations (optional)

Background adjustments are independent of uninstalling apps, hiding apps, and replacing icons. Back up the relevant manifests and databases before changing backgrounds.

- **Transparent background**: On the offline ESE copy, find the target by AUMID. Compare its **Tile.VISUALPROPS** background property with an already transparent tile from the same phone, such as Edge. On the reference build the property ID was **0x000F003A**. Replace the entire property block, including its length. Keep unrelated properties and views intact.
- **Startup background.** For Podcasts, MSN News, Edge, Outlook Mail, Outlook Calendar and Voice Recorder, remove the fixed **BackgroundColor** attribute from the relevant **SplashScreen** element in the backed-up manifest copy. In a fresh local SQLite working copy, set only the matching **Application.SplashScreenBackgroundColor** values to **0**, following the same convention as Calculator on the reference phone. Keep each startup PNG transparent around the artwork. Windows decides the fallback color.
- **Edge background.** ContentProcess and BCHost can retain blue declarations after the main entry is transparent. Set their **VisualElements.BackgroundColor** to **transparent** and, in the database working copy, set **Application.BackgroundColor** to **16777215 (0x00FFFFFF)** by full AUMID. The final device result confirms that this removes the blue background in Apps & features.
- **App-list background.** Connect, MiracastView, PrintDialog and RingtoneApp use the transparent **Application.BackgroundColor** value from the same phone. The two Microsoft account providers use **#FF464646** in that field. Identify the account entries as **Microsoft.CloudExperienceHost** and **Microsoft.AAD.BrokerPlugin**. The field for startup backgrounds is independent.
- **Validate and roll back.** Save the current database together with any WAL and SHM files. Take a consistent SQLite backup and edit the copy by matching the full package identity and AUMID. Run **PRAGMA integrity_check** and verify the intended rows. Before installing, compare the mounted files with the original backup, including any sidecars. Stage the candidate with the original permissions, rename the original database and sidecars as a set, and install the candidate. Restore the original matching set and manifests together if rollback is needed. Keep the phone offline during the operation. Xbox Console Companion uses white artwork on **#107C10**. Its application and splash background fields use signed ARGB **-15696880 (0xFF107C10)**, matching the pinned tile VISUALPROPS background.
## Hide the Groove Music sidebar Spotify promotion (optional)

The [complete procedure](groove-sidebar-spotify.md), [local preparation tool](../tools/prepare_groove_sidebar.py), and [strict-hash recipe](../assets/patches/groove-sidebar-spotify.json) cover both original/first-attempt inputs and restoration to the pre-experiment PRI.

Verified on the reference phone with `Microsoft.ZuneMusic_10.18052.11112.0_arm__8wekyb3d8bbwe`: `Files/PrimaryPivots.xbf`, embedded in `resources.pri`, contains an unnamed Grid in row 8 whose only child is the Spotify `SecondaryPivotButton`. The final change sets the parent to `Visibility=Collapsed` and `IsHitTestVisible=False`, retaining the button's original properties and command connections. The first attempt, which collapsed only the button, failed on the phone and is superseded.

Back up the entire PRI, hash, permissions, and all hard links. Prepare a candidate from the matching device file on the PC. Change only this embedded layout, preserve PRI/XBF lengths, and reparse both files to verify that all other resources, qualifiers, and values remain identical. Then follow the single-file write and rollback procedure. Do not reuse fixed offsets on another build or substitute blank text/background artwork for removing the entry. This change does not modify EXE/DLL files, the music library, migration commands, or databases.

After reboot, the user confirmed that **the sidebar Spotify promotion disappeared, no empty space remained, and playback worked normally**. Readback hash, file identity, permissions, and hard links passed verification. To undo the change, restore the complete PRI from before either experiment, rather than the ineffective first candidate. See the [consolidated plan](final-installation-plan.md#groove-music-sidebar-spotify-promotion-optional) for scope and applicability.

## 5. Remove broken or unused apps

### Uninstall apps (optional)

1. On the normally booted phone, try the system uninstall option first. Use the registration database query in Preparation to confirm the app's package identity. If its All apps entry and package registration are gone after boot, uninstall is complete.
2. If forced offline removal is necessary, back up the app directory and data, then take fresh copies of the registration and tile databases. Identify the main package, resources, user registration, and dependencies. Edit working copies of the databases.
3. Handle the app files, package registration, and tile records for the same target. Use the deployment interface for supported deregistration first. For manual database edits, check table relationships and scope the edits to the full package identity. Find the ESE tile by AUMID or actual APPREF, check all view references, remove the matching entries and update their counts, then remove any unreferenced target row. Do not reuse another phone's record IDs.
4. Once you have verified the scope, isolate the app's own directory offline and retain the original. Follow the tile database procedure in Preparation before writing back. This project has no forced-uninstall command that covers all package types and dependencies. If you cannot confirm the registration dependencies or ESE changes, stop at read-only inspection and keep the phone in its current state.

### Hide apps (optional)

Back up the entire tile database directory. In an ESE working copy, find the target tile by AUMID or actual APPREF and identify the All apps TileView. Remove the target reference from that view, then update its count and the tile's VIEWREFCOUNT. Preserve app registration, files, protocols, and references in other views.

A hidden app can still open through its retained Settings entry, protocol, or other entry point. Pinning it again depends on the entry points the app provides.
