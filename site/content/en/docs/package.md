---
title: Packaging and installing
nav: Packaging and installing
description: The content of a plug-in's folder, how to install it for testing, and how to pack it into one file.
---
# Packaging and installing

A plug-in is a folder, and during development this folder can be installed directly. For other users, a plug-in is usually packed into one file and published through a plug-in directory.

These files can be in the folder. Only `plugin.json` is required:

```
my-plugin/
  plugin.json          the required declaration
  engine.js            engine.entry
  ui.js                operation.entry
  ui/index.html        pages[].entry
  count.js             scripts[].file
  icon.png             icon
  locales/en.json      translation
  plugin.wasm          entry for WASM
  overlay.zip          overlay for Linux
```

All paths in `plugin.json` begin at this folder. Source code and files of development tools can be in the folder as well. For publishing, [`include`](publish.md#plug-ins-that-need-a-build) selects the files that belong to the plug-in.

## Files for each runtime

| Runtime | Build | File in the folder |
|---|---|---|
| [JavaScript](js.md) | Not needed. With npm packages, the program must be [bundled into one file](js.md#communicating-with-the-app) first | `.js` |
| [WASM](wasm.md) | With `cargo build` or `componentize-go` | One `.wasm` file |
| [Linux](linux.md) | Compiled for `linux/arm64` | An `overlay.zip` with the program |

## Installing for a test

During development, a plug-in can be installed from its folder. [The first plug-in](start.md#install) describes the steps.

For frequent changes, a computer can run a [plug-in directory for development](https://github.com/HuJK/indium-download-manager/tree/main/Samples/dev-server). The app then gets the new version with an update.

- Every change needs a higher `version`.
- A plug-in with the same `id` counts as an update and keeps its settings and data.
- The log of the plug-in is at the bottom of its settings page.

## Packing into one file

```sh
market-tool pack ./my-plugin my-plugin.tar
```

Folders with the same content always result in exactly the same file. Publishing does this step automatically, so it is not necessary to pack a plug-in by hand. [Preparing the first publication](publish.md#preparing-the-first-publication) describes how to install `market-tool`.

## Checks before publishing

- Declare only the permissions that are used. If the hosts can be listed, `network` should not contain `*`.
- Provide an `icon`, a `summary` and at least one [translation](locales.md).
- A daemon must [follow the firewall of its tasks](daemon.md#firewall-of-a-task).

After that, the plug-in can be published as described in the [publishing guide](publish.md).
