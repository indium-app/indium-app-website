---
title: Reports
nav: Reports
description: Reporting the progress, files and state of a task to the app, and saving what is needed to continue later.
---
# Reports

The app does not work out by itself how far a plug-in's download is. The progress, the files and the state that a task shows all come from reports of the program. A program also uses these functions to save its progress, so that an interrupted task can continue.

| Item | Content |
|---|---|
| Available in | Task. A daemon uses the functions of the same name in [`indium.task(id)`](daemon.md#task) |

All of these functions are synchronous and return nothing.

{{summary}}

## `stages()`

```ts
indium.stages(stages: { id: string; title: string; weight?: number }[]): void
```

{{call report.stages}}

Divides the task into stages, for example downloading and then converting. The app shows the name and the progress of the current stage. Places with a single progress bar, such as Live Activities, use `weight` to calculate the overall progress.

- Without this call, the task has one stage.
- It can be called again at any time to replace the stages.
- `weight` is the share of a stage compared with the others. The default is `1`.

```js
indium.stages([{ id: 'download', title: 'Downloading', weight: 80 }, { id: 'convert', title: 'Converting', weight: 20 }]);
indium.progress({ stage: 'convert', fraction: 0.3 });  // 30% of this stage, 86% overall
```

## `progress()`

```ts
indium.progress(progress: Progress): void
```

{{call report.progress}}

Reports the progress. If the task has stages, this is the progress of one of them.

| Property | Type | Description |
|---|---|---|
| `stage` | `string` | The `id` of the stage. The default is the current stage |
| `received` | `number` | The number of bytes received |
| `expected` | `number` | The total number of bytes |
| `fraction` | `number` | The progress from 0 to 1, for work that is not measured in bytes |
| `rate`, `uploadRate` | `number` | The speeds of downloading and uploading in bytes per second |
| `phase` | `string` | A text that describes the current work |
| `info` | `object` | The values of the [`taskInfo`](settings.md#placement) fields. Every call must contain all of them |

```js
indium.progress({ received: 1200, expected: 5000, phase: 'Part 3', info: { peers: 3 } });
```

## `fields()`

```ts
indium.fields(fields: { [name: string]: { value?: any; enabled?: boolean; shown?: boolean; title?: string } }): void
```

{{call report.fields}}

Changes the state of [`taskOptions`](settings.md#placement) fields on the details page of the task: their value, whether they can be used, whether they are shown, and their title. Fields and properties that are not listed stay the same.

```js
indium.fields({ finish: { shown: true, title: 'Stop here and save' } });
```

## `files()`

```ts
indium.files(files: FileReport[]): void
```

{{call report.files}}

Reports which files the task has. Every call must contain the whole list.

| Property | Type | Description |
|---|---|---|
| `path` | `string` | The location of the file in the task's folder. It must match the name on the disk |
| `size` | `number` | The size of the file, only if it is certain |
| `received` | `number` | The number of bytes received |
| `ready` | `number \| [number, number][]` | The part that can already be read: a length from the beginning, or several ranges `[start, end]`. With it, the user can play the file while it downloads |
| `film` | [`Film`](#film) | Information about a video that is played by time |
| `origin` | `string \| `[`RequestSpec`](types.md#requestspec) | Where parts that are not downloaded yet can be read. With it, the user can play the file while it downloads |

[`start.kind`](engine.md#engineonstart) decides which files are kept when the task has finished:

| `kind` | What is kept |
|---|---|
| `file` | The one file that was reported |
| `folder` | The whole folder |
| `unknown` | One reported file results in a file, several in a folder. Files that were not reported are deleted |

```js
indium.files([{ path: 'a.mp4', size: 9000000, received: 3000000, ready: [[0, 2000000], [8000000, 9000000]] }]);
```

## `state()`

```ts
indium.state(state: State): void
```

{{call report.state}}

Changes the state of the task.

| Value | Description |
|---|---|
| `'running'` | The task is running |
| `'elsewhere'` | The task is running, and the work continues elsewhere, for example on a server, while the app is not in the foreground |
| `'completed'` | The task has finished. `files` must be reported before |
| `'seeding'` | The download has finished, and the task is still uploading. After the app was restarted or returned to the foreground, [`onStart`](engine.md#engineonstart) is called again and the state stays the same. When the user stops the upload, the program receives `pause` through [`onStop`](engine.md#engineonstop), and the task is finished |
| `{ failed: string }` | The task failed. The value is the reason |
| `{ needsUser: string }` | The task waits until the user continues it. The value is an explanation. To ask the user something, use [`indium.prompt`](prompt.md) instead |
| `{ needsLogin: string \| true, message?: string }` | The login has expired. The task continues automatically after the user has signed in again. The value is the id of the [account](settings.md#accounts), and `true` stands for the first one |

The program ends after it has reported `completed`, `failed` or `needsLogin`.

## `save()`

```ts
indium.save(value: any): void
```

{{call report.save}}

Saves what is needed to continue the download. It is available in `start.saved` at the next start. The value must be convertible to JSON.

## `setFileName()`

```ts
indium.setFileName(name: string): void
```

{{call report.setFileName}}

Sets the name of the task. It has no effect if the user has already given it a name (`start.name` is not `null`). It can be called until the task has finished, but only once for a folder.

## `Film`

Information about a video that is played by time. It is for videos that keep growing or are not downloaded in order. Times are in seconds. The file must be a fragmented MP4 (fMP4), and `size` must not be given.

| Property | Type | Description |
|---|---|---|
| `from`, `to` | `number` | The range of time that is available |
| `live` | `boolean` | Whether it is a live stream |
| `lost` | `[number, number][]` | The parts that will never be available. The player does not wait for them, but it does wait for other parts that are missing |

```js
indium.files([{ path: 'a.mp4', ready: 52000000, film: { from: 0, to: 6000, live: false, lost: [[750, 756]] } }]);
```
