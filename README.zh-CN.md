# W10M Fluentify

**简体中文** · [English](README.md)

|  |  |  |
| :---: | :---: | :---: |
| [![Screenshot 1](assets/screenshots/previews/wp_1.png)](assets/screenshots/wp_1.png) | [![Screenshot 2](assets/screenshots/previews/wp_2.png)](assets/screenshots/wp_2.png) | [![Screenshot 3](assets/screenshots/previews/wp_3.png)](assets/screenshots/wp_3.png) |
| [![Screenshot 4](assets/screenshots/previews/wp_4.png)](assets/screenshots/wp_4.png) | [![Screenshot 5](assets/screenshots/previews/wp_5.png)](assets/screenshots/wp_5.png) | [![Screenshot 6](assets/screenshots/previews/wp_6.png)](assets/screenshots/wp_6.png) |

Windows 10 Mobile 1709 精简与 Fluent 风格美化。

本项目仅在运行 Windows 10 Mobile 1709（10.0.15254.603）的 Lumia 950 XL 双卡版上测试过。图标适配与屏幕分辨率和系统缩放密切相关，本项目的图标资源在其他设备上仅供参考。

> [!WARNING]
> 解锁、替换系统文件和离线编辑数据库可能导致应用无法启动、开始屏幕空白、更新失败或手机无法开机。请先备份 **MainOS、Data、磁贴数据库和个人数据**，确认能再次进入 Mass Storage，并准备好回滚路径。只有 MainOS 的备份无法恢复 Data 上的应用和布局。本项目的范围是精简与外观调整，不包含性能、续航、稳定性或安全性优化。

[手动操作指南](docs/手动操作.md) 提供盘符确认、备份、单文件替换、精简及回滚步骤。

## 准备

- 一台已经解锁、运行 Windows 10 Mobile 1709 且能进入 **Mass Storage** 的手机，以及一台 Windows 电脑。先确认能够正常返回手机系统。
- **Windows Phone Internals（WPI）** 用于兼容设备的引导加载程序解锁和进入 Mass Storage。不同型号的解锁和恢复流程有区别，请按机型阅读项目说明。 [WPI 项目](https://github.com/ReneLergner/WPinternals)
- **Interop Unlock** 提供手机系统内的扩展权限。Interop Tools 常用于查看注册表和执行支持的手机端操作。它和 WPI 提供的离线分区访问是两个层面。 [Interop Tools 项目](https://github.com/InteropTools/InteropTools)
- 本文用 **D:** 表示挂载后的 MainOS。**D:\Data** 指向手机 Data 卷。用 **Get-Volume** 核对卷标和实际盘符，手机正常运行时的路径通常以 **C:** 开头。
- 受保护目录可通过管理员会话和 **robocopy /B** 复制到电脑。写入仍被拒绝时，本机用过 PowerRun 的 TrustedInstaller 会话。只对确认过的文件提权，保留原权限，避免递归修改整个 Windows 或 WindowsApps 的所有权。 [PowerRun 作者页面](https://www.sordum.org/9416/powerrun-v1-9-run-with-highest-privileges/)
- **下面 1–5 均可选。** 每类改动前先备份原文件和相关数据库。做下一轮数据库修改前重新复制最新版本，避免旧副本回退新的磁贴布局。

### 备份与回滚

| 目标 | 备份 | 回滚 |
|---|---|---|
| 字体 | 目标 TTF、原文件名、哈希和权限 | 离线恢复原文件 |
| 应用图标和清单 | 当前版本中将被覆盖的文件，保留相对路径 | 按同一包版本逐个还原 |
| AppX 注册库 | **D:\Data\ProgramData\Microsoft\Windows\AppRepository** 下相关数据库及同组 WAL、SHM | 离线恢复同一时点的完整文件组，并核对目标应用文件和数据 |
| 开始屏幕 | **D:\Data\Users\DefApps\AppData\Local\TileDataLayer\Database** 整目录 | 离线换回原目录，连同 ESE 日志、检查点和权限 |

SQLite 的 WAL 可能含有已提交的写入。保留完整的 TileDataLayer 目录及数据库伴随文件，每次先备份，再修改副本。 [SQLite WAL 文档](https://sqlite.org/wal.html)

## 1. 更换 Fluent 界面符号（可选）

**D:\Windows\Fonts\segmdl2.ttf** 是 Segoe MDL2 Assets。替换字体取自 Windows 11 的 Segoe Fluent Icons，调整了内部字体名称。只给文件改名不会改变内部字体族。 [微软 Segoe Fluent Icons 文档](https://learn.microsoft.com/zh-cn/windows/apps/design/iconography/segoe-fluent-icons-font) 原版字体可从[微软官方 Segoe Fluent Icons ZIP](https://aka.ms/SegoeFluentIcons)下载。独立下载版可能落后于 Windows 11 随附版。

离线备份原 TTF 后用同名候选替换。操作中心、设置、系统按钮和应用命令栏中，使用这套字体的符号会更新为 Fluent 字形。状态栏只有实际调用这套字体的符号才会受影响。使用独立资源的组件可能保持原样。异常时换回原 TTF。

## 2. 更换 Fluent Emoji 外观（可选）

**D:\Windows\Fonts\seguiemj.ttf** 是 Segoe UI Emoji。本机原版为 **1.15**，替换版本为早期扁平风格的 **1.35**，均使用 **COLRv0/CPALv0**。较新 COLRv1 的完整颜色与渐变在 Mobile 1709 上可能无法显示。 [微软 DirectWrite 彩色字体说明](https://learn.microsoft.com/en-us/windows/win32/directwrite/color-fonts) 字体可从社区仓库下载 [seguiemj-1.35-flat.ttf](https://github.com/popemkt/segoe-ui-emoji/blob/main/seguiemj-1.35-flat.ttf) 。

备份和替换方式同第 1 步。本项目只以**替换外观**为目标。换字体不会给系统键盘增加 Emoji 按键，也不会升级系统对新组合序列的支持。候选本身可能有新增码位，能否显示取决于应用和系统。1.35 缺少原版的 13 个码位。 [微软字体再分发说明](https://learn.microsoft.com/en-us/typography/fonts/font-faq)

仓库内的[修复版字体](assets/fonts/seguiemj-1.35-flat-ninjacat-fixed.ttf)已修复忍者猫 Emoji。

## 3. 替换系统和微软应用图标（可选）

### 先处理商店与应用更新

如果自带的 **Microsoft Store** 无法更新，或者更新后变成依赖新版 WebView、在 Windows 10 Mobile 1709 上打不开的版本，建议先备好可恢复的安装包，再卸载自带商店。通过 [Live Store 门户](https://store.live.net.co/) 获取适用于 Windows 10 Mobile 的客户端，并选择能够在本机启动的 **非 WebView 版 Microsoft Store**。Live Store 是第三方渠道，微软商店是另一个应用。建议在卸载前确认所需的兼容安装包和依赖已经备好。 [Live Store 的 Windows 10 / Mobile 客户端](https://store.live.net.co/app/580)

兼容商店安装后，可以尝试更新部分本机 UWP 应用，或安装仍提供 Mobile 兼容 UWP 包的应用。**不要更新 Microsoft Store 应用本身**，否则可能再次换成当前系统无法使用的 WebView 版。如果下载队列里同时出现商店和其他应用的更新，取消商店那一项，再单独处理其他应用。

### 替换一个应用的图标

[图标对比](docs/package-logo-comparison.md) · [最终整合方案](docs/final-installation-plan.md)

1. 按完整包名、版本和 **InstalledLocation** 定位安装目录。在改动前备份将覆盖的 PNG。若要调整底色，再备份涉及的清单和磁贴数据库。备份应保留原有相对路径。
2. 按显示位置找到对应资源。覆盖当前应用实际使用的各个显示位置。

   | 资源 | 用途和替换要点 |
   | --- | --- |
   | 包级 Logo | 在清单的 **Properties → Logo** 下查找。「设置 → 应用 → 应用和功能」及管理工具也可能显示应用入口的小图。 |
   | 应用小图和磁贴 | 按应用入口检查 **VisualElements** 和 **DefaultTile**。应用列表、开始屏幕的各尺寸磁贴和部分管理工具可能使用不同图片。同包的多个应用入口各用自己的图稿。 |
   | 启动图 | 检查 **SplashScreen**、**resources.pri** 和独立资源包，在原透明画布上分别制作各个变体。 |
   | 单色通知徽标 | 检查 **LockScreen/BadgeLogo**、资源别名、对比度变体及其与应用小图共用的硬链接。徽标使用单色图稿，应用小图使用独立的彩色图稿。 |

3. 使用索引中对应包版本和相对路径的 PNG。自行制作时，从高清原图缩小到各个目标尺寸，避免把小图放大。保留原文件名、画布尺寸和目录，分别适配 `scale-*`、`targetsize-*` 和资源子包。应用更新或重装可能恢复原图。

替换前检查硬链接。MiracastView 与 PrintDialog 使用已分离的独立图标路径，RingtoneApp 保持原样；其他适合共用的资源保留原链接。如果通知徽标与彩色应用小图共用文件，先备份整个链接组，再仅拆分需要独立图稿的路径，方法见[手动指南](docs/手动操作.md)。两张保留的 RingtoneApp Logo 见 [assets/shared-icons/](assets/shared-icons/)。

Storage 使用 DLL 中的六张图，分别对应所有应用、小磁贴和中磁贴的 on/off 状态。先备份与本机分辨率匹配的 UIXMobileAssets DLL，再按资源名称替换。项目提供 PNG 素材，其他可选资源在 **assets/optional-icons/**，实际安装的 DLL 按手动指南在本地适配。

### 系统渲染与旧式应用

电话是系统组件，本方案保留其原版应用图、磁贴和通知徽标。电话与短信的部分动态磁贴状态由系统专用模板渲染，仅替换 PNG 无法控制所有状态。短信仍使用已适配的静态 Fluent 图案，动态状态沿用系统渲染。

Transfer my Data 保留原版图标和启动底色。它使用 Windows Phone Silverlight 遗留的 WM Iconic 磁贴入口，彩色图会按单色遮罩渲染。替换 Appx 图像后，重新固定的磁贴仍调用旧式资源。改成彩色还需改变模板及注册行为，因此本方案保留原有实现。

## 4. 去掉磁贴、应用列表和启动页的底色声明（可选）

底色调整与卸载应用、隐藏应用及图标替换相互独立。调整前备份涉及的清单和数据库。

可移除应用指定的磁贴底色，避免与彩色 Fluent 图标冲突。启动页也可去掉单独的底色声明，由系统决定背景，让启动页风格统一。清单、应用注册记录及已固定磁贴记录需同步处理。Edge 在「应用和功能」中的背景还涉及 ContentProcess 和 BCHost 两个入口。Xbox Console Companion 使用 SVG 白标和 **#107C10** 绿色磁贴及启动背景。具体操作见[手动指南](docs/手动操作.md)。

## 5. 精简失效或不再使用的应用（可选）

许多 Windows 10 Mobile 应用已部分或完全失效，替换图标只改变外观，无法恢复任何已失效的功能。

### 卸载应用（可选）

预装应用随手机型号、销售地区及 ROM 而异。本节仅供参考，请按本机的应用用途和依赖决定卸载哪些项目。

1. 按完整包名、AUMID 和安装位置确认目标，区分主包、资源包和共享依赖。优先用系统卸载入口或手机端包管理工具。如系统拒绝卸载，先查部署日志，再决定是否需要离线处理。 [微软 AppX 错误码](https://learn.microsoft.com/en-us/windows/win32/appxpkg/troubleshooting)
2. 若必须强制卸载，先备份应用文件、应用数据、注册库和磁贴库。针对同一个目标，在一次离线操作中核对并处理安装目录、包注册和开始屏幕引用。写回前核对注册库和磁贴库中的目标标识，确保没有遗留列表引用。
3. 在 **vedatamodel.edb** 副本中用 **Tile.APPREF** 和 **TILEHASH** 对照 **TileView.TILESINVIEWEX**。先移除目标引用并更新计数，再处理已无引用的目标记录。用 ESE 接口写入副本，保留原数据库及其伴随文件以便回滚。

强制卸载后，只要手头有适用于本机的安装包，且所需依赖和授权仍可用，大多数应用都可以重新安装。通过应用商店或侧载作为普通应用装回时，通常不会恢复原先的预装卸载限制，因此之后可以再用系统的卸载入口移除。若通过刷机或系统预配置恢复为预装应用，卸载限制可能随之恢复。

**Gadgets（设备中心）**值得单独留意。卸载后可能影响某些已停售、在线服务已停止的诺基亚配件在本地使用。如果还有这类配件，可以保留 Gadgets。卸载后可尝试重新安装来找回，微软目录中仍有商店条目，手机能否下载安装取决于设备及商店服务。 [Gadgets 商店页面](https://apps.microsoft.com/detail/9wzdncrfj3df)

### 隐藏应用（可选）

先备份完整磁贴数据库目录。在 ESE 工作副本中按目标应用的 AUMID 或实际 APPREF 找到磁贴，确认「所有应用」对应的 TileView。移除该视图中的目标引用，并同步更新视图计数及磁贴的 VIEWREFCOUNT。保留应用注册、文件、协议及其他视图引用。

隐藏后，应用可继续通过保留的设置项、协议或其他入口打开。是否能重新固定到开始屏幕取决于应用提供的入口。

## 资源

| 路径 | 用途 |
|---|---|
| assets/icon-index.json | 主要 PNG 资源的目标相对路径和 SHA-256 |
| assets/icons/ | 按目标应用包和目录整理的 PNG |
| assets/optional-icons/、assets/shared-icons/ | 可选图标和共用通用图稿 |
| assets/optional-badges/ | 单色通知徽标及独立索引 |
| docs/package-logo-comparison.md | 开始磁贴、所有应用、应用和功能及通知徽标对比 |
| assets/local/fonts/ | 自备字体存放位置 |
| tools/check_assets.py | 检查本地 PNG 与资源索引 |
| tools/list_apps.py | 从电脑上的注册库副本只读列出包与图标信息 |

本地字体、源 ICO 和设备备份可放在 Git 忽略的 **assets/local/** 或 **work/** 下。

## 来源与版权

- Windows、Segoe 字体及多数系统和应用图标来自 Microsoft。公开再分发前按具体素材查看许可。 [Microsoft 字体 FAQ](https://learn.microsoft.com/en-us/typography/fonts/font-faq)
- 多数彩色应用图标取自 HaydenReeve 整理的 Windows 11 ICO 集合，再转换适配 Lumia。集合的来源记录不等于每张图标的再分发授权。 [WindowsIcons](https://github.com/HaydenReeve/WindowsIcons)
- 部分图标为本地重绘或合成，部分直接使用或参考了 Fluent UI System Icons。该图标集采用 MIT 许可。 [Microsoft Fluent UI System Icons](https://github.com/microsoft/fluentui-system-icons) · [MIT 许可](assets/licenses/fluentui-system-icons.txt)
- WPI、Interop Tools 和 PowerRun 归各自作者所有，从其项目页或作者渠道获取。
