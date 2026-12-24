# Enterprise file-icon packing

The package-file and enterprise-certificate symbols are PNG payloads in `Windows/System32/EnterpriseIconsAssets<resolution>.dll`. This repository distributes only the replacement PNGs and this packing method/helper. Obtain the original DLL from your own device; original and rebuilt DLLs remain local.

## Resources

[The PNG index](../assets/enterprise-file-icons/index.json) records SHA-256 hashes for 36 PNGs, six per resolution. Replace only these named **RT_RCDATA (10), language 1033** entries:

- `XAPFILEICON_LARGE`, `XAPFILEICON_MEDIUM`, `XAPFILEICON_SMALL`: package artwork.
- `AETXFILEICON_LARGE`, `AETXFILEICON_MEDIUM`, `AETXFILEICON_SMALL`: lock/certificate artwork.

| DLL resolution | Large / medium / small canvas |
| --- | --- |
| 480x800, 540x960 | 112 / 43 / 21 px square |
| 720x1280, 1440x2560 | 168 / 65 / 31 px square |
| 768x1280, 1080x1920 | 179 / 69 / 33 px square |

The supplied PNGs are already sized and padded. Do not resize them again or substitute another resolution.

## Build locally

1. Identify the DLL actually installed on the phone. Save its original bytes, SHA-256, file identity, all hard-link paths and security descriptor before writing. Keep the untouched backup separate from the working copy.
2. Copy that original DLL to a local work directory. **An x86 emulator DLL is not a substitute for the phone's ARM DLL.**
3. On Windows, install Python dependencies `pefile` and `Pillow`, then run the offline helper from the repository root:

```powershell
py -m pip install pefile Pillow
py tools/pack_enterprise_icons.py `
  --original "C:\Work\original\EnterpriseIconsAssets1440x2560.dll" `
  --resolution 1440x2560 `
  --output "C:\Work\packed\EnterpriseIconsAssets1440x2560.dll"
```

The helper calls `BeginUpdateResourceW`, `UpdateResourceW` and `EndUpdateResourceW` on a temporary local copy with existing resources retained, then recalculates the PE checksum. It checks all six PNG hashes and canvases, resource names/types/languages, unchanged unrelated resource bytes, unchanged non-resource sections and the original ARMNT machine type. It creates a new output and never installs it. The helper refuses Python optimization (`-O`) so assertion-based verification remains enabled.

A resource editor can perform the same operation: replace the six payloads while preserving resource keys and all other resources, rebuild `.rsrc`, update PE section/resource sizes and checksum, then apply the same verification. Do not copy the resource section from an emulator DLL over the phone original.

## Install and roll back

After verifying the local output and original backup, follow the manual's mounted-device write procedure with the necessary privileges. Recheck the live original hash immediately before writing. Write the existing file in place so its file identity, permissions and hard-link group remain intact; do not delete the original or change its ownership. Read the complete file back and compare its hash to the prepared output, then check identity, links and security descriptor. Restore the verified backup if a transaction fails.

Reboot and test file icons in both light and dark themes. No cache clearing, registry/database edits, application removal or component hiding was needed for the reference fix. Rollback restores the entire original device DLL and verifies its original hash, permissions and link group.

## Reference-device verification

On Lumia 950 XL / Windows 10 Mobile 1709 (10.0.15254.603), only the existing `EnterpriseIconsAssets1440x2560.dll` was written. All six embedded PNGs matched the supplied pack exactly. The ARM machine type, non-resource sections, file identity, single hard link and security descriptor were preserved; readback and a local write/restore exercise passed. The owner confirmed normal File Explorer file-icon display in both themes after reboot. The other five resolution sets are supplied artwork, not additional phone-tested DLLs.
