---
title: Creating tasks
nav: Creating tasks
description: Asking the user to add a download, and looking up and managing the plug-in's own tasks.
---
# Creating tasks

The UI or the daemon of a plug-in can create downloads with `indium.tasks`. The user always confirms a new task: the app opens the New Download window with everything filled in, and the user can change it, confirm it or cancel.

| Item | Content |
|---|---|
| Available in | UI, daemon |
| Permission | [`tasks`](permissions.md) |

{{summary}}

## `tasks.create()`

```ts
indium.tasks.create(options: CreateOptions): Promise<TaskHandle | null>
```

{{call tasks.create}}

Opens the New Download window with everything filled in, and creates one task after the user confirms.

**Parameter** `CreateOptions`

| Property | Type | Default | Description |
|---|---|---|---|
| `files` | [`FileSpec[]`](types.md#filespec) | | The files to download |
| `name` | `string` | | The name of the folder. For a task with one file, it is the title of the task, and the file name belongs in `name` of the file |
| `folder` | `boolean` | `true` for more than one file | Whether to create a folder |
| `engine` | `string` | chosen by the app | The [engine](types.md#engines) for the whole task. For several files, it must support [`url[]`](manifest.md#parameters) |
| `options` | `object` | | Options for the engine. For a plug-in, these are its [`newTask`](settings.md#placement) fields. The built-in engines have [their own options](types.md#options-of-the-built-in-engines) |
| `origin` | `string` | | The URL of the source page. Relative URLs are resolved against it |
| `request` | `string` | | A name for this question. [`onAnswer`](#tasksonanswer) returns it |

**Return value** The created task as a [`TaskHandle`](#taskhandle), or `null` if the user cancelled.

**Errors**

| Error | Reason |
|---|---|
| `TypeError` | There are no files; `folder` is `false` but there are several files; `engine` is `'self'` but the plug-in has no engine; a file has both `ref` and `request`; a file made by a web page is combined with other files |
| `MessageError` | The app is in the background; a reference was used before or has expired; the engine accepts one URL per task but there are several files |

**Example**

```js
const task = await indium.tasks.create({
  name: 'Album',
  files: ['https://photos.example/1.jpg', { name: '2.jpg', request: { url: 'https://photos.example/2' } }],
});
```

## `tasks.mine()`

```ts
indium.tasks.mine(): Promise<TaskSummary[]>
```

{{call tasks.mine}}

Returns all tasks of this plug-in.

## `tasks.handle()`

```ts
indium.tasks.handle(id: string): Promise<TaskHandle | null>
```

{{call tasks.handle}}

Returns a task that the daemon manages, usually after the program was started again. The result is `null` if the user has deleted the task or taken back control.

## `tasks.onAnswer()`

```ts
indium.tasks.onAnswer(fn: (request: string | null, task: TaskHandle | null) => void): void
```

{{called daemon.answer}}

Registers the function that receives late answers. If the program ends before the user has answered, `tasks.create` cannot return a result. The app then passes the answer to this function after the next start of the program. `request` is the name that was given to `create`.

## `TaskHandle`

{{call task.add task.info task.pause task.resume}}

A task that was created with `create`.

| Property | Type | Description |
|---|---|---|
| `kind`, `id` | `string` | The kind and the id of the task. `kind` is `task`, see [handle](types.md#handle) |
| `managed` | `boolean` | Whether this plug-in manages the task. This is only `true` for tasks that a daemon created, and only then are the functions below available |
| `add(files)` | `(FileSpec[]) => Promise<string[]>` | Adds files to the task without asking the user again, and returns the ids of the files. Only for folder tasks, and only with URLs, not with references |
| `info()` | `() => Promise<TaskInfo>` | Returns details of the task |
| `pause()` | `() => Promise<true>` | Pauses the task |
| `resume()` | `() => Promise<true>` | Resumes the task. The app must be in the foreground |

After the user has taken back control, deleted the task or disabled the plug-in, these functions throw an `InvalidStateError`.

```js
const folder = await indium.tasks.create({ name: 'Inbox', folder: true, engine: 'self', files });
await folder.add([{ name: '3.mp3', request: 'https://inbox.example/3.mp3' }]);
```

## `TaskSummary`

A summary of a task.

| Property | Type | Description |
|---|---|---|
| `id`, `title` | `string` | The id and the title of the task |
| `state` | [`TaskState`](#taskstate) | The state of the task |
| `received` | `number` | The number of bytes downloaded |
| `expected` | `number \| null` | The total number of bytes, or `null` if unknown |
| `engine` | `string` | The engine of the task |

## `TaskInfo`

Details of a task, with the state of each file.

| Property | Type | Description |
|---|---|---|
| `id`, `title`, `state`, `received`, `expected` | | The same as in [`TaskSummary`](#tasksummary) |
| `files` | `object[]` | `id`, `name`, `path`, `state`, `received` and `expected` of each file |

## `TaskState`

The state of a task or subtask.

| Value | Description |
|---|---|
| `queued` | Waiting in the queue |
| `downloading` | Downloading |
| `paused` | Paused |
| `needsForeground` | Waiting for the app to return to the foreground |
| `needsUser` | Waiting for the user |
| `seeding` | The download has finished, and the task is still uploading |
| `completed` | Finished |
| `failed` | Failed |
| `removed` | Deleted. Only appears in the event [`task`](ui.md#task) |
