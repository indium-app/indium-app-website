---
title: 操作畫面
description: 用 HTML 做插件自己的畫面，用 /api/ 請操作邏輯做事，用 indium.tasks.create 建立任務。
---
# 操作畫面

插件可以有自己的畫面，使用者在「插件」分頁按「執行」就會打開。畫面有三種：

| 種類 | 怎麼寫 | 適合 |
|---|---|---|
| 自己的網頁 | `pages` 寫 `entry` | 搜尋、清單、工具（這一頁） |
| 一個網站 | `pages` 寫 `url` | 直接用某個網站的畫面，見[瀏覽器](browser.md#只有一個網站) |
| 有分頁的瀏覽器 | `browser` | 讓使用者到處逛，見[瀏覽器](browser.md) |

## 網頁和操作邏輯

自己的網頁是放在插件資料夾裡的 HTML、CSS、JS。**網頁自己不能連網，也叫不到 `indium`。** 要做事就用 `fetch('/api/…')` 請操作邏輯做：

```
網頁  ──fetch('/api/download')──▶  操作邏輯（operation.js）──▶ 連網、建立任務、存資料
```

這樣分開，網頁裡就算混進別人的內容，也拿不到插件的權限。

{{file examples/bookmarks/plugin.json}}

{{file examples/bookmarks/operation.js}}

{{file examples/bookmarks/ui/index.html}}

## 回答請求

`onRequest` 收到的 `req`：

| 欄位 | 說明 |
|---|---|
| `method`、`path`、`query`、`headers` | `path` 從 `/api/` 開始；`query` 是 `?` 後面的文字 |
| `body`、`json()` | 文字內容；`json()` 直接解析 |
| `bodyBase64` | 內容不是文字時 |

可以回傳：

- 一個普通的值：當成 JSON，狀態碼 200。
- `{ status, headers, body }`：`body` 是物件就送 JSON。
- `{ bodyBase64, headers }`：圖片之類的內容。

丟出錯誤是狀態碼 500，內容是 `{ "error": "訊息" }`。

操作邏輯在第一個請求時啟動，之後的請求由同一份回答，所以全域變數會留著；兩分鐘沒事就結束。要留久一點的放 `indium.storage`。

## 建立任務

```js
const task = await indium.tasks.create({
  name: '相簿',                              // 資料夾或檔案的名稱
  files: ['https://…/1.jpg', { name: '2.jpg', request: { url: '…' } }],
  folder: true,                             // 沒寫：好幾個檔案才是資料夾
});
```

- 要有權限 `tasks`。`files` 的格式和[解析連結](resolve.md#檔案)一樣。
- **一定會先打開新增下載視窗**，使用者可以改名稱、換資料夾，也可以取消。取消時回傳 `null`。
- App 不在前景時會失敗。
- 成功時回傳 `{ id, managed }`。只有[守護進程](daemon.md#一直加檔案的任務)的 `managed` 會是 `true`。

`indium.tasks.mine()` 列出這個插件的任務和進度。`indium.on('task', …)` 在任務換狀態時通知。

## 網頁的限制

- 只能載入插件資料夾裡的檔案，不能載入外面的程式、字型或圖片。圖片可以請操作邏輯抓，用 `bodyBase64` 回。
- 不能離開自己的頁面，也不能開新視窗。
- 要記住的東西請操作邏輯存到 `indium.storage`。
- 畫面有深色和淺色，請加上 `color-scheme: light dark`。
