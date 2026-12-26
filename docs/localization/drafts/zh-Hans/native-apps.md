# 安装 OCF 应用

在下方选择你的平台。这些是供测试使用的预览版本。
直接下载来自 GitHub，无需加入 Google Play 测试。
[浏览所有 GitHub 发行版本](https://github.com/ocfproject-org/ocf-app/releases)，
查看更新版本和发行说明。不想安装？可以在浏览器中使用
[OCF 聆听库](../functions/)。

## Android

### 从 GitHub 直接下载

[下载已签名的 Android APK（ARM64）](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.287/ocf-preview_0.1.0-alpha.287_android_arm64.apk)
— Alpha.287，Android 7 或更高版本，ARM64。打开 APK 前请验证
[SHA-256 校验和](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.287/ocf-preview_0.1.0-alpha.287_android_arm64.apk.sha256)。
Android 可能会请求允许打开 APK 的浏览器或文件管理器安装应用。
如果已经使用 OCF Preview，请在现有版本上安装更新。
不要先卸载应用。

[下载已签名的 Android APK（x86-64）](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.287/ocf-preview_0.1.0-alpha.287_android_x64.apk)
· [x86-64 校验和](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.287/ocf-preview_0.1.0-alpha.287_android_x64.apk.sha256)。
本次更新需要手动安装一次，之后便可在应用中检查更新。

这种安装会单独添加 **OCF Preview**，与 Google Play 封闭 Alpha 测试版相互独立。
它会更新现有兼容的 Preview 安装，而不是 Play 版应用。

以上 Android Preview 包含 **Eyes Open**，即 OCF 播放音频时的可选可视化器。
使用**正在播放**中的**可视化器**按钮打开。第一次使用时会下载预设包；
之后已缓存的预设可以离线使用。

### Google Play 封闭 Alpha 测试

**Google Play 封闭 Alpha 测试。** 这是供测试人员使用的版本，而非公开正式上架版本。

1. 使用你在 Play 商店中使用的 Google 账户[加入 OCF Android Testers 群组](https://groups.google.com/g/ocf-android-testers)。
2. 使用相同账户[加入 Google Play 封闭 Alpha 测试](https://play.google.com/apps/testing/org.ocfproject.ocf)。
3. 加入后遵循 Google Play 安装链接。如果 Play 提示应用不可用，
   请确认账户和群组成员资格，并在 Play 登记访问权限后重试。

阅读 [Android 应用隐私政策](../privacy/)。
目前尚无 F-Droid 上架版本。

## Linux

[下载 Linux DEB](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.287/ocf-preview_0.1.0-alpha.287_linux_amd64.deb)
— Alpha.287，Ubuntu 或 Pop!_OS 24.04，x86-64。请检查
[SHA-256 校验和](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.287/SHA256SUMS-linux.txt)。
使用软件安装程序打开软件包，或在下载目录运行
`sudo apt install ./ocf-preview_0.1.0-alpha.287_linux_amd64.deb`。
在现有版本上安装更新，不要先卸载。
本次更新需要手动安装一次，之后便可在应用中检查更新。

以上 Linux Preview 包含可选可视化器 **Eyes Open**。
使用**正在播放**中的**可视化器**按钮打开。
不使用它也可以继续聆听。
如果选择启动视觉效果，首次使用需要联网下载预设包，之后使用离线缓存。
某些原始 MilkDrop 预设含快速闪光。

## Windows

[下载未签名的 Windows EXE 安装程序](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.287/ocf-preview_0.1.0-alpha.287_windows-x64-setup.exe)
· [安装程序校验和](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.287/ocf-preview_0.1.0-alpha.287_windows-x64-setup.exe.sha256)。
Alpha.287，Windows 11，x64。此安装程序为当前 Windows 用户安装应用。
Windows 可能显示未知发行者警告；请手动安装本次更新。

[下载 Windows 便携版 ZIP](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.287/ocf-preview_0.1.0-alpha.287_windows-x64.zip)
— Alpha.287，Windows 11，x64。请检查
[SHA-256 校验和](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.287/SHA256SUMS-windows.txt)。
将整个 ZIP 解压到新文件夹，然后从此文件夹打开 `ocf_preview.exe`。
保留旧版本和应用数据，直到确认更新正常。
Windows 下载不包含 Eyes Open。目前尚无 Microsoft Store 上架版本。

## macOS

目前没有公开的 macOS 安装程序。macOS 版本正在开发中；
尚无签名并经过公证的下载版本，也未在 Mac App Store 上架。
请[查看 GitHub 发行版本](https://github.com/ocfproject-org/ocf-app/releases)获取未来的软件包。

## iPhone 和 iPad

[下载未签名的 iPhone 和 iPad IPA](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.246/ocf-v0.1.0-alpha.246-iphone-arm64-personal-signing.ipa)
— Alpha.246，iOS 或 iPadOS 15 或更高版本，ARM64。
此预览版适用于熟悉使用自己的 Apple 开发身份签名并单独使用安装工具的用户。
将此 IPA 导入已配置的个人签名工具，例如
[SideStore](https://docs.sidestore.io/docs/installation)。
请验证 [SHA-256 校验和](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.246/ocf-v0.1.0-alpha.246-iphone-arm64-personal-signing.ipa.sha256)。

如果使用免费 Apple 账户搭配 SideStore，请在七天签名期到期前刷新应用签名。
SideStore 计入最多三个活跃侧载应用的限制。

这是播放预览版本。本地音频导入、录音和可视化器不可用。
无法在 Safari 中一键安装。这是设备构建版本而非模拟器软件包，
也未通过 TestFlight 或 App Store 提供。尚未验证在实际 Apple 设备上的安装。

**更新现有的 iPhone 或 iPad 版本：** 使用相同的 Apple 账户、签名工具和应用身份。
iPhone 或 iPad 上没有便携式 OCF 备份。
如果签名工具无法直接更新现有应用，请停止操作，而不要先卸载。

## 更新时保留数据

在 Android、Linux 和 Windows 上，更改发行渠道或签名身份之前，
请在**设置 → 应用备份与恢复**中备份录音、会话和设置。
保留备份和现有版本，直到打开新版本并检查数据。不要先卸载。

## 源代码与贡献

[浏览 OCF 应用源代码](https://github.com/ocfproject-org/ocf-app)，
或[参与项目](../get-involved/#source-code)，查看源码仓库、报告问题或贡献内容。
