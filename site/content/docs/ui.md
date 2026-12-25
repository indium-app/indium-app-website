---
title: UI
nav: UI
description: 插件的畫面和它背後的程式。整個插件一份。
---
# UI

| 你拿到 | 你給 |
|---|---|
| 頁面的請求 | 回答 |
| 設定改了、任務換了狀態、瀏覽器的事件 | 新任務、提問、要開的網頁 |

| | |
|---|---|
| 宣告 | [`operation`](manifest.md#operation) |
| runtime | [`js`](js.md) |
| 可以用 | [瀏覽器](browser.md)、[背景網頁](web.md)、[建立任務](tasks.md)、[提問](prompt.md)、[資料](storage.md)、[網路](network.md) |

畫面是插件裡的 HTML。畫面用 `fetch('/api/…')` 找你的程式，程式呼叫 `indium.*` 做事。

- 畫面只能載入插件自己的檔案，沒有 `indium`，也不能連網。
- 要顯示網站，用[瀏覽器](browser.md)，或把[畫面設成一個網址](manifest.md#page)。
- 要下載，呼叫 [`tasks.create()`](tasks.md#taskscreate)。

{{summary}}

## 生命週期

畫面或分頁打開時啟動，最後一個關掉後結束。算開著的有：

- 插件的畫面、瀏覽器的分頁，包括[交給任務的](types.md#分頁)；
- 等使用者回答的提問和新增下載視窗；
- 還沒回答完的請求和事件。

要留著的東西放 [`indium.storage`](storage.md)。

## `operation.onRequest()`

```ts
indium.operation.onRequest(fn: (request: PageRequest) => any): void
```

{{called daemon.request}}

回答畫面對 `/api/…` 的請求。

**參數** `PageRequest`

| 屬性 | 型別 | |
|---|---|---|
| `method` | `string` | |
| `path` | `string` | 例如 `/api/links` |
| `query` | `string \| null` | `?` 後面的文字，用 `new URLSearchParams(query ?? '')` 讀 |
| `headers` | `object` | |
| `body` | `string \| null` | 最多 8 MB |
| `bodyBase64` | `string` | 內容不是文字時才有，代替 `body` |
| `json()` | `any` | 把 `body` 當 JSON 讀 |

**回傳**

| 值 | 畫面收到 |
|---|---|
| `{ status?, headers?, body? }` | `status` 預設 200。`body` 是物件時送 JSON |
| `{ status?, headers?, bodyBase64 }` | 二進位的內容 |
| 其他的值 | 200 和它的 JSON |

丟出錯誤時，畫面收到 500 和 `{ "error": "訊息" }`。沒有註冊時是 404。

一個請求最久 15 分鐘，包括等使用者回答 `tasks.create`。

## `on()`

```ts
indium.on(event: string, fn: (e: object) => any): void
```

註冊事件的處理函式。同一個事件只留最後註冊的。每個事件都有 `type`，就是事件的名稱。

| 事件 | 送給 |
|---|---|
| [`settings`](#settings) | 全部，正在跑的 |
| [`task`](#task) | UI、守護進程，正在跑的 |
| [`page`](#page) | UI |
| [瀏覽器的事件](browser.md#事件) | UI、守護進程。沒在跑時會啟動 |

## `settings`

{{called engine.settings}}

使用者存了設定。

| 屬性 | 型別 | |
|---|---|---|
| `settings` | `object` | 新的值，和 [`indium.settings`](storage.md#settings) 一樣 |
| `changed` | `string[]` | 改了的名稱 |

```js
indium.on('settings', ({ settings, changed }) => {
  if (changed.includes('quality')) indium.log(settings.quality);
});
```

## `task`

{{called daemon.task}}

這個插件的任務換了狀態，或被刪掉。進度不會送。

屬性：`task`（[`TaskSummary`](tasks.md#tasksummary)）。

## `page`

UI 用 [`indium.web`](web.md) 開的網頁有消息。屬性和 [`PageEvent`](web.md#pageevent) 一樣，事件的種類在 `type`。

## 範例

{{file examples/bookmarks/plugin.json}}

{{file examples/bookmarks/operation.js}}

{{file examples/bookmarks/ui/index.html}}
