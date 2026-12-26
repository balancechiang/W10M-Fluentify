# 去掉 Groove 音乐侧栏的 Spotify 推广入口

[English](groove-sidebar-spotify.md) · [手动指南](手动操作.md#隐藏-groove-音乐侧栏的-spotify-推广入口可选)

最终父容器补丁已在 Lumia 950 XL 真机重启后验证：**推广入口消失、没有残留空位、播放正常**。仅适用于 `Microsoft.ZuneMusic_10.18052.11112.0_arm__8wekyb3d8bbwe` 的下述已知 PRI 文件。

## 提供的补丁

- [补丁生成工具](../tools/prepare_groove_sidebar.py)：只需 Python 3 标准库；只生成电脑本地文件，不写手机。
- [补丁配方](../assets/patches/groove-sidebar-spotify.json)：记录严格的新旧哈希和少量等长字节替换，不包含完整 PRI。
- 支持原始版、第一版无效补丁及最终版。即使包版本一致，PRI 哈希未知也拒绝处理；没有强制跳过检查的选项。

| 状态 | SHA256 |
| --- | --- |
| 实验前原始版 | `29bb13c7b8acdcb386834dfcc1a0af0fa0f59cda4e3a811765042ecd107e1bdc` |
| 第一版无效补丁 | `d0514920f395e625fb31d9b0492f01483250cc906494dfffd1af23711a2e10e8` |
| 最终父容器补丁 | `88e905e392e55acf2ca38a89fc9f1517f599d37cf7030fceed83583767d4e190` |

补丁折叠 `Files/PrimaryPivots.xbf` 中仅包含 `SecondaryPivotButton` 的第 8 行匿名父 Grid，并设置 `IsHitTestVisible=False`。按钮本身保持原属性及命令连接。PRI/XBF 长度和偏移保持不变；参考批次已重新解析并确认其他资源、限定符及嵌入内容完全一致。工具复现同一份已验证字节，不重新编译整个资源索引。

## 1. 识别手机并备份

从项目根目录运行 PowerShell，手机处于 Mass Storage。确认盘符及卷身份与自己的手机一致。拒绝访问时使用管理员或 TrustedInstaller 权限，不要修改整个目录的所有权。以下命令直到第 3 步才会写手机。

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

## 2. 生成最终补丁和完整原版回滚文件

下面只生成本地文件。工具可直接把第一版无效补丁更新到最终版，也能从最终版还原实验前完整原始 PRI。另保留 before.pri 即时备份。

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

如果报告 `already_in_requested_state: true`，表示已是最终版，不必再次写入手机。哈希未知时停止，核对当前版本或已有修改；不要跳过检查、套用固定偏移或覆盖其他设备的完整 PRI。

## 3. 原位写入并核对

沿用上面的变量和备份目录，重新核对卷、文件内容及元数据，再写入现有文件。不要删除、改名或用新文件身份取代目标。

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

重启后检查侧栏推广条、残留空位、播放和普通导航。此项不修改 EXE/DLL、字体、迁移命令、音乐库或数据库。将原备份、候选、stock.pri、元数据与验证报告保留在电脑。

## 4. 回滚到实验前原版

重新挂载同一台手机。新开 PowerShell 时先重新定义第 1 步的 Get-PriMetadata 函数；不要重新执行备份创建流程。下面会询问已有电脑备份目录，重新设置路径和哈希。使用 **stock.pri** 恢复；如果 before.pri 是第一版无效补丁，不要将其当成最终回滚目标。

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

补丁工具的正向、逆向路径已用实际归档 PRI 验证。命令示例说明手动原位写入流程，不会自动提权，不清缓存、不修改注册记录、不处理其他包。完整原始/修改 PRI 和真机备份不上传仓库。
