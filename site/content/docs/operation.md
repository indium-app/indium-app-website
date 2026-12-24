---
title: indium.operation
nav: `indium.operation`
description: 回答插件畫面的請求。
---
# `indium.operation`

| | |
|---|---|
| 可用 | UI、守護進程 |
| 宣告 | [`operation.entry`](manifest.md#operation)，或 [`runtime`](manifest.md#runtime) |

## `onRequest()`

```ts
indium.operation.onRequest(fn: (request: PageRequest) => any): void
```

回答插件的[畫面](manifest.md#page)對 `/api/…` 的請求。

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

**備註**

- 畫面只能載入插件自己的檔案，沒有 `indium`，也不能連網。
- 一個請求最久 15 分鐘，包括等使用者回答 `tasks.create`。
- 第一個請求時啟動，閒置兩分鐘後結束。要留著的東西放 [`indium.storage`](storage.md)。

**範例**

{{file examples/bookmarks/plugin.json}}

{{file examples/bookmarks/operation.js}}

{{file examples/bookmarks/ui/index.html}}
