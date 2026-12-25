---
title: 網頁腳本
nav: 網頁腳本
description: 放進網頁裡跑的 JavaScript。
---
# 網頁腳本

| 你拿到 | 你給 |
|---|---|
| 網頁的內容 | 對網頁的修改，和送給 UI 的資料 |

| | |
|---|---|
| 宣告 | [`operation.scripts`](manifest.md#operation) |
| 權限 | [`web`](permissions.md#web) |

```json
"operation": {
  "scripts": [ { "matches": ["https://*.photos.example/*"], "file": "count.js", "runAt": "end" } ]
}
```

- 跑在插件自己的[瀏覽器](browser.md)和[網址的畫面](manifest.md#page)裡。別人的瀏覽器用[附加腳本](#附加腳本)。
- 看得到網頁的內容，看不到網頁自己的變數。要在同一個環境跑，宣告 `web.script: "page"`。
- 沒有 `indium`。要交資料給 UI，用 `host.post()`。
- 已經有 `.user.js`，見[相容格式](compat.md#userjs)。

## `PageScript`

`operation.scripts` 的一項。

| 屬性 | 型別 | 預設 | |
|---|---|---|---|
| `matches` | `string[]` | | 哪些網頁，[網址的樣式](manifest.md#網址的樣式)。路徑裡有 `?` 時連後面一起比 |
| `file` | `string` | | 插件裡的 JS 檔 |
| `runAt` | `'start' \| 'end' \| 'menu'` | `'start'` | 網頁的程式之前、內容載入後、使用者從選單按（只有附加腳本） |
| `frames` | `'main' \| 'all'` | `'main'` | `all` 包括 iframe |
| `includes` | `string[]?` | | 另外也要跑的網頁。萬用字元，或 `/正規表示式/`，比整個網址 |
| `excludes` | `string[]?` | | 不跑的網頁，寫法和 `includes` 一樣 |
| `excludeMatches` | `string[]?` | | 不跑的網頁，寫法和 `matches` 一樣 |
| `requires` | `string[]?` | | 先跑的檔案 |

## `host.post()`

```ts
host.post(data: any): void
```

把資料送到 [`message`](browser.md#message) 事件。要能轉成 JSON，最多 1 MB。

有 `operation.entry` 的插件自己的腳本才有，附加腳本沒有。

## 附加腳本

`type: "script"` 的插件沒有自己的畫面，跑在開放它的瀏覽器裡：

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

瀏覽器用 [`browser.attach`](manifest.md#browser) 開放。值是 `"*"`，或清單：`來源/id` 是一個插件，`來源/*` 是那個來源的全部。

| 屬性 | |
|---|---|
| `auto` | 直接跑 |
| `manual` | 使用者在「使用者腳本」選單勾選 |

```json
"attach": { "auto": ["official/wide-video"], "manual": "*" }
```

預裝的「網頁下載」是 `"manual": "*"`。
