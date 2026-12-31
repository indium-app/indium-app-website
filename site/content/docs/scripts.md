---
title: 網頁腳本
nav: 網頁腳本
description: 放進網頁裡執行的 JavaScript，可以讀取和修改網頁的內容。
---
# 網頁腳本

網頁腳本是插件放進網頁裡執行的 JavaScript。它可以讀取和修改網頁的內容，並把資料送給 UI。常見的用途是在網頁上尋找可以下載的內容，或調整網頁的顯示方式。

| 項目 | 內容 |
|---|---|
| 宣告 | [`operation.scripts`](manifest.md#operation) |
| 權限 | [`web`](permissions.md#web) |

```json
"operation": {
  "scripts": [ { "matches": ["https://*.photos.example/*"], "file": "count.js", "runAt": "end" } ]
}
```

- 腳本在插件自己的[瀏覽器](browser.md)和[網址頁面](manifest.md#page)裡執行。要在其他插件的瀏覽器裡執行，需要使用[附加腳本](#附加腳本)。
- 腳本可以存取網頁的內容，但看不到網頁程式的變數。需要在同一個環境執行時，宣告 `web.script: "page"`。
- 腳本裡沒有 `indium`。要把資料送給 UI 時，使用 `host.post()`。
- 已經有 `.user.js` 腳本時，可以直接安裝，見[相容格式](compat.md#userjs)。

## `PageScript`

`PageScript` 是 `operation.scripts` 的一個項目，說明一個腳本在哪些網頁、什麼時候執行。

| 屬性 | 型別 | 預設 | 說明 |
|---|---|---|---|
| `matches` | `string[]` | | 執行腳本的網頁，格式是[網址的樣式](manifest.md#網址的樣式)。路徑包含 `?` 時，會連同 `?` 之後的部分一起比對 |
| `file` | `string` | | 插件裡的 JavaScript 檔 |
| `runAt` | `'start' \| 'end' \| 'menu'` | `'start'` | 執行的時間。`start` 在網頁的程式之前，`end` 在內容載入之後，`menu` 在使用者從選單選擇時（只適用於附加腳本） |
| `frames` | `'main' \| 'all'` | `'main'` | 執行的範圍，`all` 包括 iframe |
| `includes` | `string[]?` | | 另外要執行腳本的網頁。可以使用萬用字元或 `/正規表示式/`，比對整個網址 |
| `excludes` | `string[]?` | | 不執行腳本的網頁，格式和 `includes` 相同 |
| `excludeMatches` | `string[]?` | | 不執行腳本的網頁，格式和 `matches` 相同 |
| `requires` | `string[]?` | | 在腳本之前執行的檔案 |

## `host.post()`

```ts
host.post(data: any): void
```

把資料送給 UI。UI 會收到 [`message`](browser.md#message) 事件。資料必須能轉換成 JSON，大小上限是 1 MB。

只有宣告了 `operation.entry` 的插件，它自己的腳本才能使用這個函式。附加腳本不能使用。

## 附加腳本

附加腳本是 `type` 為 `script` 的插件。它沒有自己的畫面，而是在允許它的瀏覽器裡執行：

```json
{
  "id": "wide-video",
  "name": "寬螢幕影片",
  "version": "1.0.0",
  "type": "script",
  "operation": {
    "env": "web",
    "scripts": [ { "matches": ["https://video.example/*"], "file": "wide.js", "runAt": "end" } ]
  }
}
```

提供瀏覽器的插件用 [`browser.attach`](manifest.md#browser) 決定允許哪些附加腳本。值可以是 `"*"`，或一份清單。清單裡的 `來源/id` 代表一個插件，`來源/*` 代表該更新源的所有插件。

| 屬性 | 說明 |
|---|---|
| `auto` | 自動執行 |
| `manual` | 使用者在「使用者腳本」選單裡勾選後才執行 |

```json
"attach": { "auto": ["official/wide-video"], "manual": "*" }
```

預裝的「網頁下載」插件使用 `"manual": "*"`，因此使用者可以在它的瀏覽器裡使用任何附加腳本。
