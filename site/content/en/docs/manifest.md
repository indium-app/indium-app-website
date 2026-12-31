---
title: plugin.json
nav: `plugin.json`
description: The declaration of a plug-in, at the top level of its folder.
---
# `plugin.json`

`plugin.json` is the declaration of a plug-in. From this file alone the app knows what the plug-in is called, when to call it, which pages to show and what it may do. The app does not have to run the plug-in's programs for that.

The declaration covers these areas:

- [Links the plug-in handles](#accepts) and [what a task accepts](#parameters): the app calls the plug-in when the user pastes a matching link.
- [Pages and a browser](#operation): the app shows them.
- [Setting fields and websites that need a login](settings.md): the app creates the forms and the sign-in window.
- [Permissions](permissions.md): they decide which functions the programs can use.
- [File names of the programs](#type): the app [starts](runtime.md#start) the programs accordingly.

```json
{
  "id": "photos",
  "name": "Photo Albums",
  "version": "1.0.0",
  "apiVersion": "1.0.0",
  "type": "task",
  "operation": {
    "entry": "ui.js",
    "pages": [ { "id": "main", "title": "Albums", "entry": "ui/index.html" } ],
    "permissions": { "tasks": true }
  },
  "engine": {
    "entry": "engine.js",
    "accepts": { "urls": ["*://photos.example/album/*"] },
    "permissions": { "network": ["photos.example"] }
  },
  "settings": [ { "name": "quality", "title": "Quality", "type": "string" } ]
}
```

Programs are declared in three sections: `operation` is the UI, `engine` is the task, and `runtime` is the daemon. A plug-in only contains the sections that it uses.

The app ignores fields that it does not know. A plug-in cannot be installed if a field has the wrong type.

## Fields

These are the fields at the top level.

| Field | Type | Description |
|---|---|---|
| `id` | `string` | Required. The identifier of the plug-in: 1–64 lowercase letters, digits, `.`, `_` or `-`, beginning with a letter or digit. It cannot change after the plug-in was published |
| `name` | `string` | Required. The name of the plug-in |
| `version` | `string` | Required. The version of the plug-in: numbers separated by dots, for example `1.2.0` |
| `apiVersion` | `string`, `{ "min", "max" }` | The [API versions](runtime.md#api-version) that the plug-in supports. The default is `"1.0.0"` |
| `type` | `string` | The [type](#type) of the plug-in: `task` (default), `daemon` or `script` |
| `operation` | [`Operation`](#operation) | The declaration of the UI |
| `engine` | [`Engine`](#engine) | The declaration of the task |
| `runtime` | [`Runtime`](#runtime) | The declaration of the daemon |
| `settings`, `taskOptions`, `taskInfo` | [`Field[]`](settings.md#field) | [Fields of the settings and of tasks](settings.md) |
| `accounts` | [`Account[]`](settings.md#accounts) | Websites that need a login |
| `author`, `summary`, `description` | `string` | The author, a summary of one line, and the detailed description in the plug-in directory |
| `homepage` | `string` | The website of the plug-in, an https address |
| `icon` | `string` | The icon of the plug-in, given as a file name in the folder. The picture should be square, in PNG, JPEG, GIF, WebP or ICO format. It is shown at 40×40 points, so it is only sharp with sides of 120 pixels or more. Icons over 256 KB do not appear in the plug-in directory |
| `minAppVersion` | `string` | The lowest app version that the plug-in needs. The plug-in directory checks it |
| `language`, `defaultLanguage` | `string` | The language of the declaration and the default language, see [Translations](locales.md) |
| `compat` | `string` | A [compatible format](compat.md): `gopeed@2` or `userscript@1` |

## `type`

The type decides which sections a plug-in has and which runtimes it can use.

| Value | Sections | Available runtimes |
|---|---|---|
| `task` | `operation` and `engine`; one of them is enough | `js` for the UI, `js` or `wasm` for the task |
| `daemon` | `runtime` | `js`, `wasm` or `linux` |
| `script` | `operation.scripts`. Such a plug-in is [attached to the browsers of other plug-ins](scripts.md#attached-scripts) | Runs in web pages |

## `accepts`

`accepts` states which links the plug-in handles. It belongs to [`engine`](#engine) or [`runtime`](#runtime). When the user pastes a matching link, the app calls the plug-in's [`onAdd`](engine.md#engineonadd).

| Field | Type | Description |
|---|---|---|
| `urls` | `string[]` | [URL patterns](#url-patterns) |
| `extensions` | `string[]` | File extensions in the path of the URL, for example `torrent` |
| `schemes` | `string[]` | Custom schemes, for example `ipfs` |

If several plug-ins match a link, the app prefers those that match with `urls`, then `extensions`, then `schemes`. Among equal matches, built-in plug-ins come first. The others are ordered by the name of their source and the name of their folder.

```json
"engine": {
  "accepts": {
    "urls": ["*://photos.example/album/*"],
    "extensions": ["torrent"],
    "schemes": ["ipfs"]
  }
}
```

### URL patterns

The format of a URL pattern is `<scheme>://<host><path>`.

- `*` as the scheme stands for http and https.
- `*.photos.example` as the host includes `photos.example` itself. `*` stands for all hosts.
- `*` in the path stands for any text. The app only compares the path and ignores everything after `?`.

## `parameters`

`parameters` states what a task accepts. It belongs to [`engine`](#engine) or [`runtime`](#runtime).

A task has exactly one kind of source: one or more URLs, one file, or one tab.

| Value | Description |
|---|---|
| `"url"` | One URL |
| `"url[]"` | Several URLs are possible. When the user pastes several lines, they can be merged into one task |
| `"method"`, `"headers"`, `"cookie"`, `"body"` | The other parts of an HTTP request |
| `"proxy"`, `"fingerprint"`, `"skipVerify"` | Proxy, browser fingerprint and skipping the certificate check. If they are not listed, requests that use them are not passed to this plug-in |
| `{ "file": string[] }` | [A file that the user chose](files.md#pickedfile). The array contains file extensions without the dot |
| `"webview"` | A [tab transferred](types.md#tabs) from the browser |
| `"firewall"` | The [firewall rules of the task](daemon.md#firewall-of-a-task). A daemon must list it |

- The default is `["url", "method", "headers", "cookie", "body"]`.
- What is not listed does not appear in the New Download window and is not passed to the program.
- With only `file` or `webview`, the plug-in does not accept URLs.
- A plug-in with any other name in this list cannot be installed.

```json
"engine": {
  "entry": "engine.js",
  "parameters": ["url[]", "headers", "cookie", { "file": ["linklist"] }]
}
```

## `handles`

`handles` states what the user can still do with a task while it downloads. It belongs to [`engine`](#engine) or [`runtime`](#runtime). The program receives these actions through [`onUpdate`](engine.md#engineonupdate).

| Value | Description |
|---|---|
| `"leaveOut"` | Leave out some of the files |
| `"rename"` | Rename files |
| `"again"` | Download some of the files again |
| `"remove"` | The program receives [`onStop`](engine.md#engineonstop) even if the deleted task was not running |

Finished files can be deleted and renamed without a declaration.

## `operation`

`operation` is the declaration of the [UI](ui.md): the plug-in's pages, its browser and the program behind them.

| Field | Type | Description |
|---|---|---|
| `env` | `'js' \| 'web'` | The runtime of the UI, `js` by default. `web` means that there are only pages and no program |
| `entry` | `string` | The file name of the program |
| `pages` | [`Page[]`](#page) | The pages of the plug-in. The first one is the main page |
| `browser` | [`Browser`](#browser) | The browser of the plug-in |
| `scripts` | [`PageScript[]`](scripts.md#pagescript) | Scripts that run in web pages |
| `permissions` | [`Permissions`](permissions.md) | The permissions that the UI needs |

### `Page`

A `Page` is one page of the plug-in. Its content is either HTML in the plug-in or a website.

| Field | Type | Description |
|---|---|---|
| `id`, `title` | `string` | The identifier and the title of the page |
| `entry` | `string` | An HTML file in the plug-in. The page talks to the program with requests to [`/api/…`](ui.md#operationonrequest) |
| `url` | `string` | A website, instead of `entry`. Such a page has no address bar and no tabs, and cannot be combined with `browser` |

For downloads, scripts and [events](browser.md#events), a page with `url` behaves like the browser. When it leads to a site that is not in `web.navigate`, the app asks the user whether to open it in the system's browser.

```json
"operation": {
  "env": "web",
  "pages": [ { "id": "main", "title": "Albums", "url": "https://photos.example/" } ],
  "permissions": { "web": { "navigate": ["*.photos.example"] } }
}
```

### `Browser`

`Browser` is the plug-in's [browser](browser.md). The app provides the address bar and the tabs. The plug-in declares the start page and the buttons of the toolbar.

| Field | Type | Description |
|---|---|---|
| `title` | `string` | The title of the browser |
| `home` | `string` | The page that a new tab opens |
| `toolbar` | `object[]` | The buttons of the toolbar. Each has an `id`, an `icon` (the name of an SF Symbol), a `title` and a `panel`. The `panel` is an HTML file in the plug-in that opens from below when the button is pressed. A button without a `panel` sends the event [`toolbar`](browser.md#toolbar) |
| `attach` | `object` | Allows [attached scripts](scripts.md#attached-scripts) of other plug-ins to run in this browser |

## `engine`

`engine` is the declaration of the [task](engine.md).

| Field | Type | Description |
|---|---|---|
| `env` | `'js' \| 'wasm'` | The runtime of the task, `js` by default |
| `entry` | `string` | The file name of the program |
| `accepts` | [`Accepts`](#accepts) | The links that the plug-in handles. Without it, the plug-in only accepts tasks from its own UI and tasks for which the user chose this plug-in in the New Download window |
| `parameters` | [`Parameter[]`](#parameters) | What a task accepts |
| `newTask` | [`Field[]`](settings.md#field) | Fields in the New Download window |
| `handles` | `string[]` | [Actions that are possible while a task downloads](#handles) |
| `permissions` | [`Permissions`](permissions.md) | The permissions that the task needs |

## `runtime`

`runtime` is the declaration of the [daemon](daemon.md).

| Field | Type | Description |
|---|---|---|
| `env` | `'js' \| 'wasm' \| 'linux'` | The runtime of the daemon, `js` by default |
| `entry` | `string` | The file name of the program. `linux` does not use it |
| `accepts`, `parameters`, `newTask`, `handles` | | The same as in [`engine`](#engine). `parameters` must contain `firewall` |
| `pages`, `browser`, `scripts` | | The same as in [`operation`](#operation) |
| `permissions` | [`Permissions`](permissions.md) | The permissions that the daemon needs |

[`linux`](linux.md) has these fields in addition:

| Field | Type | Description |
|---|---|---|
| `image` | `string` | The image of the container. Only `alpine:3.22.8` is supported at present. It is downloaded when it is first used |
| `overlay` | `string` | A zip or tar file in the plug-in whose content is laid over the image. It contains the program, which must be executable. Its folders must not have the name of a link in the image |
| `init`, `args` | `string`, `string[]` | The program to run and its arguments |
| `port` | `number` | The [vsock port on which the program listens](linux.md#connection) |
| `volumes` | `string[]` | Folders that [are kept after an update](linux.md#files), as full paths. `/` and folders below `/indium`, `/proc`, `/sys`, `/dev` and `/tmp` are not allowed |
| `devices` | `string[]` | The devices that are needed. `video` is for [video encoding and decoding](linux.md#video-encoding-and-decoding) |
| `ui` | `object` | With `serve: "runtime"`, the program also provides the pages. `start` is the first page |
