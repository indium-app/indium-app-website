---
title: Shared types
nav: Shared types
description: Types and concepts that several functions use, such as files, requests, the content of a task, engines, handles, references and tabs.
---
# Shared types

This page describes types and concepts that appear in several chapters. Links on other pages lead directly to the matching item.

{{summary}}

## `FileSpec`

A `FileSpec` describes a file to download. It is used in the return value of [`onAdd`](engine.md#engineonadd), in [`tasks.create`](tasks.md#taskscreate) and in [`indium.create`](subtasks.md#create).

The simplest form is a URL. To specify more, use an object with these properties:

| Property | Type | Description |
|---|---|---|
| `request` | `string \| RequestSpec` | A URL or a [request](#requestspec). The property can also be called `url` |
| `ref` | `string` | A [reference](#references), instead of `request` |
| `webview` | [`Tab`](browser.md#tab) | A [tab](#tabs) to transfer, instead of `request`. Only possible in `tasks.create` |
| `name` | `string?` | The file name. Without it, the URL or the server decides |
| `path` | `string?` | The subfolder for the file |
| `size` | `number?` | The size in bytes |
| `labels` | `object?` | Data of the plug-in. The values must be strings. They are returned in [`descriptor.requests`](#taskdescriptor) |

```js
{ name: '01.jpg', path: 'Chapter 1', size: 73400320, request: { url: 'https://cdn.example/1.jpg', headers: { Referer: 'https://photos.example/' } } }
```

## `RequestSpec`

A `RequestSpec` describes an HTTP request.

| Property | Type | Description |
|---|---|---|
| `url` | `string` | The URL. In `onAdd`, relative URLs are resolved against the one that the user pasted |
| `method` | `string?` | The HTTP method |
| `headers` | `object?` | The headers |
| `body` | `string?` | The content |
| `cookies` | `'jar'?` | Uses the plug-in's [login](storage.md#login) |
| `proxy` | `string?` | The proxy: `http://`, `https://`, `socks4a://` or `socks5h://`, with the user name and password in the URL. `none` means no proxy. With SOCKS, the proxy looks up the domain |
| `fingerprint` | `string?` | Imitates how a browser connects: `chrome`, `safari`, `firefox` or `edge` |
| `skipVerify` | `boolean?` | Whether to skip the certificate check |

## `TaskDescriptor`

A `TaskDescriptor` describes what a task downloads. It is provided by [`start.descriptor`](engine.md#engineonstart).

| Property | Type | Description |
|---|---|---|
| `requests` | [`RequestSpec[]`](#requestspec) | The request of each file in the order of [`start.files`](engine.md#engineonstart), with the `labels` of the file |
| `input` | `string?` | The link that the user pasted, or the name of the chosen file |
| `name` | `string?` | A suggested name |
| `options` | `object` | The values of the [`newTask` and `taskOptions`](settings.md#placement) fields |
| `settings` | `object` | The plug-in's settings at the time the task was created |
| `firewall` | [`FirewallRules[]`](permissions.md#firewall)`?` | The firewall rules of the task. If there are several sets, all of them must allow a connection |

## Engines

An engine is the part that actually downloads. The app has several built-in engines. The task program of a plug-in is an engine as well.

| Engine | What it downloads | While the app is in the background |
|---|---|---|
| `auto` | The app chooses. The engine with the most precise [`accepts`](manifest.md#accepts) comes first. Among equals, the app prefers one that can download in the background | |
| `builtin/http` | Ordinary files. A task can have several | Continues |
| `builtin/hls` | `.m3u8` and `.mpd` streams, saved as MP4 | Continues |
| `builtin/libcurl` | Requests with `proxy`, `fingerprint` or `skipVerify`. A task can have several files | |
| `builtin/libtorrent`, `builtin/ed2k` | BitTorrent and ed2k. An ed2k task can have several files. Only in the full edition | |
| `builtin/webmse` | Videos that a web page plays with MSE. It only accepts the `ref` of the events [`fullscreen`](browser.md#fullscreen) and [`mediaSource`](browser.md#mediasource). `engine` does not have to be given | |
| `self` | The plug-in's own [task program](engine.md) | |
| The id of a plug-in | The task program of that plug-in. This needs the permission [`engines`](permissions.md), and logins are not passed on | |

### Options of the built-in engines

Options of the built-in engines are given in `options` of [`tasks.create`](tasks.md#taskscreate) or [`indium.create`](subtasks.md#create). Engines that are not listed here have no options.

`builtin/webmse`:

| Option | Type | Default | Description |
|---|---|---|---|
| `from` | `number \| string` | automatic | The start time in seconds or as text like `'1:02:03'`. By default, videos of up to two hours start at the beginning, and longer ones start 10 minutes before the current position |
| `to` | `number \| string` | end of the video | The end time |
| `next` | `number \| string` | `4` | The number of seconds to wait for continuous recording. If the page plays another video within this time after the first has ended, that video is downloaded as well. `0` does not wait, and `-1` or `'inf'` waits without limit |

The range only applies to videos of one minute or more and not to advertisements. If the website cannot provide the start position, recording begins at the earliest position that it can provide. For a live stream, setting `from` to `0` records from the earliest position available.

`builtin/hls`:

| Option | Type | Default | Description |
|---|---|---|---|
| `height` | `number` | highest | The greatest height of the picture, for example `720`. If all versions are higher, the lowest one is used |

`builtin/libtorrent`:

| Option | Type | Default | Description |
|---|---|---|---|
| `downloadLimit`, `uploadLimit` | `number` | `0` | The speed limits for downloading and uploading in KB/s. `0` means no limit |
| `sequential` | `boolean` | `false` | Whether to download in order |
| `seeding` | `'default' \| 'on' \| 'off'` | `'default'`, for subtasks `'off'` | Whether to seed after the download has finished. `'default'` follows the user's settings |
| `trackers` | `string` | | Additional trackers, separated by spaces, commas or line breaks, up to 50 |

## handle

Some things are held by the app, such as pages, tabs and files that the user chose. A program receives a handle that represents them and operates them with the functions of the handle. The content of handles and the possible operations are the same in every runtime.

```ts
{ kind: string, id: string, … }
```

| `kind` | Operations | Provided by |
|---|---|---|
| `page` | `navigate`, `state`, `back`, `forward`, `reload`, `stop`, `evaluate`, `addScript`, `record`, `close` | [`indium.web`](web.md), [`start.pages`](engine.md#engineonstart) |
| `tab` | `navigate`, `state`, `back`, `forward`, `reload`, `stop`, `evaluate`, `activate`, `requests`, `close` | [`indium.browser`](browser.md) |
| `file` | `read`, `save` | [Files that the user chose](files.md#pickedfile) |
| `folder` | `info`, `list`, `read`, `write`, `make`, `move`, `remove` | [`prompt.folder()`](prompt.md#promptfolder) |
| `task` | `add`, `info`, `pause`, `resume` | [`tasks.create()`](tasks.md#taskscreate), [`tasks.handle()`](tasks.md#taskshandle) |
| `subtask` | `pause`, `resume`, `remove` | [`indium.create()`](subtasks.md#create), [`start.children`](engine.md#engineonstart) |

In the interface, an operation is called `<kind>.<operation>`, and its first parameter is the `id` of the handle:

```json
{ "type": "call", "id": 4, "method": "file.read", "params": { "id": "f_1a2b3c4d", "offset": 0, "length": 65536 } }
```

- An `id` is only valid in the program that is running. After a restart, the handle must be obtained again in the same way.
- If the thing no longer exists, for example because a page was closed, the user took back access or a drive is not connected, operations throw an `InvalidStateError`.
- If the app cannot restore a `page` or `file` of a task, `start` still provides a handle of the same kind with its other properties unchanged, and `gone` states the reason. Otherwise `gone` is `null`.
- A [reference](types.md#references) `ref` is not a handle. It has no operations and can only be passed back to the app, once, to download.

Each runtime can also convert a handle into an object that is usual there, see [Runtime](runtime.md#handles-and-native-objects).

## References

When the browser or a background page finds something to download, the program receives a reference, `ref`. It represents the request of the page itself, including cookies and the referrer. The program cannot see the content of the request, but it can pass the reference back to the app to download.

| Source | Valid |
|---|---|
| The events [`download`](browser.md#download), [`fullscreen`](browser.md#fullscreen) and [`mediaSource`](browser.md#mediasource) | Once, before the handler ends. For `download`, within 5 seconds |
| The event [`sniff`](browser.md#sniff), and [`Tab.requests()`](browser.md#tab) | Until the tab is closed |
| [`PageEvent`](web.md#pageevent) | Once, before the handler ends |

Files that a web page makes itself, such as `blob:` and the response to a form, are only available as references, and each needs a task of its own.

## Tabs

The UI can transfer a [tab](browser.md#tab) of the browser to the plug-in's own task, so that the task continues with a page that the user has already opened:

```js
await indium.tasks.create({ name: tab.title, files: [{ webview: tab }], engine: 'self' });
```

- After the transfer, the tab belongs to the task. No copy is made. The user no longer sees the tab, and it closes when the task ends. While the task is waiting in the queue, the tab stays in the browser.
- When the transfer is complete, the UI receives the event [`tabTransferred`](browser.md#tabtransferred). It can still use `evaluate` and `navigate`, but not `close` and `activate`, and it cannot transfer the tab again.
- The task receives the tab in [`start.pages`](engine.md#engineonstart), with `given` set to `true`. The tab is kept while the task is paused. If the app was restarted, or the user closed the tab while the task was waiting, `gone` states the reason, and the page must be opened again:

```js
indium.engine.onStart(async ({ pages: [page] }) => {
  if (page.gone) page = await indium.web.open(page.url);
  …
});
```

- [`parameters`](manifest.md#parameters) of the task must contain `webview`.
