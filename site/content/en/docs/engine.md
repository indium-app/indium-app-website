---
title: Task
nav: Task
description: The program that resolves links and downloads. Every task runs its own copy.
---
# Task

The task program is the part of a plug-in that downloads. It has two jobs. Before a task exists, it resolves the link or file that the user provides and returns the files behind it. After the task was created, it downloads, and reports progress and results.

The app calls the task program, not the other way round. The program registers handlers with `indium.engine`, and the app calls them when the user adds a link, starts a task, changes its options or stops it. News from subtasks, background pages and the position of playback arrive in the same way. Only the functions that are needed have to be registered.

| Item | Content |
|---|---|
| Declaration | [`engine`](manifest.md#engine) |
| Runtime | [`js`](js.md), [`wasm`](wasm.md) |
| Available functions | [Reports](report.md), [subtasks](subtasks.md), [prompts](prompt.md), [background pages](web.md), [data](storage.md), [network](network.md), [files](files.md), [acceleration](media.md) |

A [daemon](daemon.md) uses the same functions. The difference is that each event has one more property, `task`, with the id of the task.

{{summary}}

These rules apply to all handlers:

- If a handler throws an error, the task fails. The message of a [`MessageError`](js.md#messageerror) is shown to the user as it is. `onPage` and `onStop` are exceptions: their errors are only written to the log.
- The app calls the next handler after the previous one has ended, except for `onPage`. For this reason, `onStart` must not wait for a subtask to finish.
- A handler can take up to 60 seconds. Time spent waiting for the user or for FFmpeg does not count. `onAdd` has no limit.

## Life cycle

`onAdd` runs before the task is created. It has an environment of its own that ends after the answer, so variables are not kept for `onStart`.

After the task was created, each task has its own environment:

1. The app starts the environment, runs `entry` and calls `onStart`.
2. When there is news, the app calls the other handlers.
3. The environment ends when the program reports `completed`, `failed` or `needsLogin`, or when the user pauses or deletes the task.

**The environment can end at any time and start again from step 1 later**, for example when the app goes to the background. Programs should therefore observe these points:

- Save progress at any time with [`indium.save()`](report.md#save). It is available in `start.saved` at the next start.
- Download large files with [subtasks](subtasks.md). They continue while the app is in the background.
- Subtasks that had finished before the start only appear in `start.children`. They do not trigger `onChild` again.

## `engine.onAdd()`

```ts
indium.engine.onAdd(fn: (request: AddRequest, options: object) => Answer): void
```

{{called engine.add}}

Registers the function that resolves a link or file. It decides whether to accept it and returns the files behind it. The app calls it for one line at a time when the user pastes a link that [matches the declaration](manifest.md#accepts), chooses a file that [matches the declaration](manifest.md#parameters), or chooses this plug-in in the New Download window.

**Parameters**

| Name | Type | Description |
|---|---|---|
| `request` | [`AddRequest`](#addrequest) | The URL or file that the user provided |
| `options` | `object` | The values of the [`newTask`](settings.md#placement) fields |

**Return value** `Answer`

| Value | Result |
|---|---|
| `null` | Not accepted. The app asks the next plug-in that matches |
| `true` | Accepted. `request` itself is downloaded. The result is the same if `onAdd` is not registered |
| `{ name?, files }` | `files` is a list of [files](types.md#filespec) from which the user can select. If the list has one file and neither `name` nor `path` is given, the task is that file. Otherwise a folder called `name` is created |
| [`indium.needsLogin()`](storage.md#needslogin) | Opens the sign-in window and calls the function again after the login |
| [`indium.needsSettings()`](storage.md#needssettings) | Opens the settings page of the plug-in |

**Errors**

| Error | Result |
|---|---|
| [`MessageError`](js.md#messageerror) | The message is shown to the user as it is. No other plug-in is asked |
| Any other error | The app asks the next plug-in that matches equally well. If all of them fail, the first error is shown |

**Notes**

- The function can connect to the network, [open pages](web.md) and [ask the user](prompt.md). The task does not exist yet, so [`indium.fs`](files.md), [reports](report.md) and [`indium.create`](subtasks.md) are not available.
- The program ends when the user closes the New Download window.
- A returned file without a `request` uses the `request` that was passed in.
- Data for `onStart` can be put into `request` and `labels` of a file. It is returned unchanged in [`descriptor.requests`](types.md#taskdescriptor).
- The proxy, the fingerprint and skipping the certificate check, as chosen by the user, are applied to `fetch` and to the returned files automatically.

**Example**

```js
indium.engine.onAdd(async (request, options) => {
  const album = await (await fetch(request.url + '.json')).json();
  return {
    name: album.title,
    files: album.photos.map((photo) => ({ name: photo.name, request: { url: photo[options.size ?? 'large'], headers: { Referer: request.url } } })),
  };
});
```

## `engine.onStart()`

```ts
indium.engine.onStart(fn: (start: StartEvent) => void): void
```

{{called engine.start}}

Registers the function that starts the download. The app calls it when the task starts or continues, or when the environment starts again. If it is not registered, the app creates a [subtask](subtasks.md) for each file that the user selected and combines their progress and results.

**Parameter** `StartEvent`

| Property | Type | Description |
|---|---|---|
| `task` | `string` | The id of the task |
| `descriptor` | [`TaskDescriptor`](types.md#taskdescriptor) | What to download |
| `files` | `{ name, path, size }[]` | The location of each file. The user may have changed the names, so these are the ones to use |
| `kind` | `'file' \| 'folder' \| 'unknown'` | The [form of the result](report.md#files) |
| `name` | `string \| null` | The name that the user gave the task |
| `saved` | `any` | What `indium.save()` saved last, or `null` |
| `children` | [`Subtask[]`](subtasks.md#subtask) | The subtasks that exist |
| `pages` | [`Page[]`](web.md#page) | The pages that are open. A transferred tab that cannot be restored is still listed, with the reason in [`gone`](types.md#handle) |
| `priority` | [`WantedFile[]`](#wantedfile) | The files that are being played or are needed first |
| `file` | [`PickedFile`](files.md#pickedfile)` \| null` | The file that the user chose |
| `again` | `string[]` | The files that the user wants to download again. They should be downloaded even if `saved` records them as finished |
| `idle` | `boolean` | If `true`, the task is not running, and the program was only started for the [`onUpdate`](#engineonupdate) that follows. The task only becomes active when the program reports another state |
| `choose` | `boolean` | If `true`, the user created the task before the list of files was available and wants to select files. The program should call [`indium.prompt.files()`](prompt.md#promptfiles) when it has the list |

**Example**

```js
indium.engine.onStart(async ({ descriptor, files, children }) => {
  const [child] = children;
  if (!child) await indium.create({ files: [{ name: files[0].name, request: descriptor.requests[0] }] });
  if (child?.state === 'completed') await finish(child);
  if (child?.state === 'failed') indium.state({ failed: child.error });
});
```

## `engine.onUpdate()`

```ts
indium.engine.onUpdate(fn: (update: Update) => void): void
```

{{called engine.update}}

Registers the function that handles actions of the user. The app calls it when the user changes the options or the files of the task. An `Update` contains exactly one of these:

| Value | Description |
|---|---|
| `{ options }` | The user changed values of [`taskOptions`](settings.md#placement) |
| `{ action }` | The user pressed a field of the kind `action`. The value is the `name` of the field |
| `{ descriptor }` | The content of the task changed |
| `{ leftOut: string[] }` | The user left out these files |
| `{ renamed: { from, to } }` | The user renamed a file |
| `{ again: string[] }` | The user wants to download these files again. The old files are already deleted |

- Files are given as locations in the task's folder. The last three need a declaration in [`handles`](manifest.md#handles).
- If the task is not running, changed values appear in `start.descriptor` at the next start, and files to download again appear in `start.again`.
- If the task has fields with [`always`](settings.md#field), an action of the user starts the program even if the task is not running. The app first calls `onStart` with `idle` set to `true` and then this function. If the task has only one file, the task's folder is empty in this case.

## `engine.onChild()`

```ts
indium.engine.onChild(fn: (event: { type: string; child: Subtask }) => void): void
```

{{called engine.child}}

Registers the function that handles news from [subtasks](subtasks.md).

| `type` | Description |
|---|---|
| `progress` | The progress changed |
| `finished` | The download has finished, and the file is in the task's folder |
| `failed` | The download failed. The reason is in `child.error` |
| `state` | Another change of the state, for example [a login is needed](subtasks.md#expired-login) |

## `engine.onPage()`

```ts
indium.engine.onPage(fn: (event: PageEvent) => void): void
```

{{called engine.page}}

Registers the function that handles news from the [background pages](web.md) of the task. [`PageEvent`](web.md#pageevent) describes the content of the event.

## `engine.onPriority()`

```ts
indium.engine.onPriority(fn: (event: { files: WantedFile[] }) => void): void
```

{{called engine.priority}}

Registers the function that adjusts the order of the download. The app calls it when the user plays a file of the task or wants some of the files first.

- Priority only affects the order, not the result. The program should download the listed parts first and the rest afterwards. It must not report that it has completed before everything is there.
- Every call contains the whole list. Files that are not listed are no longer urgent. An empty list means that nothing is being played.
- If this function is not registered, the files are downloaded in their original order.
- For files that subtasks download, the app handles the priority if their location and name match those of the task's files.

## `engine.onStop()`

```ts
indium.engine.onStop(fn: (stop: StopEvent) => void): void
```

{{called engine.stop}}

Registers a function that runs before the program stops. It has 5 seconds to finish its work, or 2 seconds if the program stops because the app goes to the background.

| Property | Type | Description |
|---|---|---|
| `reason` | `'pause' \| 'background' \| 'cancel'` | The reason. `cancel` means that the task was deleted |
| `deleteFiles` | `boolean` | Whether the user wants the files deleted as well. Only present for `cancel` |
| `descriptor`, `saved` | | The same as in [`onStart`](#engineonstart). Only present for `cancel` |

- Reports have no effect in this function, including `indium.save()`.
- When the app goes to the background while subtasks are still downloading, this function is not called.
- With the declaration [`handles: ["remove"]`](manifest.md#handles), the function is also called when a task that is not running is deleted. It then has 30 seconds. This is meant for deleting content that is stored elsewhere.

## `AddRequest`

An `AddRequest` is the URL or the file that the user provided. It contains exactly one of them.

| Property | Type | Description |
|---|---|---|
| `url` | `string` | The URL |
| `method`, `headers`, `body`, `proxy`, `fingerprint`, `skipVerify` | | The same as in [`RequestSpec`](types.md#requestspec). Only items listed in [`parameters`](manifest.md#parameters) are present |
| `file` | [`PickedFile`](files.md#pickedfile) | The file that the user chose. With it, there is no `url` and no other part of a request |
| `name` | `string?` | The file name given by a web page or a plug-in, or the name of the chosen file |
| `size` | `number?` | The size of the file in bytes |

## `WantedFile`

A `WantedFile` describes how urgent a file is and which part of it is needed next.

| Property | Type | Description |
|---|---|---|
| `path` | `string` | The location of the file in the task's folder |
| `rank` | `number` | The priority: `1` is being played, `2` is played next, `3` is wanted first by the user |
| `ranges` | `[number, number][]` | The ranges of bytes that are needed next, without the end position, the more urgent ones first. They may include parts that are already there and may go beyond the end of the file |
| `times` | `[number, number][]` | The same ranges in seconds, in the time of the video. Use this for files of unknown size |

```js
[{ path: 'a.mp4', rank: 1, ranges: [[3000000, 7194304]], times: [] },
 { path: 'b.mp4', rank: 2, ranges: [[0, 4194304]], times: [] }]
```

## Example

This plug-in downloads a file that was cut into several parts and joins them at the end.

{{file examples/parts/plugin.json}}

{{file examples/parts/engine.js}}
