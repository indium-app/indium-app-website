---
title: JavaScript
nav: JavaScript
description: env: "js"。一個檔案，註冊函式，呼叫 indium.*。
---
# JavaScript

| | |
|---|---|
| 可以寫 | [UI](ui.md)、[Task](engine.md)、[守護進程](daemon.md) |
| 宣告 | `env: "js"`（預設）、`entry` |
| 引擎 | QuickJS，支援新的 JavaScript 語法 |
| 記憶體 | 64 MB |

## 接上 App

1. App 執行 `entry` 的檔案一次。
2. 你在最外層註冊要處理的函式。沒有註冊的就用 App 的預設做法。
3. App 有事時呼叫它們。你用 `indium.*` 和標準函式做事。

```js
indium.engine.onAdd(async (request) => { … });
indium.engine.onStart(async (start) => { … });
```

- 沒有 DOM，沒有 Node 的模組。
- 只執行一個檔案。用到 npm 的套件時，先打包成一個：

```sh
npx esbuild src/engine.js --bundle --format=iife --outfile=engine.js
```

打包出來的檔案要怎麼上架，見[要編譯的插件](publish.md#要編譯的插件)。

## 函式

| | UI | Task | [守護進程](daemon.md) | 權限 |
|---|---|---|---|---|
| [`indium.operation`](ui.md) | ✓ | | ✓ | |
| [`indium.on`](ui.md#on) | ✓ | `settings` | ✓ | |
| [`indium.tasks`](tasks.md) | ✓ | | ✓ | `tasks` |
| [`indium.browser`](browser.md) | ✓ | | ✓ | `web` |
| [`indium.engine`](engine.md) | | ✓ | ✓ | |
| [`indium.stages`、`progress`、`fields`、`files`、`state`、`save`、`setFileName`](report.md) | | ✓ | `task(id)` | |
| [`indium.create`](subtasks.md) | | ✓ | `task(id)` | `network` |
| [`indium.ffmpeg`、`ffprobe`](media.md) | | ✓ | `task(id)` | |
| [`indium.fs`](files.md) | | ✓ | ✓ | |
| [`indium.web`](web.md) | ✓ | ✓ | ✓ | `web` |
| [`indium.prompt`](prompt.md) | ✓ | ✓ | ✓ | `web`：只有 `web()` 要 |
| [`indium.settings`](storage.md#settings) | ✓ | ✓ | ✓ | |
| [`indium.storage`](storage.md) | ✓ | ✓ | ✓ | `storage` |
| [`indium.jar`](storage.md#登入) | ✓ | ✓ | ✓ | `cookies` |
| [`indium.texts`、`language`、`languages`](locales.md) | ✓ | ✓ | ✓ | |
| [`fetch`](network.md) | ✓ | ✓ | ✓ | `network` |
| [`indium.net`](network.md#netconnect) | ✓ | ✓ | ✓ | `sockets` |
| [`indium.daemon`、`indium.task`](daemon.md) | | | ✓ | |

`task(id)`：用 [`indium.task(id)`](daemon.md#task) 底下的同名函式。

## 標準函式

| | |
|---|---|
| 連線 | [`fetch`](network.md)、`XMLHttpRequest`、`Headers`、`Request`、`Response`、`FormData`、`URL`、`URLSearchParams` |
| 資料 | `Blob`、`File`、`ReadableStream`、`WritableStream`、`TextEncoder`、`TextDecoder`、`atob`、`btoa`、`structuredClone` |
| 時間和中止 | `setTimeout`、`setInterval`、`queueMicrotask`、`performance`、`AbortController`、`AbortSignal` |
| 事件 | `Event`、`CustomEvent`、`EventTarget`、`DOMException` |
| 加密 | `crypto.getRandomValues`、`crypto.randomUUID`、[`crypto.subtle`](media.md#cryptosubtle) |

## `MessageError`

```ts
new MessageError(message: string)
```

給使用者看的錯誤，訊息照原文顯示。`MessageError` 是全域的，也是 `indium.MessageError`。

```js
throw new MessageError('這本相簿已經刪除。');
```

## `log()`

```ts
indium.log(...values: any[]): void
```

{{call log.write}}

寫進插件的[紀錄](runtime.md#紀錄)，和 `console.log` 一樣。`console.debug`、`console.warn`、`console.error` 是另外三個等級。

## 限制

| | |
|---|---|
| 記憶體 | 64 MB |
| Task 的一個處理函式 | 60 秒，等 [`indium.prompt`](prompt.md)、[`indium.net`](network.md#netconnect) 和 [FFmpeg](media.md) 的時間不算。[`onAdd`](engine.md#engineonadd) 沒有限制 |
| `onRequest`、UI 的事件 | 15 分鐘，全部都算 |
| `fetch` 的回應 | 64 MB |
| `fs.readBase64`、[`PickedFile.read`](files.md#pickedfile) 一次 | 16 MB |
| `host.post` | 1 MB |
| 畫面送出的內容 | 8 MB |

## 範例

[`hello`](start.md)。同一個插件的其他寫法：[WASM](wasm.md#範例)、[Linux](linux.md#範例)。
