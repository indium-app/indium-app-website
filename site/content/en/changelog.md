---
title: Changelog
description: What changed in each version of Indium.
---
# Changelog

## 0.4.2

2027-01-01 · [GitHub](https://github.com/HuJK/indium-download-manager/releases/tag/v0.4.2-alpha)

- A removed plug-in leaves nothing behind but the files it downloaded. In 0.4.0 and 0.4.1, its log, its stored data and its logins could be written back, and the plug-in continued with them after it was installed again. To clean up after a plug-in that was removed with one of these versions, install it again with 0.4.2 and remove it once more.
- Removing a plug-in closes its window and its settings page.
- Android: removing a plug-in that was not used since the app started now deletes its website data as well.

## 0.4.1

2026-12-31 · [GitHub](https://github.com/HuJK/indium-download-manager/releases/tag/v0.4.1-alpha)

- The Linux environment of plug-ins is newer. Programs that use timers no longer hang, and the end of a program is reported correctly when one of its threads ends it.
- A link that arrives while the last New Download window is closing is no longer lost.
- Fixed a case in which the folder of a removed plug-in appeared again.
- Plug-ins from the plug-in directory can be reported from their settings page.
- "About" links to the privacy policy.
- The Android package can be [built again from the source code](https://github.com/HuJK/indium-download-manager/blob/main/Android/README.md), byte for byte.

## 0.4.0

2026-12-30 · [GitHub](https://github.com/HuJK/indium-download-manager/releases/tag/v0.4.0-alpha)

- The first public version, for iPhone, iPad, Android, macOS, Windows and Linux.
