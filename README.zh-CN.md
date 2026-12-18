# W10M Fluentify

**简体中文** · [English](README.md)

<p align="center"><img src="assets/screenshots/wp_ss_20261218_0001.png" width="24%" alt=""> <img src="assets/screenshots/wp_ss_20261218_0002.png" width="24%" alt=""> <img src="assets/screenshots/wp_ss_20261218_0003.png" width="24%" alt=""> <img src="assets/screenshots/wp_ss_20261218_0004.png" width="24%" alt=""></p>

Windows 10 Mobile 1709 精简与 Fluent 风格美化。

以 Lumia 950 XL 双卡版、Windows 10 Mobile 1709（10.0.15254.603）为验证环境。

> [!WARNING]
> 解锁、替换系统文件和离线编辑数据库可能导致应用无法启动、开始屏幕空白、更新失败或手机无法开机。请先备份 **MainOS、Data、磁贴数据库和个人数据**，确认能再次进入 Mass Storage，并准备好回滚路径。只有 MainOS 的备份无法恢复 Data 上的应用和布局。本项目的范围是精简与外观调整，不包含性能、续航、稳定性或安全性优化。

[手动操作指南](docs/手动操作.md) 提供盘符确认、备份、单文件替换、精简及回滚步骤。

## 准备

- 一台已经解锁、运行 Windows 10 Mobile 1709 且能进入 **Mass Storage** 的手机，以及一台 Windows 电脑。先确认能够正常返回手机系统。
- **Windows Phone Internals（WPI）** 用于兼容设备的引导加载程序解锁和进入 Mass Storage。不同型号的解锁和恢复流程有区别，请按机型阅读项目说明。 [WPI 项目](https://github.com/ReneLergner/WPinternals)
- **Interop Unlock** 提供手机系统内的扩展权限。Interop Tools 常用于查看注册表和执行支持的手机端操作。它和 WPI 提供的离线分区访问是两个层面。 [Interop Tools 项目](https://github.com/InteropTools/InteropTools)
- 本文用 **D:** 表示挂载后的 MainOS。**D:\Data** 指向手机 Data 卷。用 **Get-Volume** 核对卷标和实际盘符，手机正常运行时的路径通常以 **C:** 开头。
- 受保护目录可通过管理员会话和 **robocopy /B** 复制到电脑。写入仍被拒绝时，本机用过 PowerRun 的 TrustedInstaller 会话。只对确认过的文件提权，保留原权限，避免递归修改整个 Windows 或 WindowsApps 的所有权。 [PowerRun 作者页面](https://www.sordum.org/9416/powerrun-v1-9-run-with-highest-privileges/)
- **下面 1–4 均可选。** 每完成一类改动，正常开机验证后再继续。做下一轮数据库修改前重新复制最新版本，避免旧副本回退新的磁贴布局。

### 备份与回滚

| 目标 | 备份 | 回滚 |
|---|---|---|
| 字体 | 目标 TTF、原文件名、哈希和权限 | 离线恢复原文件 |
| 应用图标和清单 | 当前版本中将被覆盖的文件，保留相对路径 | 按同一包版本逐个还原 |
| AppX 注册库 | **D:\Data\ProgramData\Microsoft\Windows\AppRepository** 下相关数据库及同组 WAL、SHM | 离线恢复同一时点的完整文件组，并核对目标应用文件和数据 |
| 开始屏幕 | **D:\Data\Users\DefApps\AppData\Local\TileDataLayer\Database** 整目录 | 离线换回原目录，连同 ESE 日志、检查点和权限 |

SQLite 的 WAL 可能含有已提交的写入。保留完整的 TileDataLayer 目录及数据库伴随文件，每次先复制、校验，再修改副本。 [SQLite WAL 文档](https://sqlite.org/wal.html)

## 1. 精简失效或不再使用的应用（可选）

### 卸载

预装应用随手机型号、销售地区及 ROM 而异。本节仅供参考，请按本机的应用用途和依赖决定卸载哪些项目。

1. 按完整包名、AUMID 和安装位置确认目标，区分主包、资源包和共享依赖。优先用系统卸载入口或手机端包管理工具。如系统拒绝卸载，先查部署日志，再决定是否需要离线处理。 [微软 AppX 错误码](https://learn.microsoft.com/en-us/windows/win32/appxpkg/troubleshooting)
2. 若必须强制卸载，先备份应用文件、应用数据、注册库和磁贴库。针对同一个目标，在一次离线操作中核对并处理安装目录、包注册和开始屏幕引用。写回前核对注册库和磁贴库中的目标标识，确保没有遗留列表引用。
3. 在 **vedatamodel.edb** 副本中用 **Tile.APPREF** 和 **TILEHASH** 对照 **TileView.TILESINVIEWEX**。先移除目标引用并更新计数，再处理已无引用的目标记录。用 ESE 接口写入副本，重新读取核对，并运行 **esentutl /g**。开机后确认目标已从注册库和「所有应用」消失，其余应用、磁贴和分组正常。

强制卸载后，只要手头有适用于本机的安装包，且所需依赖和授权仍可用，大多数应用都可以重新安装。通过应用商店或侧载作为普通应用装回时，通常不会恢复原先的预装卸载限制，因此之后可以再用系统的卸载入口移除。若通过刷机或系统预配置恢复为预装应用，卸载限制可能随之恢复。

**Gadgets（设备中心）**值得单独留意。卸载后可能影响某些已停售、在线服务已停止的诺基亚配件在本地使用。如果还有这类配件，可以保留 Gadgets。本项目暂未适配它的图标。卸载后可尝试重新安装来找回，微软目录中仍有商店条目，手机能否下载安装取决于设备及商店服务。 [Gadgets 商店页面](https://apps.microsoft.com/detail/9wzdncrfj3df)

### 隐藏存储

保留存储的应用注册、**ms-settings-storagesense** 协议和系统 DLL。本机只移除了“所有应用”视图里指向其磁贴的那条引用，并把该磁贴的 **VIEWREFCOUNT** 相应减一。按本机 APPREF 和视图内容定位，别照搬他人设备的 GUID。

开机后同时确认“所有应用”里没有存储，以及 **设置 → 系统 → 存储** 仍能打开。还可以在「设置」里长按「存储」，将它固定到开始屏幕。存储是从 Windows Phone 8.1 继承、在 Windows 10 Mobile 的 UWP 设置界面中接入的旧组件。从设置进入时本来就可能缺少页面过渡动画，系统里其他类似的旧组件也有这种表现。如果 Shell 重建了视图，入口可能再次出现。布局异常时离线恢复整套原磁贴数据库。

## 2. 更换 Fluent 界面符号（可选）

**D:\Windows\Fonts\segmdl2.ttf** 是 Segoe MDL2 Assets。测试候选取自 Windows 11 的 Segoe Fluent Icons，调整了内部字体名称。实际检查覆盖了本机原版的全部 **1,433 个私用区码位**。只给文件改名不会改变内部字体族。 [微软 Segoe Fluent Icons 文档](https://learn.microsoft.com/zh-cn/windows/apps/design/iconography/segoe-fluent-icons-font) 原版字体可从[微软官方 Segoe Fluent Icons ZIP](https://aka.ms/SegoeFluentIcons)下载。独立下载版可能落后于 Windows 11 随附版。

先比较原字体与候选的内部名称、cmap 和字形覆盖。离线备份原 TTF 后用同名候选替换，校验内容及权限。操作中心、设置、系统按钮和应用命令栏中，使用这套字体的符号会更新为 Fluent 字形。状态栏只有实际调用这套字体的符号才会受影响。使用独立资源的组件可能保持原样。异常时换回原 TTF。

## 3. 更换 Fluent Emoji 外观（可选）

**D:\Windows\Fonts\seguiemj.ttf** 是 Segoe UI Emoji。本机原版为 **1.15**，实测候选为早期扁平风格的 **1.35**，均使用 **COLRv0/CPALv0**。对候选应读实际色表，较新 COLRv1 的完整颜色与渐变不应假定可在 Mobile 1709 上使用。 [微软 DirectWrite 彩色字体说明](https://learn.microsoft.com/en-us/windows/win32/directwrite/color-fonts) 实测文件与社区仓库中的 [seguiemj-1.35-flat.ttf](https://github.com/popemkt/segoe-ui-emoji/blob/main/seguiemj-1.35-flat.ttf) 一致。

备份和替换方式同第 2 步。本项目只以**替换外观**为目标。换字体不会给系统键盘增加 Emoji 按键，也不会升级系统对新组合序列的支持。候选本身可能有新增码位，能否显示取决于应用和系统。实测 1.35 也缺少原版的 13 个码位。 [微软字体再分发说明](https://learn.microsoft.com/en-us/typography/fonts/font-faq)

## 4. 替换系统和微软应用图标（可选）

### 先处理商店与应用更新

如果自带的 **Microsoft Store** 无法更新，或者更新后变成依赖新版 WebView、在 Windows 10 Mobile 1709 上打不开的版本，建议先备好可恢复的安装包，再卸载自带商店。通过 [Live Store 门户](https://store.live.net.co/) 获取适用于 Windows 10 Mobile 的客户端，并选择能够在本机启动的 **非 WebView 版 Microsoft Store**。Live Store 是第三方渠道，微软商店是另一个应用。建议在卸载前确认所需的兼容安装包和依赖已经备好。 [Live Store 的 Windows 10 / Mobile 客户端](https://store.live.net.co/app/580)

兼容商店安装后，可以尝试更新部分本机 UWP 应用，或安装仍提供 Mobile 兼容 UWP 包的应用。各应用的下载和更新是否可用，以本机实测为准。**不要更新 Microsoft Store 应用本身**，否则可能再次换成当前系统无法使用的 WebView 版。如果下载队列里同时出现商店和其他应用的更新，取消商店那一项，再单独处理其他应用。

### 应用列表与静态磁贴

1. **先把要美化的应用更新到该设备可用的最后兼容版本。** Microsoft Store 本身按上节保留可用的非 WebView 版。应用更新、重装和包修复可能换回原图。以注册库里的 **InstalledLocation** 为准。电脑上的注册库副本可用如下命令查询。

   > python tools/list_apps.py work/AppRepository/StateRepository-Machine.srd --contains BingNews

2. 核对清单的 **VisualElements**、**DefaultTile**，再查实际的 **scale-***、**targetsize-***、资源子包和专用子目录。索引涵盖的版本可直接使用仓库提供的 PNG，无需转换 ICO。保持原尺寸、画布、文件名和目录结构。同一应用列表、小磁贴、中号磁贴、宽磁贴可能各读一张。
3. 按当前包名和版本匹配本地 PNG。先备份将覆盖的每个文件和哈希，再仅覆盖对应资源。重读文件确认哈希，正常开机检查不同尺寸和应用启动。图标替换不会增加应用功能。不要把在用的启动画面、通知徽章和高对比度变体当作普通图标覆盖。
4. Cortana 有单独的 **custom-Cortana** 路径。建议保留原图，以维持原有动态磁贴表现。手机使用的缩放资源以实际注册记录和包内候选为准。 [微软 UWP 资源管理](https://learn.microsoft.com/en-us/windows/uwp/app-resources/resource-management-system)

### 去掉应用自己声明的磁贴底色

Word、Excel、PowerPoint 和 OneNote 保留原图标。它们的灰底来自 **#404040**，MSN资讯的原底色是 **#EB0000**。在清单中应把必填的 **VisualElements.BackgroundColor** 设为 **transparent**，保持启动画面的 **SplashScreen.BackgroundColor**。直接改已签名的清单可能影响以后的更新或重新注册。 [微软 VisualElements 清单规范](https://learn.microsoft.com/uwp/schemas/appxpackage/uapmanifestschema/element-uap-visualelements)

对现有的开始磁贴和应用列表，按以下步骤更新 **Shell 的磁贴背景记录**：

1. 备份最新的整个 TileDataLayer 数据库目录。在 **vedatamodel.edb** 副本的 **Tile** 表按 AUMID 找到目标及同机已透明的对照磁贴，例如 Edge 主应用。
2. 对比 **VISUALPROPS** 的背景属性。本机属性标识为 **0x000F003A**，由小端长度、属性标识和 UTF‑16LE 内容等字段组成。把旧颜色属性块替换为对照应用的完整 **transparent** 属性块，长度也随之更新。其他属性和 TileView 保持原样。
3. 用 ESE 接口写副本并重新读取，确认只改了目标背景字段。通过 **esentutl /g**，确认库干净关闭且无需重放日志。试装前把手机上的原目录改名保留，候选库与自己对应的文件一起使用，勿混用旧日志。
4. 先试一款。检查应用列表和开始屏幕，确认应用能启动。确认背景生效后，再按相同方法处理其余应用。更新后若底色回来，应重新核对这两处记录。

### 动态磁贴为何保留单色

电话和 **短信** 实测能显示替换后的新轮廓，但动态状态仍为白色。短信应用里有 **IconWithBadge** 通知模板。XML 没有写明白色，实测支持模板或 Shell 在渲染阶段统一着色。应用列表和重新缩放时出现的静态图可以走不同路径。普通图片模板能显示彩色，但系统电话和短信现有逻辑负责 SIM 入口、未读数和未接来电，本文不替换它们的通知模板。 [微软专用磁贴模板](https://learn.microsoft.com/en-us/windows/uwp/launch-resume/special-tile-templates-catalog)

短信图标采用**白色完整气泡、透明镂空的原版表情字符和白色 SIM 1/2 编号**，去掉阴影。电话保持系统原版图标，未纳入本项目的替换资源。

## 本地资源与只读验证

| 路径 | 用途 |
|---|---|
| assets/icon-index.json | 565 张 PNG 的目标相对路径和 SHA-256 |
| assets/icons/ | 按目标应用包和目录整理的 PNG |
| assets/local/fonts/ | 可选的自备字体候选存放位置 |
| tools/check_assets.py | 在电脑上校验 PNG 与资源索引 |
| tools/list_apps.py | 从电脑上的注册库副本只读列出包与图标信息 |

资源覆盖 Edge、天气、MSN资讯、播客、短信、人脉、照片、文件资源管理器、设置、闹钟、计算器、相机、录音机、商店、Groove 音乐、电影和电视、Continuum、邮件及日历。**本地首版按挂载手机只读复核**，565 张 PNG 和两份字体全部与手机哈希匹配，MSN资讯和四款 Office 的磁贴背景为透明，存储已从应用列表隐藏，电话的 18 个资源与原版备份一致。本轮没有向手机写入。

可直接替换的 PNG 已收录在 **assets/icons/**。本地字体、源 ICO 和设备备份可放在 Git 忽略的 **assets/local/** 或 **work/** 下。

## 来源与版权

- Windows、Segoe 字体及多数系统和应用图标来自 Microsoft。公开再分发前按具体素材查看许可。 [Microsoft 字体 FAQ](https://learn.microsoft.com/en-us/typography/fonts/font-faq)
- 多数彩色应用图标取自 HaydenReeve 整理的 Windows 11 ICO 集合，再转换适配 Lumia。集合的来源记录不等于每张图标的再分发授权。 [WindowsIcons](https://github.com/HaydenReeve/WindowsIcons)
- 少部分素材为本地重绘或合成。
- WPI、Interop Tools 和 PowerRun 归各自作者所有，从其项目页或作者渠道获取。
