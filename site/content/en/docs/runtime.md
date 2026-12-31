---
title: Runtime
nav: Runtime
description: The environment that runs the programs of a plug-in. JavaScript, WASM and Linux have the same interface and only differ in how it is called.
---
# Runtime

A runtime is the environment that runs the programs of a plug-in. The app has three of them. What they exchange with the app is the same. They differ in the form of the calls, in speed and in what they are suited for.

| | [JavaScript](js.md) | [WASM](wasm.md) | [Linux](linux.md) |
|---|---|---|---|
| Programs that can be written | UI, task, daemon | Task, daemon | Daemon |
| Suited for | Most plug-ins | Heavy computation, or existing libraries in Rust or Go | Running existing Linux programs |
| Speed | Interpreted | Interpreted, with faster computation than JavaScript | Emulates a CPU, the slowest |
| Memory limit | 64 MB | 1 GB | Shared with the app |

Without special requirements, JavaScript is recommended.

## Start

The app starts programs according to the declaration. This table shows the steps for each runtime and how the program and the app communicate afterwards:

| Runtime | Declaration | Steps of the app | Communication afterwards |
|---|---|---|---|
| [JS](js.md#communicating-with-the-app) | `entry` is a JavaScript file | Runs the file once. The program registers functions at the top level | The app calls the registered functions, the program calls `indium.*` |
| [WASM](wasm.md#communicating-with-the-app) | `entry` is a component | Loads the component | The app calls the exported functions, the program calls the imported ones |
| [Linux](linux.md#communicating-with-the-app) | `image`, `overlay`, `init`, `port` | Starts the container, runs `init` and connects to the port on which the program listens | One JSON object per line on a vsock connection. Both sides can call each other |

The life cycles of the [UI](ui.md#life-cycle), the [task](engine.md#life-cycle) and the [daemon](daemon.md#life-cycle) describe when programs start and end.

## Integration of each part

| Part | JS | WASM | Linux |
|---|---|---|---|
| [Screen](screen.md#integration) | `onRequest`, `indium.browser` | `daemon.request`, `browser.*` | JSON |
| [Tasks](task.md#integration) | `onStart`, `indium.progress` | `engine.start`, `report.*` | JSON |
| [Prompts](prompt.md#integration) | `indium.prompt` | `prompt.*` | JSON |
| [Data](storage.md#integration) | `indium.settings`, `storage`, `jar` | `context`, `storage`, `jar` | `/indium/settings`, JSON |
| [Network](network.md#integration) | `fetch`, `indium.net` | `http.fetch`, WASI | The system's sockets, `http.fetch` |
| [Files](files.md#integration) | `indium.fs` | WASI | Ordinary files |
| [Acceleration](media.md#integration) | `indium.ffmpeg`, `crypto.subtle` | `media`, `crypto` | V4L2, instructions of the CPU, `media` |
| [Log](#log) | `indium.log()` | stdout, stderr, `log.write` | stdout, stderr, `log.write` |

## Interface

All functions are defined in [`Wasm/wit/indium.wit`](https://github.com/HuJK/indium-download-manager/blob/main/Wasm/wit/indium.wit). This manual describes them in their JavaScript form. "Interface" below a signature is the name of the function in that file.

`report.setFileName`, for example, is written like this in each runtime:

| Runtime | Form |
|---|---|
| JS | `indium.setFileName(name)` |
| Rust | `report::set_file_name(&task, name)` |
| Go (WASM) | `indium_plugin_report.SetFileName(task, name)` |
| Linux | `{ "type": "call", "method": "report.setFileName", "params": { "task": …, "name": … } }` |

In runtimes other than JavaScript, all functions that concern a task need `task`. For `web` and `prompt`, it can be omitted if they do not belong to a task, for example in `engine.add`.

## API version

```ts
indium.apiVersion: string
```

{{call context.apiVersion}}

The version of the API that the app provides, `1.0.0` at present. As long as the version of the app is 0.x, the API version does not change. Later, changes of functions, events or `plugin.json` increase it by these rules:

| Number | Increased when |
|---|---|
| First number | There is an incompatible change |
| Second number | Something was added |
| Third number | Something was corrected |

A plug-in declares the versions that it supports in `apiVersion` of `plugin.json`:

| `apiVersion` | Supported versions |
|---|---|
| `"1.2.0"` | 1.x from 1.2.0 on. The default is `"1.0.0"` |
| `{ "min": "1.2.0", "max": "2.0.0" }` | 1.x from 1.2.0 on, and all of 2.x. Programs can check the current version with `indium.apiVersion` |

If the API version of the app is not in this range, the plug-in cannot be installed. If it is already installed, it stops running, but its settings and data are kept. It works again after an update to a version that fits.

A plug-in cannot be published with a version above the current API version. After the first number has increased, test the plug-in before raising `max`. Plug-ins in a [compatible format](compat.md) do not need this declaration.

## Functions the app calls

This table lists all functions that the app calls. Each name links to its description.

{{called}}

A task program only has to provide the functions of `engine`. A daemon needs both groups.

`engine.start` can run until the task has finished. The app still calls the other functions during this time. It can also end earlier, and the program then waits for the next event. Compared with JavaScript, its parameter has the additional property `folder`, the location of the task's folder.

## Functions the program calls

This table lists all functions that a program can call.

{{calls}}

`tasks`, `task`, `browser` and `tab` are only available to daemons.

## Log

Every plug-in has a log at the bottom of its settings page. It keeps the last 300 entries. Each entry has a time, a source, a level and a text.

| Source | Content |
|---|---|
| Plug-in | The output of `log.write`, `console`, stdout and stderr. The levels are `debug`, `info`, `warn` and `error` |
| App | Errors that the program did not handle, and the reasons why a program ended unexpectedly. There is an additional level `fatal` |

`fatal` means that the whole app ended unexpectedly while it ran this plug-in. The entry contains the call stack of that moment. At the next start, the app disables the plug-in and informs the user, who can enable it again. Reports of such problems should include this entry.

## Differences from JS

The data that WASM and Linux exchange differs from JavaScript in these points:

| Item | Form in WASM and Linux |
|---|---|
| Return value of `engine.add` | `"no"`, `"asIs"`, `{ "files": { "name", "files" } }`, `{ "needsLogin": { "account", "message" } }`, `{ "needsSettings": "…" }` |
| `report.state` | `"running"`, `"elsewhere"`, `"seeding"`, `"completed"`, `{ "failed": "…" }`, `{ "needsUser": "…" }`, `{ "needsLogin": { "account", "message" } }` |
| `reason` of `engine.stop` | `"pause"`, `"background"`, `{ "cancel": { "deleteFiles", "descriptor", "saved" } }` |
| Files | URLs must be inside `request`, and `origin` is a `request` as well. [References](types.md#references) belong in `ref` |
| Events | The kind is the outer name, for example `{ "message": { "data": … } }` |
| `prompt.web` | Returns `{ "page": … }`, or an earlier answer as `{ "answer": … }`. `prompt.end` closes the website when the program is done, and `prompt.closed` waits until the user closes it |
| `media` | To receive the progress, obtain an `id` with `start` and call `next` repeatedly until it returns nothing |
| `files.info` | Without `task`, it refers to the plug-in's own folder |
| `files.mount`, `files.unmount` | Only available in WASM. Linux uses [`mount`](linux.md#mounting) |
| Return value of `daemon.browser` | `false` means that the event is not handled, as if no handler were registered in JavaScript. For `openApp`, it states whether the page may be left |

## JSON

Linux exchanges data as JSON. The types of WIT correspond to JSON as follows:

| WIT | JSON |
|---|---|
| Names | Converted to camelCase: `set-file-name` becomes `setFileName` |
| `record` | An object. An `option` without a value is left out |
| `variant` | The name as text, or `{ "name": content }` if it has content |
| `list<tuple<string, T>>` | An object |
| `list<u8>` | base64 text |
| `any` | The value itself |

An error is `{ name, message }`, and `name` is the name of the error in JavaScript. The message of a `MessageError` is shown to the user as it is.

## Handles and native objects

The operations of [handles](types.md#handle) are available in every runtime. Each runtime also provides forms that are more usual there. Both have the same effect:

| Handle | JS | WASM | Linux |
|---|---|---|---|
| `page`, `tab`, `task`, `subtask` | Objects with methods, for example `page.navigate(url)` | Functions, for example `page::navigate(id, …)` | JSON |
| `file` | The [`File`](https://developer.mozilla.org/docs/Web/API/File) object of browsers | | |
| Mounting `file` and `folder` | [`indium.fs.mount(handle)`](files.md#fsmount) | [`files.mount(id)`](wasm.md#files) | [`mount -t indium`](linux.md#mounting) |

After mounting, programs use ordinary file functions. What is written through the handle and through the mount is visible on both sides immediately. Files are read-only. Whether a folder can be written depends on what the user allowed.

The errors of both ways correspond like this:

| Error of the operation | Error after mounting |
|---|---|
| `NotFoundError` | `ENOENT` |
| `NotAllowedError` (read-only) | `EROFS`, in WASM `not-permitted` |
| `TypeError` ([a name that the disk does not support](files.md#file-names)) | `EINVAL`, `EILSEQ`, `ENAMETOOLONG`, in WASM `invalid` |
| `InvalidStateError` | `ENXIO`, `ENOENT`, `EIO` |
