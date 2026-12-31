---
title: JavaScript
nav: JavaScript
description: 以一個 JavaScript 檔案撰寫程式。程式註冊函式接收 App 的呼叫，並用 indium.* 呼叫 App。
---
# JavaScript

JavaScript 是最簡單的 runtime，適合大部分的插件。程式是一個檔案，不需要編譯。App 以 QuickJS 執行，支援新的 JavaScript 語法，但沒有瀏覽器的 DOM，也沒有 Node 的模組。

| 項目 | 內容 |
|---|---|
| 可以撰寫的程式 | [UI](ui.md)、[Task](engine.md)、[守護進程](daemon.md) |
| 宣告 | `env: "js"`（預設）和 `entry` |
| 引擎 | QuickJS |
| 記憶體上限 | 64 MB |

## 和 App 溝通

1. App 執行 `entry` 指定的檔案一次。
2. 程式在最外層註冊要處理的函式。沒有註冊的函式由 App 以預設的方式處理。
3. 有事件發生時，App 呼叫註冊的函式。函式裡使用 `indium.*` 和標準函式執行工作。

```js
indium.engine.onAdd(async (request) => { … });
indium.engine.onStart(async (start) => { … });
```

App 只執行一個檔案。使用 npm 套件時，必須先打包成一個檔案，例如使用 esbuild：

```sh
npx esbuild src/engine.js --bundle --format=iife --outfile=engine.js
```

打包後的檔案如何上架，見[需要編譯的插件](publish.md#需要編譯的插件)。

## 函式

下表列出各種程式可以使用的函式，以及需要的權限。

| 函式 | UI | Task | [守護進程](daemon.md) | 權限 |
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
| [`indium.prompt`](prompt.md) | ✓ | ✓ | ✓ | 只有 `web()` 需要 `web` |
| [`indium.settings`](storage.md#settings) | ✓ | ✓ | ✓ | |
| [`indium.storage`](storage.md) | ✓ | ✓ | ✓ | `storage` |
| [`indium.jar`](storage.md#登入) | ✓ | ✓ | ✓ | `cookies` |
| [`indium.texts`、`language`、`languages`](locales.md) | ✓ | ✓ | ✓ | |
| [`fetch`](network.md) | ✓ | ✓ | ✓ | `network` |
| [`indium.net`](network.md#netconnect) | ✓ | ✓ | ✓ | `sockets` |
| [`indium.daemon`、`indium.task`](daemon.md) | | | ✓ | |

- `task(id)` 表示使用 [`indium.task(id)`](daemon.md#task) 底下的同名函式。
- Task 的 `indium.on` 只支援 `settings` 事件。

## 標準函式

除了 `indium`，程式還可以使用以下的標準函式和類別：

| 類別 | 函式和類別 |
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

要顯示給使用者的錯誤，訊息會原樣顯示。`MessageError` 是全域的類別，也可以用 `indium.MessageError` 取得。

```js
throw new MessageError('這本相簿已經刪除。');
```

## `log()`

```ts
indium.log(...values: any[]): void
```

{{call log.write}}

把內容寫入插件的[紀錄](runtime.md#紀錄)，和 `console.log` 相同。`console.debug`、`console.warn` 和 `console.error` 會以對應的等級寫入。

## 限制

| 項目 | 上限 |
|---|---|
| 記憶體 | 64 MB |
| Task 的一個處理函式 | 60 秒，不包括等待 [`indium.prompt`](prompt.md)、[`indium.net`](network.md#netconnect) 和 [FFmpeg](media.md) 的時間。[`onAdd`](engine.md#engineonadd) 沒有時間限制 |
| `onRequest` 和 UI 的事件 | 15 分鐘，包括所有等待的時間 |
| `fetch` 的回應 | 64 MB |
| `fs.readBase64` 和 [`PickedFile.read`](files.md#pickedfile) 的一次讀取 | 16 MB |
| `host.post` 的資料 | 1 MB |
| 頁面送出的內容 | 8 MB |

## 範例

完整的 JavaScript 插件見[第一個插件](start.md)。同一個插件也有 [WASM](wasm.md#範例) 和 [Linux](linux.md#範例) 的版本。
