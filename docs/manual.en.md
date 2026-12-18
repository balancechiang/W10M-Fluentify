# Manual guide

[简体中文](手动操作.md) · **English** · [Project home](../README.en.md)

Run the examples on a **Windows PC**. Back up MainOS, Data, and personal files before changing the phone. Confirm WPI can enter Mass Storage and return to normal boot. Change one group of files at a time.

## 1. Identify the phone and create a backup directory

Open PowerShell in the project root. Set the drive letter to the phone's **MainOS** volume. Use a new timestamped directory for each operation. If you switch to an elevated shell, recheck the drive and continue using the same recorded backup path.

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

## 2. Inspect app registration

Run the following in an administrator PowerShell session. Robocopy exit codes 0–7 are non-fatal. A code of 8 or higher indicates a copy failure. Keep AppRepository snapshots on your PC and outside Git.

```powershell
$appRepo = Join-Path $phone 'Data\ProgramData\Microsoft\Windows\AppRepository'
$snapshot = Join-Path $work 'AppRepository'
robocopy $appRepo $snapshot /E /B /COPY:DAT /R:0 /W:0
if ($LASTEXITCODE -ge 8) { throw 'Registry backup failed' }

python tools/list_apps.py (Join-Path $snapshot 'StateRepository-Machine.srd') --contains BingNews
```

Record the package full name, AUMID, and registered installation location. Replace the phone's original C drive prefix with the MainOS root you confirmed above. Inspect separate resource packages when present. Keep the SQLite files and matching WAL and SHM together.

## 3. Replace a PNG and roll it back

1. Update the chosen app to its latest compatible version and identify the actual package path. The manifest's **Square44x44Logo** usually supplies the app list, while **Square150x150Logo** supplies the medium tile. Check scale variants, target sizes, and separate resource directories.
2. Prepare a transparent PNG with the same canvas dimensions, filename, and relative path. The example uses News and an exact-version local replacement. Substitute the path from your device if it differs.
3. Back up the original and verify its hash before writing. The command overwrites the contents of the existing file so its permissions stay attached. Run both replacement and rollback in Mass Storage mode.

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

To roll back, confirm the package is still the same version and the target still matches the replacement you applied.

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

Use the single-file backup and replacement procedure above. Set **relative** to **Windows\Fonts\segmdl2.ttf** for interface symbols or **Windows\Fonts\seguiemj.ttf** for Emoji. Set **replacement** to the full path of your matching font candidate, then recompute **target** and **backup**. Replace one font at a time. Check the internal font name and cmap for interface symbols, and the internal font name and color tables for Emoji. Git does not include the Windows fonts.

## 5. Uninstall an app or hide Storage

- **Normal uninstall**: Identify the app first, then uninstall from the running phone. If both its registration and All apps entry are gone, no database edit is needed.
- **Offline removal**: Keep app files, app data, the registration store and the complete tile database as a rollback set. Inspect dependencies and target package relationships on copies. Use the deployment interface for supported deregistration. For ESE references, match **Tile.APPREF** and **TILEHASH** to **TileView.TILESINVIEWEX**. Remove only the relevant references, keep the order of other items, and update the counts before removing an unreferenced tile row. Isolate only the target app's directory after verifying scope. This project has no general-purpose forced-uninstall command.
- **Storage**: Identify its specific reference in the All apps view, remove just that GUID from the view, and update the view count and the tile's **VIEWREFCOUNT**. Keep the tile row, registration, settings protocol, and all other views. The verified **TILESINVIEWEX** format starts with a four-byte little-endian count followed by 16 bytes per GUID. Confirm both length and correspondence to Tile rows on your own copy before editing.

## 6. Inspect and validate a tile database copy

```powershell
$tileDir = Join-Path $phone 'Data\Users\DefApps\AppData\Local\TileDataLayer\Database'
$tiles = Join-Path $work 'TileDatabase'
robocopy $tileDir $tiles /E /B /COPY:DAT /R:0 /W:0
if ($LASTEXITCODE -ge 8) { throw 'Tile database backup failed' }
esentutl /mh (Join-Path $tiles 'vedatamodel.edb')
```

- **Transparent background**: On the offline ESE copy, find the target by AUMID. Compare its **Tile.VISUALPROPS** background property with an already transparent tile from the same phone, such as Edge. On the reference build the property ID was **0x000F003A**. Replace the entire property block, including its length. Keep unrelated properties and views intact.
- **Validation**: Edit another working copy through an ESE write interface, re-read the affected rows and compare them with the source, then run **esentutl /g**. Use a cleanly closed candidate that needs no log replay. The repository's SQLite helper is read-only and cannot edit ESE.
- **Trial and rollback**: Keep the phone in Mass Storage. Rename the original **Database** directory in place and preserve it as a rollback set. Put the verified candidate database and its matching files in the active directory with equivalent permissions. Keep old logs with their original database. After boot, check Start, All apps, and relevant app entry points. If necessary, return to Mass Storage, move the trial directory aside and rename the original directory back to **Database**.
