---
title: Tasks
nav: Tasks
description: The rows in the download list, and what a plug-in and the app exchange about them.
---
# Tasks

A task is a row in the download list. It is one file or one folder. The app stores tasks, shows their state and handles the user's actions. The plug-in states which files a task has and, where needed, downloads them.

They exchange the following:

- **Resolving links**: the app passes the URL or file that the user provided to the plug-in, with the options that the user filled in. The plug-in returns the files behind it.
- **Downloading**: the app passes what to download and the progress saved last to the plug-in. The plug-in reports progress, files and results.
- **Subtasks**: the plug-in can have files downloaded by the engines built into the app, and receives news about these subtasks.
- **Playback**: while the user plays a file that is still downloading, the app tells the plug-in which part is being played, so that the plug-in can download this part first.
- **Creating and managing tasks**: the plug-in can ask the user to add a task, and can look up which tasks it has.

## Integration

| Runtime | Receiving calls from the app | Calling the app |
|---|---|---|
| [JS](js.md) | Register [`indium.engine.onAdd()`, `onStart()`](engine.md) and so on, and answer with the return value | Use `indium.progress()`, `indium.create()` and `indium.tasks.create()` |
| [WASM](wasm.md) | Export `engine.add`, `engine.start` and so on, and answer with the return value | Use the imported `report.*`, `subtasks.*` and `tasks.*` |
| [Linux](linux.md#format) | Receive a `call` such as `engine.start` and answer with `reply` | Send a `call` such as `report.progress` |

## Functions

| Chapter | Content |
|---|---|
| [Task](engine.md) | Functions that the app calls |
| [Creating tasks](tasks.md) | Asking the user to add a download, and managing the plug-in's own tasks |
| [Reports](report.md) | Reporting progress, files and state |
| [Subtasks](subtasks.md) | Downloading files with the built-in engines |
