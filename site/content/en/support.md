---
title: Support
description: Common questions about Indium, and how to report a problem.
---
# Support

This page answers common questions about Indium and explains how to report a problem.

## Common questions

### How to install a plug-in

In "Plug-ins", tap "Manage", search for the name of the plug-in and tap "Install". Plug-ins can also be installed from the web pages [Plug-in List (SE)](se.html) and [Plug-in Store (Extra)](extra.html) with the download icon beside each plug-in.

To browse all plug-ins in the app, turn on "Show Uninstalled Plug-ins" in Settings.

### Where downloaded files are

On iPhone and iPad, the files are in the Files app under On My iPhone (or On My iPad) > Indium (or Indium SE). Each new download can go into a folder in there.

### Downloads stop after leaving the app

Ordinary files continue to download in the background. These downloads need the app to stay open:

- downloads by engines that some plug-ins bring;
- files that a program in a web page creates;
- downloads with a proxy, a browser fingerprint or without a certificate check;
- BitTorrent and ed2k.

On iOS 26 and later, the app asks the system for permission to continue in the background. If the system agrees, these downloads do not stop either.

A waiting task shows "Paused · Needs the App Open" and continues automatically when the app is open again. If Indium is swiped away in the app switcher, iOS also stops its background downloads.

### Some folders are gray when choosing a folder

A gray folder belongs to a task. Deleting that task together with its files deletes the whole folder, so other files cannot be saved there.

### A plug-in shows "Sign-in Needed"

Tap "Sign In" on the task or in the plug-in's settings. The app opens the sign-in page of the website. The task continues automatically after the login.

### A plug-in shows "Delisted" or "Version revoked"

The plug-in directory has withdrawn this plug-in. The reason is shown beside it. It is also possible that the source of the plug-in was deleted. In the full edition, adding it again in "Settings > Sources" restores the plug-in. Installed plug-ins can still be used, and the user decides whether to keep them. If a corrected version is available, an update is recommended.

### Indium SE does not download torrents and ed2k

BitTorrent and ed2k are only part of the full edition. The FAQ on the [home page](index.html) explains how the two editions differ.

### How to restore purchases in Indium SE

In Settings, tap "Simultaneous Downloads" and choose an option with a lock. The window that opens contains "Restore Purchases".

## Reporting a problem

| What the problem is about | Where to report it |
|---|---|
| The app itself | [The app on GitHub](https://github.com/HuJK/indium-download-manager/issues) |
| A plug-in | "Source" beside the plug-in in the plug-in directory leads to the author's repository |
| A plug-in that does something it should not do | [The plug-in directory on GitHub](https://github.com/indium-app/indium-app-website/issues) |

A report should contain the version of the app ("Settings > About"), the version of the system and the steps that reproduce the problem. The log of a plug-in is at the bottom of its settings page.
Everything on GitHub is public. Remove passwords, keys and private links before posting.
