# Remove the Groove Music sidebar Spotify promotion

[简体中文](groove-sidebar-spotify.zh-CN.md) · [Manual](manual.en.md#hide-the-groove-music-sidebar-spotify-promotion-optional)

The final parent-container patch was verified after reboot on the reference Lumia 950 XL: the Spotify sidebar promotion disappeared, no empty space remained, and playback was normal. This is for **Microsoft.ZuneMusic_10.18052.11112.0_arm__8wekyb3d8bbwe** only.

## Supplied patch

- [Preparation tool](../tools/prepare_groove_sidebar.py): Python 3 standard library only; creates new local files, never installs them.
- [Patch recipe](../assets/patches/groove-sidebar-spotify.json): exact hashes and small equal-length byte substitutions, rather than a full replacement PRI.
- The tool accepts only the verified original, ineffective first-attempt, and final PRI states. Unknown hashes are rejected even when the package version matches. There is no force option.

| State | SHA-256 |
| --- | --- |
| Original before both experiments | `29bb13c7b8acdcb386834dfcc1a0af0fa0f59cda4e3a811765042ecd107e1bdc` |
| Ineffective button-only attempt | `d0514920f395e625fb31d9b0492f01483250cc906494dfffd1af23711a2e10e8` |
| Final parent-container patch | `88e905e392e55acf2ca38a89fc9f1517f599d37cf7030fceed83583767d4e190` |

The patch collapses the unnamed row-8 parent Grid of `SecondaryPivotButton` and sets `IsHitTestVisible=False`. The child button retains its original properties and command connections. The final PRI/XBF lengths and offsets remain unchanged. Reference-device preparation reparsed both formats and confirmed every other resource, qualifier, and embedded payload was unchanged. The downloadable tool reproduces those exact bytes; it does not decompile/rebuild the complete PRI.

## 1. Back up and identify the phone

Run PowerShell from the repository root with the offline phone mounted in Mass Storage. Check the volume identity against your own phone. Use administrator or TrustedInstaller privileges if the protected file denies access; do not take ownership of the entire directory. These commands write to the phone only in step 3.

```powershell
$ErrorActionPreference = 'Stop'
$repo = (Get-Location).Path
$phone = 'D:\'
$volume = Get-Volume -DriveLetter D -ErrorAction Stop
if ($volume.FileSystemLabel -ne 'MainOS') { throw 'Not the phone MainOS' }
$relative = 'Data\Programs\WindowsApps\Microsoft.ZuneMusic_10.18052.11112.0_arm__8wekyb3d8bbwe\resources.pri'
$target = Join-Path $phone $relative
$work = Join-Path $repo ('work\groove-sidebar-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
if ([IO.Path]::GetFullPath($work).StartsWith($phone, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Keep the work directory on the PC, outside the phone volume'
}
if (Test-Path -LiteralPath $work) { throw 'Choose a new work directory' }
New-Item -ItemType Directory -Path $work | Out-Null
$backup = Join-Path $work 'before.pri'
$candidate = Join-Path $work 'candidate.pri'
$stock = Join-Path $work 'stock.pri'

function Get-PriMetadata([string]$Path) {
    $id = & fsutil file queryfileid $Path
    if ($LASTEXITCODE -ne 0) { throw 'Cannot read file identity' }
    $links = @(& fsutil hardlink list $Path)
    if ($LASTEXITCODE -ne 0) { throw 'Cannot read hard links' }
    $links = @($links | ForEach-Object { $_.Trim() } | Where-Object { $_ } | Sort-Object)
    if ($links.Count -ne 1) { throw 'Unexpected shared PRI; inspect all aliases before proceeding' }
    [pscustomobject]@{
        FileId = ($id -join "`n").Trim()
        Links = ($links -join "`n")
        Sddl = (Get-Acl -LiteralPath $Path).Sddl
    }
}
$before = Get-PriMetadata $target
$before | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $work 'metadata.json') -Encoding UTF8
$volume.Path | Set-Content -LiteralPath (Join-Path $work 'volume.txt')
Copy-Item -LiteralPath $target -Destination $backup -ErrorAction Stop
$beforeHash = (Get-FileHash -LiteralPath $backup).Hash
if ((Get-FileHash -LiteralPath $target).Hash -ne $beforeHash) { throw 'Backup hash mismatch' }
```

## 2. Prepare the final patch and a complete stock rollback

The Python commands below only create local files. Starting from the ineffective first attempt is supported. Keep the original PC backup too.

```powershell
py tools/prepare_groove_sidebar.py --input $backup --output $candidate
if ($LASTEXITCODE -ne 0) { throw 'Preparation refused; do not write the phone' }
py tools/prepare_groove_sidebar.py --mode restore --input $candidate --output $stock
if ($LASTEXITCODE -ne 0) { throw 'Rollback preparation failed' }
$finalHash = '88e905e392e55acf2ca38a89fc9f1517f599d37cf7030fceed83583767d4e190'
$stockHash = '29bb13c7b8acdcb386834dfcc1a0af0fa0f59cda4e3a811765042ecd107e1bdc'
if ((Get-FileHash -LiteralPath $candidate).Hash -ine $finalHash -or
    (Get-FileHash -LiteralPath $stock).Hash -ine $stockHash) { throw 'Prepared file mismatch' }
Get-Content -LiteralPath ($candidate + '.verification.json')
```

If the source is already final, the tool reports `already_in_requested_state: true`. No phone write is needed. If the source hash is unknown, stop and inspect that exact version locally; do not bypass the check or copy another device's complete PRI over it.

## 3. Write in place and verify

Keep the same variables and backup directory. Recheck the volume, live bytes and metadata immediately before writing. Write the existing file in place; do not delete, rename or replace it with a new file identity.

```powershell
if ((Get-Volume -DriveLetter D).Path -ne $volume.Path) { throw 'Mounted phone changed' }
if ((Get-FileHash -LiteralPath $target).Hash -ne $beforeHash) { throw 'Live PRI changed' }
if ((Get-PriMetadata $target | ConvertTo-Json -Compress) -ne
    ($before | ConvertTo-Json -Compress)) { throw 'Live metadata changed' }
try {
    [IO.File]::WriteAllBytes($target, [IO.File]::ReadAllBytes($candidate))
    if ((Get-FileHash -LiteralPath $target).Hash -ine $finalHash) { throw 'Readback hash mismatch' }
    if ((Get-PriMetadata $target | ConvertTo-Json -Compress) -ne
        ($before | ConvertTo-Json -Compress)) { throw 'Identity, permissions or links changed' }
} catch {
    $failure = $_
    [IO.File]::WriteAllBytes($target, [IO.File]::ReadAllBytes($backup))
    if ((Get-FileHash -LiteralPath $target).Hash -ne $beforeHash -or
        (Get-PriMetadata $target | ConvertTo-Json -Compress) -ne
        ($before | ConvertTo-Json -Compress)) { throw 'Rollback verification failed; retain Mass Storage and backups' }
    throw $failure
}
```

Reboot and check the expanded sidebar, no empty advertisement space, playback, and ordinary navigation. This patch changes no EXE/DLL, fonts, migration commands, music library or database. Keep original, candidate, reconstructed stock, metadata, and verification reports on the PC.

## 4. Roll back to before either experiment

Remount the same phone. If opening a new PowerShell session, define `Get-PriMetadata` as in step 1; the block below asks for the recorded PC backup directory and re-establishes the other variables. Do not rerun the backup-creation step. Recheck the volume and file identity before restoring. Use **stock.pri**, not `before.pri` if that backup was the ineffective first attempt.

```powershell
$ErrorActionPreference = 'Stop'
$phone = 'D:\'
$work = Read-Host 'Full path of the existing PC backup directory'
$relative = 'Data\Programs\WindowsApps\Microsoft.ZuneMusic_10.18052.11112.0_arm__8wekyb3d8bbwe\resources.pri'
$target = Join-Path $phone $relative
$stock = Join-Path $work 'stock.pri'
$candidate = Join-Path $work 'candidate.pri'
$finalHash = '88e905e392e55acf2ca38a89fc9f1517f599d37cf7030fceed83583767d4e190'
$stockHash = '29bb13c7b8acdcb386834dfcc1a0af0fa0f59cda4e3a811765042ecd107e1bdc'
if ((Get-Volume -DriveLetter D).Path -ne (Get-Content -LiteralPath (Join-Path $work 'volume.txt') -Raw).Trim()) {
    throw 'Wrong mounted phone'
}
$before = Get-Content -LiteralPath (Join-Path $work 'metadata.json') -Raw | ConvertFrom-Json
if ((Get-FileHash -LiteralPath $target).Hash -ine $finalHash -or
    (Get-FileHash -LiteralPath $stock).Hash -ine $stockHash) { throw 'Rollback inputs changed' }
if ((Get-PriMetadata $target | ConvertTo-Json -Compress) -ne
    ($before | ConvertTo-Json -Compress)) { throw 'Metadata changed' }
try {
    [IO.File]::WriteAllBytes($target, [IO.File]::ReadAllBytes($stock))
    if ((Get-FileHash -LiteralPath $target).Hash -ine $stockHash -or
        (Get-PriMetadata $target | ConvertTo-Json -Compress) -ne
        ($before | ConvertTo-Json -Compress)) { throw 'Restore verification failed' }
} catch {
    [IO.File]::WriteAllBytes($target, [IO.File]::ReadAllBytes($candidate))
    if ((Get-FileHash -LiteralPath $target).Hash -ine $finalHash) { throw 'Restore recovery failed' }
    throw
}
```

The helper's patch and restore paths were checked against the actual archived reference files. The command examples describe the manual in-place workflow; they do not automatically request elevation or clear caches, change registration, or operate on other packages. No complete original/patched PRI or device backup is distributed.
