---
title: Background pages
nav: Background pages
description: Opening web pages that the user does not see, operating them, and receiving the files they provide.
---
# Background pages

On some websites, the download link is created by a program in the page or only appears after a button is pressed. With background pages, a plug-in's program can load such pages, read their content, press their buttons and receive the files they provide. The user does not see any of it.

| Item | Content |
|---|---|
| Available in | Task, UI, daemon (with [`indium.task(id).web`](daemon.md#task) for the pages of a task) |
| Permission | [`web.navigate`](permissions.md#web) |

Background pages share their logins with the plug-in's browser. They close when the program ends. If the user has to operate a page, use [`prompt.web()`](prompt.md#promptweb).

{{summary}}

## `web.open()`

```ts
indium.web.open(options?: string | OpenOptions): Promise<Page>
```

{{call web.open}}

Opens a page and returns after it has loaded. The parameter is a URL or an `OpenOptions` object.

**Parameter** `OpenOptions`

| Property | Type | Default | Description |
|---|---|---|---|
| `url` | `string` | a blank page | The URL to open |
| `until` | `'load' \| 'domcontentloaded'` | `'load'` | The stage of loading to wait for |
| `timeout` | `number` | `30` | The longest time to wait, from 1 to 300 seconds. It counts toward the 60 seconds of a handler |
| `userAgent` | `string` | | The user agent of the page |
| `record` | `'mse'` | | Turns MSE recording on, see [`Page.record`](#page) |

**Errors**

| Error | Reason |
|---|---|
| `TypeError` | The URL is neither http nor https |
| `NetworkError` | The page failed to load |
| `AbortError` | The navigation was blocked or became a download, or the page was closed |

## `web.pages()`

```ts
indium.web.pages(): Promise<Page[]>
```

{{call web.pages}}

Returns all background pages that are open.

## `Page`

{{call page.navigate page.back page.forward page.reload page.stop page.state page.evaluate page.addScript page.record page.close}}

A background page. The properties of the object show the state at the time it was returned.

| Property | Type | Description |
|---|---|---|
| `kind`, `id`, `title` | `string` | The kind, the identifier and the title. `kind` is `page`, see [handle](types.md#handle) |
| `url` | `string \| null` | The current URL |
| `loading` | `boolean` | Whether the page is loading |
| `given` | `boolean` | Whether it is a [tab transferred](types.md#tabs) from the browser |
| `moved` | `boolean` | Whether the page was passed to a subtask. It cannot be closed then |
| `gone` | `string \| null` | The reason why a transferred tab is not available, see [handle](types.md#handle) |

| Function | Returns | Description |
|---|---|---|
| `navigate(url, { until?, timeout? }?)` | `Promise<Page>` | Opens a URL. The errors are those of `open()` |
| `back()`, `forward()`, `reload()`, `stop()` | `Promise<void>` | Goes back, goes forward, reloads, stops loading |
| `state()` | `Promise<Page>` | Returns the current state |
| `evaluate(script, arg?)` | `Promise<any>` | Runs a program in the page and returns the result, like `evaluate` of a [`Tab`](browser.md#tab) |
| `addScript(script, { runAt? }?)` | `Promise<void>` | Adds a program that runs after every navigation. `runAt` is `'start'` (default, before the programs of the page) or `'end'`. The program can use `host.post(data)` |
| `record('mse', on?)` | `Promise<void>` | Turns MSE recording on (default) or off, beginning with the next load. While it is on, `mediaSource` is sent when the page wants to play with MSE. It needs `mse` in `web.sniff` |
| `close()` | `Promise<void>` | Closes the page |

After the page was closed, these functions throw an `InvalidStateError`.

## `PageEvent`

News from a background page. A task or daemon receives it through [`indium.engine.onPage`](engine.md#engineonpage), the UI through the event [`page`](ui.md#page). Every event has `type` and `page`.

| `type` | Other properties | Sent when |
|---|---|---|
| `navigation` | `state`: `committed`, `finished`, `failed`; `error` | The page navigates |
| `message` | `data`, `url`, `mainFrame` | A script calls `host.post()` |
| `download` | `ref`, `url`, `method`, `name`, `size`, `mime`, `content`: `http`, `blob`, `data`, `other` | The page wants to download a file |
| `mediaSource` | `ref`, `title`, `url` | The page wants to play a video while recording is on |
| `closed` | `by`: `program`, `page`, `user`, `task` | The page was closed |

The [reference](types.md#references) `ref` of an event must be passed to [`indium.create`](subtasks.md#create) before the handler ends. Otherwise the download is cancelled, and a video plays as usual.

```js
indium.engine.onPage(async (event) => {
  if (event.type === 'download') await indium.create({ files: [{ ref: event.ref }] });
});
```

## Example

This plug-in downloads files from pages that ask for a password. It opens the page in the background, asks the user for the password, fills it in and presses the download button of the page.

{{file examples/locker/plugin.json}}

{{file examples/locker/engine.js}}
