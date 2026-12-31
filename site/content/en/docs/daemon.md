---
title: Daemon
nav: Daemon
description: An alternative to UI and task programs: one program for the whole plug-in.
---
# Daemon

A daemon is an alternative to [UI](ui.md) and [Task](engine.md). In most plug-ins, the UI and every task run programs of their own. In a daemon, one program handles the pages, the browser and all tasks.

This suits plug-ins whose tasks share something, such as a connection or a list of peers, and programs that are services by nature. In other cases, a task program is recommended: every task runs on its own, which is simpler to write.

| Item | Content |
|---|---|
| Declaration | `type: "daemon"` and [`runtime`](manifest.md#runtime) |
| Runtime | [`js`](js.md), [`wasm`](wasm.md), [`linux`](linux.md) |
| Available functions | All |

A daemon receives all calls that the UI and the task program receive. In addition, it receives the list of tasks that the app has recorded when it starts:

| Function that the app calls | Described in |
|---|---|
| `onAdd`, `onStart` and so on | [Task](engine.md). Each event has the additional property `task` |
| `onRequest`, `indium.on` | [UI](ui.md), [Browser](browser.md) |
| `onTasks` | [This page](#daemonontasks) |

{{summary}}

## Life cycle

A daemon only runs when it is needed. It ends after 30 seconds in which none of these conditions apply:

- a task is running;
- a page of the plug-in or a tab of the browser is open;
- a request is being handled, or the program is waiting for the user's answer.

A daemon also ends when the app goes to the background, with 2 seconds to finish its work. Subtasks continue to download, and the daemon starts again when the app returns to the foreground.

After the program has started, the app calls these functions in order:

1. [`onTasks`](#daemonontasks).
2. [`onStart`](engine.md#engineonstart), once for every task that continues.

[`onAdd`](engine.md#engineonadd) is handled by the same program, so data found while resolving a link can be kept for `onStart`.

Handlers should end quickly. Work that takes longer should continue in the background after the handler has ended.

## `daemon.onTasks()`

```ts
indium.daemon.onTasks(fn: (tasks: { task, title, state, descriptor, saved }[]) => void): void
```

{{called daemon.tasks}}

Registers the function that receives the list of tasks. It is the first function called after the start, with all tasks that the app has recorded. `task` is the id of the task.

## `task()`

```ts
indium.task(id: string): TaskScope
```

Returns the functions of one task. Functions that a task program calls directly are called through this object in a daemon, so that the app knows which task is meant. WASM and Linux do not have this function. There, `task` is passed as a parameter.

| Property | Description |
|---|---|
| `id` | The id of the task |
| `stages()`, `progress()`, `fields()`, `files()`, `state()`, `save()`, `setFileName()` | [Reports](report.md) |
| `create()` | Creates [subtasks](subtasks.md) |
| `ffmpeg()`, `ffprobe()` | [FFmpeg](media.md) |
| `web`, `prompt` | [Background pages](web.md) and [prompts](prompt.md) |
| `fs` | The [folder](files.md) of the task |
| `fetch()`, `net` | [Connections](network.md) under the firewall rules of the task |

## Firewall of a task

The user can set firewall rules for each task. A daemon serves all tasks with one program, and the app cannot tell to which task a connection belongs. The program must therefore follow the rules of the tasks itself:

- `runtime.parameters` must contain `firewall`. Otherwise the plug-in cannot be installed.
- `fetch`, `net`, `create` and `ffmpeg` of `indium.task(id)` apply the rules of that task automatically.
- `fetch` and `indium.net` used directly only apply the rules of the plug-in. They should only be used for connections that do not belong to a task.

The rules of a task are in [`start.descriptor.firewall`](types.md#taskdescriptor). The review before publishing checks whether a plug-in follows them.

## Example

This plug-in puts every link that the user adds into one folder task. The user only has to confirm once.

{{file examples/inbox/plugin.json}}

{{file examples/inbox/daemon.js}}

{{file examples/inbox/ui/index.html}}
