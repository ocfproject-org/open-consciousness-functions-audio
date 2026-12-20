# Install OCF apps

Choose your platform below. These are preview builds for testing. Direct downloads come from GitHub and don’t require joining the Google Play test. [Browse all GitHub releases](https://github.com/ocfproject-org/ocf-app/releases) for newer builds and release notes. Want no install? Use the [OCF listening library](../functions/) in your browser.

## Android

### Download directly from GitHub

[Download the signed Android APK](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.236/ocf-preview_0.1.0-alpha.236_android_arm64.apk) — Alpha.236, Android 7 or later, ARM64. Check the [SHA-256 checksum](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.236/SHA256SUMS-android.txt) and [Android install instructions](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.236/INSTALL-android.txt), then open the APK. Android may ask you to allow installs from the app you used to open it.

This installs **OCF Preview** separately from the Google Play Closed Alpha. It updates a compatible existing Preview install, not the Play app.

The Android Preview above includes **Eyes Open**, an optional visualizer for audio playing in OCF. Open it with the **Visualizer** button in **Now Playing**. The first use downloads the preset pack; after that, the cached presets work offline.

### Closed Alpha on Google Play

**Closed Alpha on Google Play.** This is a tester release, not a public production listing.

1. [Join the OCF Android Testers group](https://groups.google.com/g/ocf-android-testers) with the Google account you use in the Play Store.
2. With that same account, [opt into the Closed Alpha on Google Play](https://play.google.com/apps/testing/org.ocfproject.ocf).
3. Follow Google Play's install link after opting in. If Play says the app isn't available, confirm the account and group membership, then try again after Play has registered access.

Read the [Android app privacy policy](../privacy/). An F-Droid listing is not available yet.

## Linux

[Download the Linux DEB](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.236/ocf-preview_0.1.0-alpha.236_linux_amd64.deb) — Alpha.236, Ubuntu or Pop!_OS 24.04, x86-64. Check the [SHA-256 checksum](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.236/SHA256SUMS-linux.txt). Open the package using your software installer, or run `sudo apt install ./ocf-preview_0.1.0-alpha.236_linux_amd64.deb` from the download folder. Install the update over your existing copy; don’t uninstall it first.

The Linux Preview above includes **Eyes Open**, an optional visualizer. Open it with the **Visualizer** button in **Now Playing**. You can keep listening without it. If you choose to start visuals, first use needs an internet connection to download the preset pack; later opens use the offline cache. Some Original MilkDrop presets flash rapidly.

## Windows

[Download the Windows portable ZIP](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.236/ocf-preview_0.1.0-alpha.236_windows-x64.zip) — Alpha.236, Windows 11, x64. Check the [SHA-256 checksum](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.236/SHA256SUMS-windows.txt). Extract the entire ZIP to a new folder, then open `ocf_preview.exe` from that folder. Keep the old copy and your app data until you’ve checked the update. The Windows download does not include Eyes Open. There’s no Microsoft Store listing yet.

## macOS

No public macOS installer yet. macOS builds are in development; a signed and notarized download and a Mac App Store listing are not available. [Check GitHub releases](https://github.com/ocfproject-org/ocf-app/releases) for future packages.

## iPhone and iPad

[Download the iPhone and iPad IPA](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.236/ocf-preview_0.1.0-alpha.236_iphoneos_arm64_personal-signing.ipa) — Alpha.236, iOS or iPadOS 15 or later, ARM64. This preview is for people comfortable signing with their own Apple development identity and using separate install tools. Read the [personal-signing and install instructions](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.236/INSTALL-iphone.txt) and check the [SHA-256 checksum](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.236/SHA256SUMS-ios.txt).

If you use SideStore with a free Apple account, refresh the app before its seven-day signing period expires. SideStore counts toward the limit of three active sideloaded apps.

This is a playback preview. Local audio import, recording, and the Visualizer are not available. There’s no one-tap install in Safari. This is a device build, not a Simulator package, and it isn’t offered through TestFlight or the App Store. Installation on a physical Apple device hasn’t been verified.

**Updating an existing iPhone or iPad copy:** Use the same Apple account, signing tool, and app identity. There’s no portable OCF backup on iPhone or iPad. If your signing tool can’t update the existing app in place, stop rather than uninstalling it.

## Keep your data when updating

On Android, Linux, and Windows, back up your recordings, sessions, and settings in **Settings → App backup and restore** before changing channels or signing identities. Keep the backup and your existing copy until you’ve opened the new copy and checked your data. Don’t uninstall first.

## Source code and contributions

[Browse the OCF app source](https://github.com/ocfproject-org/ocf-app) or [get involved](../get-involved/#source-code) to see the source repositories, report an issue, or contribute.
