---
title: 介面
nav: 介面
description: WASM 和 Linux 程式用的函式：和 indium.* 對照、JSON 的寫法。
---
# 介面

| | |
|---|---|
| 可用 | [WASM](wasm.md)、[Linux](linux.md) |
| 定義 | [`Wasm/wit/indium.wit`](https://github.com/HuJK/indium-download-manager/blob/main/Wasm/wit/indium.wit) |

每種環境的函式都一樣，全部寫在 `indium.wit`。JS 的 `indium.*` 是同一批函式，換成 JS 習慣的樣子。

WASM 直接用這個檔案產生型別。Linux 用名稱呼叫，例如 `report.setFileName`，參數是 [JSON](#json)。

## 程式呼叫的

| 介面 | 對應 | |
|---|---|---|
| `log` | [`indium.log`](runtime.md#log) | |
| `context` | [`indium.settings`](settings.md)、[`languages`、`language`、`texts`](locales.md) | |
| `report` | [回報](report.md) | |
| `subtasks` | [子任務](subtasks.md) | |
| `web` | [網頁](web.md) | 打開和列出網頁 |
| `page`、`file`、`folder`、`subtask` | [handle](handle.md) 的操作 | 第一個參數是 `id` |
| `prompt` | [提問](prompt.md) | |
| `storage` | [`indium.storage`](storage.md) | |
| `files` | [`indium.fs.info()`](fs.md#info) | 不給 `task` 是插件自己的資料夾。讀寫檔案用 WASI 或 Linux 的方式。`mount` 只有 [WASM](wasm.md#檔案) 能用 |
| `crypto` | [`crypto.subtle`](runtime.md#加密) | `digest`、`hmac`、`encrypt`、`decrypt`，金鑰直接給 |
| `jar` | [`indium.jar`](accounts.md) | |
| `media` | [FFmpeg](media.md) | 要看進度：`start` 拿到 `id`，一直呼叫 `next`，直到沒有東西 |
| `http` | [`fetch`](fetch.md) | |
| `tasks`、`task` | [`indium.tasks`](tasks.md)、[`TaskHandle`](tasks.md#taskhandle) | 只有守護進程 |
| `browser`、`tab` | [`indium.browser`](browser.md)、[`Tab`](browser.md#tab) | 只有守護進程 |

跟一個任務有關的都要給 `task`。`web`、`prompt` 不屬於任務時不用給，例如在 `engine.add` 裡。

## App 呼叫的

| 函式 | 對應 |
|---|---|
| `engine.add` | [`onAdd`](engine.md#onadd) |
| `engine.start` | [`onStart`](engine.md#onstart)，多了 `folder`，任務資料夾的位置 |
| `engine.update`、`child`、`page`、`priority`、`stop` | [`onUpdate`](engine.md#onupdate)、[`onChild`](engine.md#onchild)、[`onPage`](engine.md#onpage)、[`onPriority`](engine.md#onpriority)、[`onStop`](engine.md#onstop) |
| `engine.settings` | [`settings`](events.md#settings) 事件 |
| `daemon.tasks` | [`onTasks`](daemon.md#ontasks) |
| `daemon.request` | [`onRequest`](operation.md#onrequest) |
| `daemon.task` | [`task`](events.md#task) 事件 |
| `daemon.browser` | 瀏覽器的[事件](events.md) |
| `daemon.answer` | [`onAnswer`](tasks.md#onanswer) |

`engine.start` 可以做到任務完成才結束，其他函式同時會被呼叫。提早結束也可以，程式會留著等下一個事件。

## 和 JS 不一樣的寫法

| | |
|---|---|
| `engine.add` 的回傳 | `"no"`、`"asIs"`、`{ "files": { "name", "files" } }`、`{ "needsLogin": { "account", "message" } }`、`{ "needsSettings": "…" }` |
| `report.state` | `"running"`、`"seeding"`、`"completed"`、`{ "failed": "…" }`、`{ "needsUser": "…" }`、`{ "needsLogin": { "account", "message" } }` |
| 檔案 | 網址一定放在 `request` 裡；[代號](types.md#代號)放在 `ref` |
| 事件 | 種類是外層的名稱：`{ "message": { "data": … } }` |
| `prompt.web` | 回傳 `{ "page": … }`，或之前的答案 `{ "answer": … }`。看完用 `prompt.end` 關掉，`prompt.closed` 等使用者自己關 |
| `daemon.browser` 的回傳 | `false` 是不處理，和 JS 沒有註冊一樣；`openApp` 是能不能離開 |

## JSON

| WIT | JSON |
|---|---|
| 名稱 | 改成 camelCase：`set-file-name` 是 `setFileName` |
| `record` | 物件。沒有的 `option` 不寫 |
| `variant` | 名稱，有內容的是 `{ "名稱": 內容 }` |
| `list<tuple<string, T>>` | 物件 |
| `list<u8>` | base64 |
| `any` | 值本身 |

## 錯誤

`{ name, message }`，`name` 和 JS 的一樣。`MessageError` 的訊息照原文給使用者看。
