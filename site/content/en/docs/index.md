---
title: Indium Plug-in Manual
nav: Architecture
description: How to write plug-ins for Indium: their parts, the functions they can use, and how to publish them.
---
# Indium Plug-in Manual

Plug-ins extend Indium. They can support new websites, handle special file formats, or add pages and a browser of their own. A plug-in is a folder. It always contains the declaration `plugin.json`, which states which links the plug-in handles and which permissions it needs. The rest are programs, pages and icons.

The programs of a plug-in run in the app's sandbox. To connect, to access files or to ask the user, they call functions that the app provides, and they can only do what was declared.

The diagram shows how a plug-in and the app relate. The violet parts belong to the plug-in, the green parts to the app. Every box and every line links to its chapter.

{{map}}

[The first plug-in](start.md) is the recommended starting point.

## How a task runs

A task is a row in the download list. After the user pastes a link, the app and the plug-in work together in this order:

1. The user pastes a link. The app compares it with the [`accepts`](manifest.md#accepts) of every plug-in and decides which plug-in handles it.
2. The app calls the plug-in's [`onAdd`](engine.md#engineonadd), which returns the files behind the link.
3. The user selects files and taps "Download". The task is created at this point.
4. The app calls the plug-in's [`onStart`](engine.md#engineonstart), and the plug-in starts to download. If the plug-in has no `onStart`, the app downloads the files.
5. While it downloads, the plug-in [reports](report.md) its progress to the app, and at the end it reports `completed`.

A task can also be created from a page of the plug-in. In that case the UI calls [`tasks.create`](tasks.md#taskscreate), and the process continues with step 3.

## What to write

A plug-in only contains the parts that it uses. This table lists common needs, the parts they require and an example for each.

| Need | Required parts | Example |
|---|---|---|
| Resolve one link into several files that the app downloads | Declaration, `onAdd` | [album](start.md#downloading-actual-files) |
| Process the files, for example join, decrypt or convert them | `onStart` in addition | [parts](engine.md#example) |
| Sign in, or press buttons on a web page | [Accounts](settings.md#accounts) and [background pages](web.md) in addition | [locker](web.md#example) |
| Provide pages | [UI](ui.md) | [bookmarks](ui.md#example) |
| Provide a browser | [Browser](browser.md), [page scripts](scripts.md) | [pictures](browser.md#example) |
| Manage all tasks with one program | [Daemon](daemon.md) | [inbox](daemon.md#example) |
| Write the plug-in in Rust or Go | Declaration, [WASM](wasm.md) | [hello-wasm](wasm.md#example) |
| Run an existing Linux program | Declaration, [Linux](linux.md) | [hello-linux](linux.md#example) |

## How the environments relate

The UI and every task run as separate programs. They cannot see each other's variables. The only thing they share is the plug-in's [data](storage.md). To pass something to a task, the UI puts it into the parameters of [`tasks.create`](tasks.md#taskscreate).

## Notation

- Signatures of functions are written in TypeScript. The names of types are only used in this manual and do not exist in programs.
- A `?` after a name means that it can be omitted.
- "Interface" below a signature is the name of the same function in [WASM and Linux](runtime.md#interface).
- A call that needs a permission throws a `TypeError` if the plug-in did not declare that permission.
