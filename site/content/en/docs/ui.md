---
title: UI
nav: UI
description: The pages of a plug-in and the program behind them. The whole plug-in shares one UI.
---
# UI

The UI is where the user operates a plug-in. It has two parts. The pages are HTML files in the plug-in, and a program behind them answers their requests. A page passes a request to the program with `fetch('/api/…')`. The program then calls `indium.*` to do the work, for example to store data or to create a task.

Besides requests from pages, the program receives changes of the settings, changes in the state of tasks, and events of the browser.

| Item | Content |
|---|---|
| Declaration | [`operation`](manifest.md#operation) |
| Runtime | [`js`](js.md) |
| Available functions | [Browser](browser.md), [background pages](web.md), [creating tasks](tasks.md), [prompts](prompt.md), [data](storage.md), [network](network.md) |

Pages have these limits:

- A page can only load files of the plug-in. It has no `indium` and cannot connect to the network.
- To show a website, use the [browser](browser.md), or [give the page a URL as its content](manifest.md#page).
- To download files, the program calls [`tasks.create()`](tasks.md#taskscreate).

{{summary}}

## Life cycle

The program of the UI starts when a page or tab opens and ends after the last one has closed. It counts as in use while:

- a page of the plug-in or a tab of the browser is open, including [tabs that were transferred to a task](types.md#tabs);
- a prompt or the New Download window is waiting for the user's answer;
- a request or an event has not been fully handled.

The content of variables is lost when the program ends. What has to be kept belongs in [`indium.storage`](storage.md).

## `operation.onRequest()`

```ts
indium.operation.onRequest(fn: (request: PageRequest) => any): void
```

{{called daemon.request}}

Registers the function that handles requests from pages. When a page sends a request to `/api/…`, the app calls this function and passes its return value to the page.

**Parameter** `PageRequest`

| Property | Type | Description |
|---|---|---|
| `method` | `string` | The HTTP method |
| `path` | `string` | The path of the request, for example `/api/links` |
| `query` | `string \| null` | The text after `?`. It can be parsed with `new URLSearchParams(query ?? '')` |
| `headers` | `object` | The headers of the request |
| `body` | `string \| null` | The content of the request, up to 8 MB |
| `bodyBase64` | `string` | Takes the place of `body` when the content is not text |
| `json()` | `any` | Parses `body` as JSON |

**Return value**

| Value | Response to the page |
|---|---|
| `{ status?, headers?, body? }` | `status` is 200 by default. If `body` is an object, it is sent as JSON |
| `{ status?, headers?, bodyBase64 }` | Binary content |
| Any other value | Status 200 with the value as JSON |

If the function throws an error, the page receives status 500 and `{ "error": "message" }`. If no function is registered, it receives 404.

A request can take up to 15 minutes, including the time in which `tasks.create` waits for the user.

## `on()`

```ts
indium.on(event: string, fn: (e: object) => any): void
```

Registers the handler of an event. For each event, only the function registered last is kept. Every event object has the property `type` with the name of the event.

| Event | Received by |
|---|---|
| [`settings`](#settings) | All running programs |
| [`task`](#task) | The UI and the daemon, while they run |
| [`page`](#page) | The UI |
| [Events of the browser](browser.md#events) | The UI and the daemon. A program that is not running is started first |

## `settings`

{{called engine.settings}}

This event is sent when the user saves the settings.

| Property | Type | Description |
|---|---|---|
| `settings` | `object` | The new values of all settings, as in [`indium.settings`](storage.md#settings) |
| `changed` | `string[]` | The names of the settings that changed |

```js
indium.on('settings', ({ settings, changed }) => {
  if (changed.includes('quality')) indium.log(settings.quality);
});
```

## `task`

{{called daemon.task}}

This event is sent when a task of the plug-in changes its state or is deleted. It is not sent for progress.

The property `task` of the event is a [`TaskSummary`](tasks.md#tasksummary).

## `page`

This event is sent when there is news from a page that the UI opened with [`indium.web`](web.md). Its properties are those of [`PageEvent`](web.md#pageevent), and the kind of news is in `type`.

## Example

This plug-in keeps links that the user needs often and has a button that downloads all of them.

{{file examples/bookmarks/plugin.json}}

{{file examples/bookmarks/operation.js}}

{{file examples/bookmarks/ui/index.html}}
