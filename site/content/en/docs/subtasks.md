---
title: Subtasks
nav: Subtasks
description: The engines built into the app download files into the task's folder. The user is not asked, and nothing is added to the download list.
---
# Subtasks

A subtask is a download that a plug-in's task passes to an engine built into the app. The file is downloaded into the folder of the task. The user is not asked, and the download list does not show another task for it.

Large files should be downloaded with subtasks and not with `fetch`. Subtasks can be resumed, and they continue while the app is in the background.

| Item | Content |
|---|---|
| Available in | Task. A daemon uses `create` of [`indium.task(id)`](daemon.md#task) |
| Permission | [`network`](permissions.md) |

{{summary}}

## `create()`

```ts
indium.create(options: SubtaskOptions): Promise<Subtask>
```

{{call subtasks.create}}

Creates a subtask. News about it is sent to [`onChild`](engine.md#engineonchild).

**Parameter** `SubtaskOptions`

| Property | Type | Default | Description |
|---|---|---|---|
| `files` | [`FileSpec[]`](types.md#filespec) | | The files to download. Without `name`, the file name comes from the server. URLs must be complete |
| `engine` | `string` | `builtin/http`; with `proxy`, `fingerprint` or `skipVerify`, `builtin/libcurl` | The engine: `builtin/*`, or `auto` to let the app choose |
| `options` | `object` | | [Options for the engine](types.md#options-of-the-built-in-engines) |
| `firewall` | [`FirewallRules`](permissions.md#firewall) | | Additional firewall rules. They can only be stricter than those of the plug-in |

**Errors** A `TypeError` is thrown in these cases: the engine is not a built-in one; there are no files; a reference was used before; a file made by a web page is combined with other files; a subtask is created inside a subtask.

**Notes**

- Subtasks are paused and deleted together with their task.
- A file only appears in the task's folder after it has finished downloading. It replaces a file of the same name.
- The number of files that a task downloads at the same time is limited. The user can change the limit in the settings; the default is 16. Files above the limit wait in a queue with the `state` `queued`. Files that the user is playing come first.

```js
await indium.create({
  files: [{ name: 'video.mp4', request: { url: descriptor.requests[0].url } }],
  engine: 'builtin/hls',
});
```

## Expired login

When a subtask whose request uses `cookies: 'jar'` receives status 401 or 403, the app treats this as an expired login and not as a failure. It proceeds in this order:

1. `needsLogin` of the subtask becomes `true`. Subtasks that are downloading continue, and those that have not started wait.
2. The task shows "Sign-in Needed".
3. After the user has signed in, the subtasks that stopped are downloaded again with the new login. A subtask only becomes `failed` if it receives 401 or 403 again after the login.

The app handles all of this, and the program does not have to do anything. A subtask without `cookies: 'jar'` becomes `failed` when it receives 401 or 403.

## `Subtask`

{{call subtask.pause subtask.resume subtask.remove}}

A subtask. The properties of the object show the state at the time it was returned.

| Property | Type | Description |
|---|---|---|
| `kind`, `id`, `engine` | `string` | The kind, the identifier and the engine. `kind` is `subtask`, see [handle](types.md#handle) |
| `state` | [`TaskState`](tasks.md#taskstate) | The state of the subtask |
| `received` | `number` | The number of bytes downloaded |
| `expected` | `number` | The total number of bytes, only if known |
| `files` | `{ path, size, received }[]` | The locations, sizes and progress of the files in the task's folder |
| `error` | `string` | The reason of a failure, only after a failure |
| `needsLogin` | `boolean` | Whether it is [waiting for the user to sign in](#expired-login) |
| `pause()`, `resume()`, `remove()` | `() => Promise<void>` | Pauses, resumes or deletes the subtask |

The object that `create()` returns only has `kind`, `id`, `engine` and the functions. The other properties are in the objects from [`onChild`](engine.md#engineonchild) and [`start.children`](engine.md#engineonstart).
