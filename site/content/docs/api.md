---
title: JavaScript API
description: indium 物件的每一個函式、事件，以及執行環境有哪些標準功能。
---
# JavaScript API

插件的 JS 裡有一個全域的 `indium`。每個函式用在哪裡，看它的說明；沒有權限時會丟錯誤。

## 註冊

| 函式 | 用在 | 說明 |
|---|---|---|
| `indium.operation.onResolve(fn)` | 操作邏輯 | [解析連結](resolve.md) |
| `indium.operation.onRequest(fn)` | 操作邏輯、守護進程 | [回答畫面的請求](ui.md#回答請求) |
| `indium.on(事件, fn)` | 操作邏輯 | [事件](#事件) |
| `indium.engine.onStart`、`onTransfer`、`onUpdate`、`onStop` | 引擎、守護進程 | [引擎的事件](engine.md#事件) |
| `indium.daemon.onTasks`、`onAdd` | 守護進程 | [守護進程](daemon.md) |
| `indium.tasks.onAnswer(fn)` | 守護進程、操作邏輯 | 上次沒等到的答案 |

## 任務

| 函式 | 說明 |
|---|---|
| `indium.tasks.create({ name, files, folder, engine, origin, request })` | [建立任務](ui.md#建立任務)。`origin` 是來源網頁，相對的網址接在它後面 |
| `indium.tasks.mine()` | 這個插件的任務：`id`、`title`、`state`、`received`、`expected`、`engine` |
| `indium.tasks.handle(id)` | 守護進程拿回自己管的任務，見[一直加檔案的任務](daemon.md#一直加檔案的任務) |

## 引擎的回報

`indium.progress`、`indium.files`、`indium.state`、`indium.save`，見[回報](engine.md#回報)。守護進程用 `indium.task(id)` 底下的同名函式。

| 函式 | 說明 |
|---|---|
| `await indium.transfer({ request, file })` | 委託傳輸，回傳代號。`request` 是網址或 `{ url, method, headers, body, cookies }`；`file` 是任務資料夾裡的檔名 |
| `indium.cancelTransfer(id)` | 取消 |

`progress` 可以給 `received`、`expected`、`rate`（每秒位元組）、`phase`（正在做什麼）、`info`（`taskInfo` 欄位的值）。

## 檔案

`indium.fs`，只碰得到自己的資料夾。引擎和守護進程才有。都是同步的，路徑是相對的。

| 函式 | 說明 |
|---|---|
| `writeText(路徑, 文字)`、`appendText` | 寫、接在後面 |
| `readText(路徑)` | |
| `writeBase64(路徑, base64)`、`appendBase64` | 二進位資料 |
| `readBase64(路徑, 開始, 長度)` | 一次最多 16 MB。後兩個不寫就讀整個檔案 |
| `size`、`exists`、`remove` | |
| `move(從, 到)` | |
| `list()` | 所有檔案的路徑 |

## 儲存

`indium.storage`：`get(名稱)`、`set(名稱, 文字)`、`remove(名稱)`、`keys()`。同步的，值是文字，物件請自己 `JSON.stringify`。需要權限 `storage`。

`indium.settings`：使用者在設定頁填的值。每次啟動時讀一次。

## 登入

需要 `cookies` 不是 `none`。

| 函式 | 說明 |
|---|---|
| `indium.needsLogin(帳號?, 訊息?)`、`indium.needsSettings(訊息?)` | 從 `onResolve` 回傳 |
| `fetch(url, { credentials: 'jar' })` | 帶上登入 |
| `await indium.jar.has(主機, 名稱)` | 有沒有這個 cookie |
| `await indium.jar.clear()` | 清掉登入 |
| `await indium.jar.save(名稱)`、`load`、`remove`、`list()` | 存好幾份登入狀態 |

## 瀏覽器

宣告了 `browser` 才有。

| 函式 | 說明 |
|---|---|
| `indium.browser.tabs()` | 所有分頁 |
| `indium.browser.open({ url, active })` | 開新分頁 |
| `indium.browser.present()` | 讓瀏覽器回到前面。插件畫面開著時才行 |
| `indium.browser.setBadge(按鈕, 文字)` | 按鈕上的數字，最多 4 個字 |
| `indium.browser.openPanel(按鈕)`、`closePanel()` | |
| `indium.browser.backgroundRoute({ timeout })` | 下一次換頁由 Indium 在背景抓，適合一定會變成下載的連結 |

分頁物件有 `id`、`url`、`title`、`loading`、`active`、`progress`，以及這些函式（都回傳 Promise）：
`navigate(url)`、`reload()`、`back()`、`forward()`、`stop()`、`activate()`、`close()`、`state()`（最新的狀態）、
`requests()`（找到的媒體）、`evaluate(函式, 參數)`。

## 事件

用 `indium.on(名稱, fn)`。瀏覽器的事件會叫醒操作邏輯。

| 事件 | 什麼時候 | 內容 |
|---|---|---|
| `tabCreated` | 開了新分頁 | `tab`、`reason`（`user`、`window`、`link`、`plugin`）、`opener` |
| `tabClosed`、`tabActivated` | 關掉、切換 | `tab`；關掉時還有 `by` |
| `navigation` | 網頁載入完成或失敗 | `tab`、`state`（`finished`、`failed`）、`error` |
| `toolbar` | 按了沒有面板的按鈕 | `button`、`tab` |
| `menu` | 按了長按選單裡自己的項目 | `item`、`url`、`tab` |
| `message` | 網頁裡的程式呼叫 `host.post` | `data`、`url`、`mainFrame`、`tab` |
| `download` | 攔到下載，而且宣告的是 `event` | `ref`、`url`、`method`、`by`、`response`（名稱、大小、類型）、`can`、`tab` |
| `sniff` | 找到媒體 | `ref`、`media`、`url`、`response`、`tab` |
| `task` | 自己的任務換了狀態 | `task`，和 `mine()` 一樣；刪掉時 `state` 是 `removed`。只送給正在跑的程式 |

## 其他

- `MessageError`：丟出它，訊息會原文顯示給使用者。
- `indium.log(…)`、`console.log(…)`：寫進插件的紀錄，留最近 300 行。

## 執行環境

QuickJS，支援新的 JS 語法。沒有 DOM，也沒有 Node 的模組；要用套件請先打包成一個檔案。

有這些標準功能：`fetch`、`XMLHttpRequest`、`URL`、`URLSearchParams`、`Headers`、`Request`、`Response`、`Blob`、`File`、`FormData`、
`ReadableStream`、`TextEncoder`、`TextDecoder`、`atob`、`btoa`、`AbortController`、`setTimeout`、`setInterval`、`structuredClone`、
`crypto.getRandomValues`、`crypto.subtle.digest`（SHA-1、256、384、512）。

- 記憶體最多 64 MB。連續算超過 60 秒會被中斷。
- `fetch` 不帶任何 cookie，除非寫 `credentials: 'jar'`。它會把整個回應收完才交給你，所以大檔案請用委託傳輸。
