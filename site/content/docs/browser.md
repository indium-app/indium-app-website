---
title: 瀏覽器
description: 給插件一個瀏覽器：分頁、工具列按鈕、放進網頁的程式、接手下載、嗅探影片。
---
# 瀏覽器

宣告 `operation.browser`，插件就有一個由 Indium 畫的瀏覽器：網址列、分頁、下載數都是現成的，你只要加自己的部分。

{{file examples/pictures/plugin.json}}

{{file examples/pictures/count.js}}

{{file examples/pictures/operation.js}}

## `browser` 的欄位

| 欄位 | 說明 |
|---|---|
| `title` | 瀏覽器的名稱 |
| `home` | 新分頁的第一頁 |
| `toolbar` | 工具列的按鈕：`id`、`icon`（SF Symbols 的名稱）、`title`、`panel` |
| `attach` | 開放別人的附加腳本：`{ "auto": …, "manual": … }`，值是 `"*"` 或插件 id 的清單。沒寫就不開放 |

按鈕有 `panel`（插件裡的 HTML 檔）時，按了從下面打開那一頁，用法和[自己的網頁](ui.md)相同；沒有就送 `toolbar` 事件。

只能到 `permissions.web.navigate` 列的網站。

## 網頁上的下載

網頁觸發的下載，和使用者長按選的「下載連結」，都由 Indium 接手，cookie 和 Referer 會一起帶上。怎麼處理寫在 `permissions.web.downloads`：

| 值 | 行為 |
|---|---|
| `on`（預設） | 打開新增下載視窗。使用者取消，內容就照常交給網頁 |
| `event` | 先送 `download` 事件給操作邏輯 |
| `off` | 不下載 |

`page` 是網頁自己觸發的，`user` 是使用者長按選的，可以分開設。`linkMenu: ["download"]` 才會有「下載連結」；
自己的項目寫成 `{ "id": "save", "title": "加到清單" }`，按了送 `menu` 事件。

```js
indium.on('download', async (e) => {
  if (e.response.type === 'application/pdf') return false; // 不是下載，讓網頁自己顯示
  // 其他：照常問使用者。也可以自己建立任務：
  // await indium.tasks.create({ files: [{ ref: e.ref, name: '新名字.zip' }] });
});
```

`ref` 是這個請求的代號。插件看不到裡面的 cookie，交給 `tasks.create` 時由 Indium 換回原本的請求。要在 10 秒內回答。

## 放進網頁的程式

`scripts` 列出的程式會放進符合的網頁：

| 欄位 | 說明 |
|---|---|
| `matches` | 哪些網頁，格式和 `accepts.urls` 一樣；路徑裡有 `?` 時會連 `?` 後面一起比 |
| `file` | 插件裡的 JS 檔 |
| `runAt` | `start`（預設，網頁自己的程式之前）或 `end`（內容載入後） |
| `frames` | `main`（預設）或 `all`（包括 iframe） |
| `includes`、`excludes`、`excludeMatches` | 更細的條件：萬用字元或 `/正規表示式/` |
| `requires` | 先跑的檔案，在同一個範圍 |

- 它碰得到網頁的內容，但和網頁自己的 JS 分開，看不到對方的變數。要在同一個環境，權限寫 `web.script: "page"`。
- 用 `host.post(資料)` 把資料交給操作邏輯，操作邏輯收到 `message` 事件。資料要能轉成 JSON，最多 1 MB。
- 使用者看得到網頁的登入內容，你的程式也看得到。只拿需要的。

## 找出影片和音訊

`permissions.web.sniff` 列出想找的：`hls`、`dash`、`video`、`audio`，或 `all`。網頁載入這些東西時，操作邏輯收到 `sniff` 事件：

```js
indium.on('sniff', async (e) => {
  indium.log(e.media, e.url);      // 'hls' https://…/index.m3u8
  await indium.browser.setBadge('media', '1');
});

// 使用者按了以後，用代號建立任務
const [found] = await tab.requests();
await indium.tasks.create({ files: [{ ref: found.ref }] });
```

`tab.requests()` 列出這個分頁找到的，代號到分頁關掉前都能用。

## 操作瀏覽器

`indium.browser` 和分頁物件的方法在 [JavaScript API](api.md#瀏覽器)，所有事件也在那裡。

`tab.evaluate(函式, 參數)` 在網頁裡執行一段程式並拿回結果。函式是轉成文字送過去的，所以看不到外面的變數，要用就從參數傳。

## 只有一個網站

只想包裝一個網站，不需要網址列和分頁時，把主畫面寫成網址：

```json
"operation": {
  "env": "web",
  "pages": [ { "id": "main", "title": "相簿", "url": "https://photos.example/" } ],
  "permissions": { "web": { "navigate": ["*.photos.example"], "downloads": { "page": "on" } } }
}
```

其他功能（`scripts`、下載、嗅探、事件）都一樣，只有這些不同：

- 不能同時寫 `browser`，也不能用 `indium.browser.open()`。
- 網站開的彈出視窗會蓋在原本的頁面上，關掉就回來。
- 連到 `navigate` 以外的網站時，會問使用者要不要用系統的瀏覽器打開。
- 不能讓別人的附加腳本進來。
