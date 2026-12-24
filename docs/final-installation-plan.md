# Final installation plan

This is the consolidated, reboot-verified scheme for the reference Lumia 950 XL running Windows 10 Mobile 1709 (10.0.15254.603). Use [assets/installation-plan.json](../assets/installation-plan.json) as the machine-readable companion and the [manual](manual.en.md) for the offline backup/write procedure. The [comparison](package-logo-comparison.md) shows the final artwork with normalized preview canvases; install the original-sized indexed PNGs.

## Final resource collections

| Collection | Index | Final role |
| --- | --- | --- |
| Primary PNGs | [assets/icon-index.json](../assets/icon-index.json) | App-list, tile, package and splash artwork; includes independent MiracastView and PrintDialog files and registered scale variants |
| Additional artwork | [optional-icons index](../assets/optional-icons/icon-index.json) | Resolution-specific optional resources, including Storage states and File Explorer folder artwork |
| Notification badges | [optional-badges index](../assets/optional-badges/icon-index.json) | Separate monochrome resources and aliases |
| Retained logos | [shared-icons index](../assets/shared-icons/icon-index.json) | Only the two retained RingtoneApp logo files; do not reuse them for the independent component designs |
| Explorer file types | [PNG index](../assets/enterprise-file-icons/index.json) | Six named package/certificate PNG resources per resolution; pack into the device original DLL locally |
| Xbox source | [White SVG](../assets/source-artwork/xbox-white.svg) | White mark for the #107C10 brand style |

Keep Phone and Transfer my Data stock. RingtoneApp's existing bell and logo bytes remain unchanged. Messaging's private font/XBF artwork remains excluded. File Explorer package/certificate file icons are included through the device-specific resource packing step below. No app or component is removed or hidden by this icon scheme. Fonts and the abandoned filled-font experiment are not part of this update.

## 1. Freeze the device-specific backup

Verify the mounted MainOS volume and Data mapping. Identify exact package versions and AUMIDs. Before modifying a working copy, save original file bytes/hashes, every hard-link name, owner and ACL. Capture StateRepository with the same WAL/SHM set and the entire TileDataLayer database directory, including its ESE logs, checkpoint and JFM. Work on separate copies, not the preserved backups.

Do not deploy the reference phone's database, tile IDs or user-specific records to another phone. The repository supplies images and a preparation recipe, not personal database snapshots or prebuilt replacement application PRIs.

## 2. Apply the final PNG map and hard-link rules

Match each destination against the exact collection index. Check hard links before writing. Keep shared aliases together only when every alias is meant to receive the same image. Separate only the required names when artwork differs, retaining the original file and link relationships for rollback.

MiracastView and PrintDialog each use their own Logo.png, SmallLogo.png and StoreLogo.png. Detach these six names from their original 3/3/2 groups; leave RingtoneApp's names on the original bytes. The final primary index contains these six independent destinations. Do not apply the old generic image to all original aliases.

The high-contrast resource sets for Excel, Word, OneNote, Microsoft News, Store, Solitaire and Xbox are included. Preserve OneNote's separate secondary/document tile roles. MessagingLite's corrected ordinary/contrast white images preserve expressions, canvas and SIM indicators. Classic Messaging is skipped if absent.

## 3. Prepare Xbox and Solitaire scale indexes locally

Both packages originally supplied only 100% scale branches for these surfaces. PNG filenames alone do not register a new resource candidate. The final app-list, small/medium/wide/large tile, package and splash sets use 100/200/240/300/400% candidates for ordinary and contrast modes. Notification badge candidates are left unchanged by this density repair.

The standard-library Python helper consumes the indexed artwork and a fresh local package copy. It creates staging files without writing to the phone. Point `--makepri` to the x64 Windows SDK executable installed on your PC.

```powershell
py tools/prepare_scale_resources.py `
  --package-folder "C:\Work\XboxPackageCopy" `
  --package-name "Microsoft.XboxApp_48.54.25001.0_arm__8wekyb3d8bbwe" `
  --makepri "C:\Program Files (x86)\Windows Kits\10\bin\10.0.26100.0\x64\makepri.exe" `
  --registered-manifest "C:\Work\AppRepository\Microsoft.XboxApp_48.54.25001.0_arm__8wekyb3d8bbwe.xml" `
  --output "work\xbox-staged"
```

Repeat with the matching Solitaire package and a different empty output directory. The helper compares every original resource key and candidate, including qualifier priorities/default scores, strings and embedded XBF data, against its rebuilt PRI. It also prepares package and optional registered manifest copies with the scale union. Review `verification.json`, then use the manual's backed-up replacement procedure. Apply existing replacement PNGs from the main index too; the helper stages only newly missing scale images plus index/manifest files.

Xbox uses white artwork on **#107C10**. Its VisualElements and SplashScreen backgrounds, application background fields and pinned-tile background must agree. Signed ARGB is **-15696880 (0xFF107C10)**. Declare **Assets\GamesXboxHubSmallTile.png** in DefaultTile.Square71x71Logo, Application.Square71x71Logo and the corresponding MrtApplication.Square71x71LogoReference. Preserve namespaces and other manifest fields.

Solitaire uses the maximum native **256 px ICO** frame. Some 300/400% large-tile and splash images exceed that source's native detail. The reference phone's actual clarity was confirmed after the cache-path correction below; larger output dimensions alone do not create extra source detail.

## 4. Correct persisted image selection for existing tiles

Compare a normal app on the same phone. On the reference device, Calculator and Alarms Tile.CACHEDPROPS referenced 200% PNGs while Xbox and Solitaire still referenced 100% PNGs after higher-density assets and PRIs had been installed.

Find the two Tile rows by APPREF/AUMID in a fresh ESE working copy. Keep their existing TILEHASH and every TileView/layout relationship. On the reference build, property blocks contain a 32-bit total length, 32-bit key, UTF-16 string payload and padding. Validate that format before editing. Change complete matching blocks, update their lengths when necessary, and preserve unknown blocks byte-for-byte.

| CACHEDPROPS key | Xbox asset | Solitaire asset |
| --- | --- | --- |
| 0x010F0001 — small | Assets/GamesXboxHubSmallTile.scale-200.png | Win10/MicrosoftSolitaireSmallTile.scale-200.png |
| 0x020F0001 — medium | Assets/GamesXboxHubMedTile.scale-200.png | Win10/MicrosoftSolitaireMedTile.scale-200.png |
| 0x030F0001 — wide | Assets/GamesXboxHubWideTile.scale-200.png | Win10/MicrosoftSolitaireWideTile.scale-200.png |
| 0x040F0001 — app list | Assets/GamesXboxHubAppList.scale-200.png | Win10/MicrosoftSolitaireAppList.scale-200.png |

Resolve each physical path under the actual installed package on that phone. The 200% choice matches the reference phone's normal apps; verify another phone's scale before adapting it.

Xbox's previous small-tile record reused MedTile. Its VISUALPROPS **0x010F0001** now references the logical SmallTile resource URI, and **0x000F003A** contains #107C10. Keep the logical resource references for normal scale/contrast resolution. Do not hard-code every visual property to a PNG path. Keep the badge property **0x000F0039** and both apps' badge images unchanged.

In the reference fix, ESE readback confirmed that only the intended columns of two Tile rows changed; all **98 Tile rows and 11 TileView rows** remained. The SQLite small-tile fix changed only Xbox's Square71x71Logo and Square71x71LogoReference fields. Neither operation deleted views, cleared a cache directory, removed a component or re-registered a package.

## 5. Verify, install and roll back as a complete set

Before writing, check every live file against the newly captured backup and validate all database working copies. Close ESE cleanly. Preserve the matching active ESE logs/checkpoint and SQLite WAL/SHM as a batch when installing the prepared database files. Do not mix old active logs with a changed database or touch older rollback aliases. Preserve original permissions and link topology.

Read back every written file and verify its hash, hard-link identity and permissions. Re-read the ESE/SQLite content to verify exact target columns, retained rows/views and unchanged badge references. Rollback restores original PNGs, metadata, both database sets and their matching companion files. Remove newly added PNG names only when their original absence and expected new hashes are verified; do not remove components.

## Reference-device result

- High-contrast artwork and MessagingLite speck corrections applied.
- Independent MiracastView and PrintDialog designs applied; RingtoneApp unchanged.
- Xbox white SVG/green brand style applied across its shell artwork.
- Both Xbox and Solitaire cache paths resolved to the prepared 200% files after the scoped fix.
- User confirmed normal Xbox/Solitaire clarity after reboot and a centered Xbox small tile.
- Both apps' monochrome notification badges remained unchanged during the density/cache repair.

These are reference-device results, not a guarantee of identical resource selection on another model, build or package version.

## File Explorer file-type resource packing

Follow the [packing method](enterprise-file-icons-packing.md) using the original device DLL and matching PNG resolution. Replace only the six named type-10, language-1033 PNG payloads. Preserve the machine type, non-resource sections, resource inventory and all unrelated content. Never deploy an x86 emulator DLL to an ARM phone.

For the reference Lumia 950 XL, only Windows/System32/EnterpriseIconsAssets1440x2560.dll was present and replaced. Backup and local write/restore checks passed before writing. Readback confirmed matching file hash, unchanged identity, single hard link and security descriptor. The user confirmed correct light/dark file-icon display after reboot. No cache or database changes were needed. Other supplied resolutions remain untested on this phone.

Keep original/patched DLLs, backups and device transaction logs local. Publish only the 36 PNGs, their index and packing instructions/helper. Rollback restores the verified device original in place and checks file hash, permissions and hard links.
