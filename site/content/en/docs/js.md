---
title: JavaScript
nav: JavaScript
description: Programs written as one JavaScript file. They register functions that the app calls, and call the app with indium.*.
---
# JavaScript

JavaScript is the simplest runtime and suits most plug-ins. A program is one file and does not have to be compiled. The app runs it with QuickJS, which supports modern JavaScript syntax. There is no DOM as in browsers, and there are no modules of Node.

| Item | Content |
|---|---|
| Programs that can be written | [UI](ui.md), [task](engine.md), [daemon](daemon.md) |
| Declaration | `env: "js"` (default) and `entry` |
| Engine | QuickJS |
| Memory limit | 64 MB |

## Communicating with the app

1. The app runs the file given in `entry` once.
2. The program registers its handlers at the top level. For functions that are not registered, the app uses its default behavior.
3. When something happens, the app calls the registered functions. They do their work with `indium.*` and the standard functions.

```js
indium.engine.onAdd(async (request) => { … });
indium.engine.onStart(async (start) => { … });
```

The app only runs one file. A program that uses npm packages must be bundled into one file first, for example with esbuild:

```sh
npx esbuild src/engine.js --bundle --format=iife --outfile=engine.js
```

[Plug-ins that need a build](publish.md#plug-ins-that-need-a-build) describes how such a file is published.

## Functions

This table shows which programs can use which functions, and the permissions they need.

| Function | UI | Task | [Daemon](daemon.md) | Permission |
|---|---|---|---|---|
| [`indium.operation`](ui.md) | ✓ | | ✓ | |
| [`indium.on`](ui.md#on) | ✓ | `settings` | ✓ | |
| [`indium.tasks`](tasks.md) | ✓ | | ✓ | `tasks` |
| [`indium.browser`](browser.md) | ✓ | | ✓ | `web` |
| [`indium.engine`](engine.md) | | ✓ | ✓ | |
| [`indium.stages`, `progress`, `fields`, `files`, `state`, `save`, `setFileName`](report.md) | | ✓ | `task(id)` | |
| [`indium.create`](subtasks.md) | | ✓ | `task(id)` | `network` |
| [`indium.ffmpeg`, `ffprobe`](media.md) | | ✓ | `task(id)` | |
| [`indium.fs`](files.md) | | ✓ | ✓ | |
| [`indium.web`](web.md) | ✓ | ✓ | ✓ | `web` |
| [`indium.prompt`](prompt.md) | ✓ | ✓ | ✓ | `web`, only for `web()` |
| [`indium.settings`](storage.md#settings) | ✓ | ✓ | ✓ | |
| [`indium.storage`](storage.md) | ✓ | ✓ | ✓ | `storage` |
| [`indium.jar`](storage.md#login) | ✓ | ✓ | ✓ | `cookies` |
| [`indium.texts`, `language`, `languages`](locales.md) | ✓ | ✓ | ✓ | |
| [`fetch`](network.md) | ✓ | ✓ | ✓ | `network` |
| [`indium.net`](network.md#netconnect) | ✓ | ✓ | ✓ | `sockets` |
| [`indium.daemon`, `indium.task`](daemon.md) | | | ✓ | |

- `task(id)` stands for the function of the same name in [`indium.task(id)`](daemon.md#task).
- In a task, `indium.on` only supports the event `settings`.

## Standard functions

Besides `indium`, programs can use these standard functions and classes:

| Area | Functions and classes |
|---|---|
| Connections | [`fetch`](network.md), `XMLHttpRequest`, `Headers`, `Request`, `Response`, `FormData`, `URL`, `URLSearchParams` |
| Data | `Blob`, `File`, `ReadableStream`, `WritableStream`, `TextEncoder`, `TextDecoder`, `atob`, `btoa`, `structuredClone` |
| Time and cancelling | `setTimeout`, `setInterval`, `queueMicrotask`, `performance`, `AbortController`, `AbortSignal` |
| Events | `Event`, `CustomEvent`, `EventTarget`, `DOMException` |
| Encryption | `crypto.getRandomValues`, `crypto.randomUUID`, [`crypto.subtle`](media.md#cryptosubtle) |

## `MessageError`

```ts
new MessageError(message: string)
```

An error for the user, whose message is shown as it is. `MessageError` is a global class and is also available as `indium.MessageError`.

```js
throw new MessageError('This album was deleted.');
```

## `log()`

```ts
indium.log(...values: any[]): void
```

{{call log.write}}

Writes to the [log](runtime.md#log) of the plug-in, like `console.log`. `console.debug`, `console.warn` and `console.error` write with the matching level.

## Limits

| Item | Limit |
|---|---|
| Memory | 64 MB |
| One handler of a task | 60 seconds, not counting the time spent waiting for [`indium.prompt`](prompt.md), [`indium.net`](network.md#netconnect) and [FFmpeg](media.md). [`onAdd`](engine.md#engineonadd) has no limit |
| `onRequest` and events of the UI | 15 minutes, including all waiting |
| Response of `fetch` | 64 MB |
| One read with `fs.readBase64` or [`PickedFile.read`](files.md#pickedfile) | 16 MB |
| Data of `host.post` | 1 MB |
| Content that a page sends | 8 MB |

## Example

[The first plug-in](start.md) is a complete plug-in in JavaScript. The same plug-in is also available for [WASM](wasm.md#example) and [Linux](linux.md#example).
