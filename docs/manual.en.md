# Manual guide

[简体中文](手动操作.md) · **English** · [Project home](../README.md)

Run the examples on a **Windows PC**. Back up MainOS, Data, and personal files before changing the phone. Confirm WPI can enter Mass Storage and return to normal boot. Make one change at a time and verify it before moving on.

## 1. Identify the phone and create a backup directory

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

## 2. Copy and query the app registration database

Run the following in an administrator PowerShell session. Robocopy exit codes 0–7 are non-fatal. A code of 8 or higher indicates a copy failure. AppRepository snapshots can contain device and user information. Keep them on your PC.

```powershell
$appRepo = Join-Path $phone 'Data\ProgramData\Microsoft\Windows\AppRepository'
$snapshot = Join-Path $work 'AppRepository'
robocopy $appRepo $snapshot /E /B /COPY:DAT /R:0 /W:0
if ($LASTEXITCODE -ge 8) { throw 'Registry backup failed' }

python tools/list_apps.py (Join-Path $snapshot 'StateRepository-Machine.srd') --contains BingNews
```

Record the package full name, AUMID, and registered installation location. Replace the phone's original C drive prefix with the MainOS root you confirmed above. Inspect separate resource packages when present. Keep the SQLite files and matching WAL and SHM together.

## 3. Replace a PNG and roll it back

1. Update the app to the latest compatible version and identify its actual installation path. In the manifest, **Square44x44Logo** usually supplies the app list and **Square150x150Logo** the medium tile. Small and wide tiles, target sizes, and high-contrast variants may use other files.
2. Check the scale and target-size variants. For example, MSN News declares **Assets\AppTiles\News_LogoSmall.png**, but the reference phone uses **News_LogoSmall.scale-200.png**. Keep the original dimensions, format, alpha channel, filename, and directory. Use Pillow or another tool that preserves transparency to convert the largest ICO layer to PNG.
3. Select a local PNG for the exact package version and relative path, or make your own PNG at the same size. The example changes one file. If your app is installed elsewhere, use the path returned by your query.
4. Back up each file before writing. The command overwrites the contents of the existing file and preserves its ACL. Run replacement and rollback in Mass Storage mode.

```powershell
$relative = 'Data\Programs\WindowsApps\Microsoft.BingNews_4.31.12124.0_arm__8wekyb3d8bbwe\Assets\AppTiles\News_LogoSmall.scale-200.png'
$target = Join-Path $phone $relative
$replacement = Join-Path (Join-Path $repo 'assets\local\icons') $relative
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

## 4. Replace a font

Reuse the single-file backup, verification, write, and rollback commands from section 3. Change these two variables. Handle one font at a time after checking its internal names, cmap, or color tables as appropriate.

| Use | relative | replacement |
|---|---|---|
| Interface symbols | Windows\Fonts\segmdl2.ttf | Full path to your compatible Segoe MDL2 Assets candidate |
| Emoji | Windows\Fonts\seguiemj.ttf | Full path to your Segoe UI Emoji COLRv0 candidate |

Set those variables for your font, then recompute target and backup. Git does not contain Windows fonts. If a locally assembled copy includes candidates, they are under assets/local/fonts.

## 5. Uninstall apps or hide Storage

### Uninstall apps

1. On the normally booted phone, try the system uninstall option first. Use section 2 to confirm the app's package identity. If its All apps entry and package registration are gone after boot, uninstall is complete.
2. If forced offline removal is necessary, back up the app directory and data, then take fresh copies of the registration and tile databases. Identify the main package, resources, user registration, and dependencies. Edit working copies of the databases.
3. Handle the app files, package registration, and tile records for the same target. Use the deployment interface for supported deregistration first. For manual database edits, check table relationships and scope the edits to the full package identity. Find the ESE tile by AUMID or actual APPREF, check all view references, remove the matching entries and update their counts, then remove any unreferenced target row. Do not reuse another phone's record IDs.
4. Once you have verified the scope, isolate the app's own directory offline and retain the original. Follow section 6 to verify before writing back. This project has no forced-uninstall command that covers all package types and dependencies. If you cannot confirm the registration dependencies or ESE changes, stop at read-only inspection and keep the phone in its current state.

### Storage

Find Storage's Tile.APPREF and TILEHASH in an ESE working copy, and identify the TileView that corresponds to All apps. Remove only Storage's GUID from that view, then update its count and Storage's VIEWREFCOUNT. Keep the Tile row and references in other views, as well as app registration and the Settings protocol.

In the verified layout, TILESINVIEWEX begins with a four-byte little-endian count and has 16 bytes per GUID. Confirm that its length equals four plus 16 times the count, and that the GUIDs match Tile rows. After boot, check both All apps and Settings → System → Storage.

## 6. Tile backgrounds and ESE copies

```powershell
$tileDir = Join-Path $phone 'Data\Users\DefApps\AppData\Local\TileDataLayer\Database'
$tiles = Join-Path $work 'TileDatabase'
robocopy $tileDir $tiles /E /B /COPY:DAT /R:0 /W:0
if ($LASTEXITCODE -ge 8) { throw 'Tile database backup failed' }
esentutl /mh (Join-Path $tiles 'vedatamodel.edb')
```

- **Transparent background**: On the offline ESE copy, find the target by AUMID. Compare its **Tile.VISUALPROPS** background property with an already transparent tile from the same phone, such as Edge. On the reference build the property ID was **0x000F003A**. Replace the entire property block, including its length. Keep unrelated properties and views intact.
- **Validate the working copy**: Edit another copy through an ESE write interface. Read it back and compare the target fields and other rows before running **esentutl /g**. The trial copy must be cleanly closed and require no log replay. You need an ESE-capable write tool and must verify the record format. The SQLite listing tool cannot write to ESE.
- **Trial and rollback**: Keep the phone in Mass Storage. Rename the original **Database** directory in place and preserve it as a rollback set. Put the verified candidate database and its matching files in the active directory with equivalent permissions. Keep old logs with their original database. After boot, check Start, All apps, and relevant app entry points. If necessary, return to Mass Storage, move the trial directory aside and rename the original directory back to **Database**.

The verification results in the README are for reference. Use the packages, tile records, and backups from your own phone.
