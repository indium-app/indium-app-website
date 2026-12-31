---
title: The first plug-in
nav: The first plug-in
description: Two files make a working plug-in that handles hello:// links and creates a text file.
---
# The first plug-in

This chapter makes a working plug-in from two files. The plug-in handles links that begin with `hello://` and creates a text file in the download folder. The chapter covers writing, installing and running it. No development tools are required.

First, create a folder named `hello` and put these two files into it. `plugin.json` is the declaration. It states the plug-in's name, the file name of its program and the links that it handles:

{{file examples/hello/plugin.json}}

`engine.js` is the program. It registers two functions. `onAdd` runs when the user pastes a link and returns the files behind it. `onStart` runs when the task starts and creates the file:

{{file examples/hello/engine.js}}

## Install

Installing a plug-in from a folder requires the full edition. It can be downloaded from the [home page](../index.html), or built from the [source code](https://github.com/HuJK/indium-download-manager) and run in the simulator.

1. In "Settings > Sources", turn on "Unsigned Plug-ins".
2. Put the `hello` folder on the device. On iPhone and iPad, put it into the Files app.
3. In "Plug-ins > Manage", tap the folder button at the top right and choose the folder.

## Run

1. Add a download and paste `hello://world`. The file name is shown as `world.txt`, which is what `onAdd` returned.
2. Tap "Download". The app calls `onStart`, and the file appears in the download folder.

After a change to the program, increase `version` and install the plug-in again. An update keeps settings and data. If the version was not increased, running programs and the declaration of `engine` remain the old ones.

The output of `indium.log()` and errors that the program did not handle are recorded in the [log](runtime.md#log) at the bottom of the plug-in's settings page.

## Downloading actual files

Most plug-ins only have to tell the app where the files are. If a plug-in has no `onStart`, the app downloads the files, including resuming, background downloads and progress. This plug-in resolves the link of an album into its photos:

{{file examples/album/plugin.json}}

{{file examples/album/engine.js}}

`network` must list every host that the plug-in connects to. See [Permissions](permissions.md) for the format.

## Further reading

- [What to write](index.md#what-to-write): the parts of a plug-in for each need.
- [`plugin.json`](manifest.md): all fields of the declaration.
- [Packaging and installing](package.md): how to give a plug-in to other users.

The app's source code contains several complete plug-ins:

| Location | Content |
|---|---|
| `App/PreinstalledPlugins/web-media` | A browser that finds videos, decides about downloads and records |
| `Samples/indium-plugin-hello` | Pages, translations and choosing a folder |
| `Samples/indium-plugin-ipfs` | A daemon written in JavaScript |
| `Samples/indium-plugin-unpack` | A WASM task written in Rust |
| `Samples/indium-plugin-linux-fetch` | A Linux daemon written in Go |
