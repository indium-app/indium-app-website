---
title: UI
nav: UI
description: 插件的頁面，以及頁面背後的程式。整個插件共用一份。
---
# UI

UI 是使用者操作插件的地方，由兩個部分組成：頁面是插件裡的 HTML，程式則在背後回應頁面的請求。頁面用 `fetch('/api/…')` 把請求交給程式，程式再呼叫 `indium.*` 執行工作，例如保存資料或建立任務。

程式除了頁面的請求，還會收到設定變更、任務狀態改變和瀏覽器的事件。

| 項目 | 內容 |
|---|---|
| 宣告 | [`operation`](manifest.md#operation) |
| runtime | [`js`](js.md) |
| 可用的功能 | [瀏覽器](browser.md)、[背景網頁](web.md)、[建立任務](tasks.md)、[提問](prompt.md)、[資料](storage.md)、[網路](network.md) |

頁面有以下的限制：

- 頁面只能載入插件自己的檔案。頁面裡沒有 `indium`，也不能連線。
- 要顯示網站時，使用[瀏覽器](browser.md)，或把[頁面的內容設為一個網址](manifest.md#page)。
- 要下載檔案時，由程式呼叫 [`tasks.create()`](tasks.md#taskscreate)。

{{summary}}

## 生命週期

UI 的程式在頁面或分頁打開時啟動，在最後一個關閉後結束。以下的情況都視為仍在使用中：

- 插件的頁面或瀏覽器的分頁開著，包括[轉移給任務的分頁](types.md#分頁)；
- 提問或新增下載視窗正在等待使用者回答；
- 還有請求或事件沒有處理完。

程式結束時，變數的內容會消失。需要保留的內容應該存放在 [`indium.storage`](storage.md)。

## `operation.onRequest()`

```ts
indium.operation.onRequest(fn: (request: PageRequest) => any): void
```

{{called daemon.request}}

註冊處理頁面請求的函式。頁面對 `/api/…` 發出請求時，App 會呼叫這個函式，並把回傳值交給頁面。

**參數** `PageRequest`

| 屬性 | 型別 | 說明 |
|---|---|---|
| `method` | `string` | HTTP 方法 |
| `path` | `string` | 請求的路徑，例如 `/api/links` |
| `query` | `string \| null` | `?` 之後的文字，可以用 `new URLSearchParams(query ?? '')` 解析 |
| `headers` | `object` | 請求的標頭 |
| `body` | `string \| null` | 請求的內容，最多 8 MB |
| `bodyBase64` | `string` | 內容不是文字時，以這個屬性取代 `body` |
| `json()` | `any` | 把 `body` 當成 JSON 解析 |

**回傳**

| 值 | 頁面收到的回應 |
|---|---|
| `{ status?, headers?, body? }` | `status` 預設是 200。`body` 是物件時以 JSON 送出 |
| `{ status?, headers?, bodyBase64 }` | 二進位的內容 |
| 其他的值 | 狀態 200，內容是這個值的 JSON |

函式丟出錯誤時，頁面收到狀態 500 和 `{ "error": "訊息" }`。沒有註冊函式時，頁面收到 404。

一個請求最長可以執行 15 分鐘，包括等待使用者回答 `tasks.create` 的時間。

## `on()`

```ts
indium.on(event: string, fn: (e: object) => any): void
```

註冊事件的處理函式。同一個事件只保留最後註冊的函式。每個事件物件都有 `type` 屬性，值是事件的名稱。

| 事件 | 接收的程式 |
|---|---|
| [`settings`](#settings) | 所有正在執行的程式 |
| [`task`](#task) | 正在執行的 UI 和守護進程 |
| [`page`](#page) | UI |
| [瀏覽器的事件](browser.md#事件) | UI 和守護進程。程式沒有執行時會先啟動 |

## `settings`

{{called engine.settings}}

使用者儲存設定時送出的事件。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `settings` | `object` | 所有設定的新值，內容和 [`indium.settings`](storage.md#settings) 相同 |
| `changed` | `string[]` | 有變更的設定名稱 |

```js
indium.on('settings', ({ settings, changed }) => {
  if (changed.includes('quality')) indium.log(settings.quality);
});
```

## `task`

{{called daemon.task}}

這個插件的任務改變狀態或被刪除時送出的事件。進度更新不會送出這個事件。

事件的 `task` 屬性是 [`TaskSummary`](tasks.md#tasksummary)。

## `page`

UI 用 [`indium.web`](web.md) 打開的網頁有消息時送出的事件。屬性和 [`PageEvent`](web.md#pageevent) 相同，消息的種類在 `type`。

## 範例

以下的插件保存使用者常用的連結，並提供一個按鈕一次下載全部。

{{file examples/bookmarks/plugin.json}}

{{file examples/bookmarks/operation.js}}

{{file examples/bookmarks/ui/index.html}}
