---
title: Runtime
nav: Runtime
description: 程式跑在哪裡。給的和拿的都一樣，只有接法不同。
---
# Runtime

| | [JavaScript](js.md) | [WASM](wasm.md) | [Linux](linux.md) |
|---|---|---|---|
| 可以寫 | UI、Task、守護進程 | Task、守護進程 | 守護進程 |
| 用在 | 大部分的插件 | 要大量計算，或已經有 Rust、Go 的程式庫 | 跑現成的 Linux 程式 |
| 速度 | 直譯 | 直譯，計算比 JS 快 | 模擬 CPU，最慢 |
| 記憶體 | 64 MB | 1 GB | 和 App 共用 |

不確定就用 JavaScript。

## 啟動

| | 宣告 | App 做的 | 之後怎麼說話 |
|---|---|---|---|
| [JS](js.md#接上-app) | `entry`：一個 JS 檔 | 執行一次，你在最外層註冊函式 | App 呼叫註冊的，你呼叫 `indium.*` |
| [WASM](wasm.md#接上-app) | `entry`：一個 component | 載入 | App 呼叫匯出的，你呼叫匯入的 |
| [Linux](linux.md#接上-app) | `image`、`overlay`、`init`、`port` | 開容器，執行 `init`，連到你聽的埠 | vsock 上一行一個 JSON，兩邊都能呼叫 |

什麼時候啟動和結束，看 [UI](ui.md#生命週期)、[Task](engine.md#生命週期)、[守護進程](daemon.md#生命週期)。

## 每一區怎麼接

| | JS | WASM | Linux |
|---|---|---|---|
| [畫面](screen.md#怎麼接) | `onRequest`、`indium.browser` | `daemon.request`、`browser.*` | JSON |
| [任務](task.md#怎麼接) | `onStart`、`indium.progress` | `engine.start`、`report.*` | JSON |
| [提問](prompt.md#怎麼接) | `indium.prompt` | `prompt.*` | JSON |
| [資料](storage.md#怎麼接) | `indium.settings`、`storage`、`jar` | `context`、`storage`、`jar` | `/indium/settings`、JSON |
| [網路](network.md#怎麼接) | `fetch`、`indium.net` | `http.fetch`、WASI | 系統的 socket、`http.fetch` |
| [檔案](files.md#怎麼接) | `indium.fs` | WASI | 一般的檔案 |
| [加速](media.md#怎麼接) | `indium.ffmpeg`、`crypto.subtle` | `media`、`crypto` | V4L2、CPU 的指令、`media` |
| [紀錄](#紀錄) | `indium.log()` | stdout、stderr、`log.write` | stdout、stderr、`log.write` |

## 介面

全部的函式寫在 [`Wasm/wit/indium.wit`](https://github.com/HuJK/indium-download-manager/blob/main/Wasm/wit/indium.wit)。手冊用 JS 寫簽名，下面標的「介面」是它在這個檔案裡的名稱：

| | `report.setFileName` 怎麼呼叫 |
|---|---|
| JS | `indium.setFileName(name)` |
| Rust | `report::set_file_name(&task, name)` |
| Go（WASM） | `indium_plugin_report.SetFileName(task, name)` |
| Linux | `{ "type": "call", "method": "report.setFileName", "params": { "task": …, "name": … } }` |

除了 JS，跟一個任務有關的都要給 `task`。`web`、`prompt` 不屬於任務時不用給，例如在 `engine.add` 裡。

## API 版本

```ts
indium.apiVersion: string
```

{{call context.apiVersion}}

App 的 API 版本，現在是 `1.0.0`。App 還是 alpha 版的時候固定是它；之後函式、事件、`plugin.json` 有更動時增加：

| | |
|---|---|
| 第一個數字 | 不相容的更動 |
| 第二個數字 | 增加了東西 |
| 第三個數字 | 修正 |

插件在 `plugin.json` 寫能用哪幾版：

| `apiVersion` | |
|---|---|
| `"1.2.0"` | 1.2.0 起的 1.x。沒寫是 `"1.0.0"` |
| `{ "min": "1.2.0", "max": "2.0.0" }` | 1.2.0 起的 1.x 和全部的 2.x。程式用 `indium.apiVersion` 分辨是哪一版 |

App 的版本不在範圍裡時不能安裝。已經安裝的不會執行，設定和資料會留著，更新到合的版本就恢復。

上架時不能寫比現在大的版本。第一個數字增加時，試過再加大 `max`。[相容格式](compat.md)不用寫。

## App 呼叫你的

{{called}}

Task 只有 `engine`，守護進程兩個都有。

`engine.start` 可以做到任務完成才結束，其他函式同時會被呼叫。提早結束也可以，程式會留著等下一個事件。它比 JS 多了 `folder`，任務資料夾的位置。

## 你的程式呼叫的

{{calls}}

`tasks`、`task`、`browser`、`tab` 只有守護進程能用。

## 紀錄

每個插件有一份，在插件設定頁最下面，留最近 300 筆。每筆有時間、誰寫的、等級和內容。

| 誰寫的 | 寫什麼 |
|---|---|
| 插件 | `log.write`、`console`、stdout、stderr。等級是 `debug`、`info`、`warn`、`error` |
| App | 沒接住的錯誤、程式意外結束的原因。多一個等級 `fatal` |

`fatal` 是執行這個插件時整個 App 閃退了，內容有當時的呼叫堆疊。下次啟動時 App 會停用這個插件並通知使用者，使用者可以再啟用。回報問題時請附上這一筆。

## 和 JS 不一樣的寫法

| | |
|---|---|
| `engine.add` 的回傳 | `"no"`、`"asIs"`、`{ "files": { "name", "files" } }`、`{ "needsLogin": { "account", "message" } }`、`{ "needsSettings": "…" }` |
| `report.state` | `"running"`、`"elsewhere"`、`"seeding"`、`"completed"`、`{ "failed": "…" }`、`{ "needsUser": "…" }`、`{ "needsLogin": { "account", "message" } }` |
| `engine.stop` 的 `reason` | `"pause"`、`"background"`、`{ "cancel": { "deleteFiles", "descriptor", "saved" } }` |
| 檔案 | 網址一定放在 `request` 裡，`origin` 也是 `request`；[代號](types.md#代號)放在 `ref` |
| 事件 | 種類是外層的名稱：`{ "message": { "data": … } }` |
| `prompt.web` | 回傳 `{ "page": … }`，或之前的答案 `{ "answer": … }`。看完用 `prompt.end` 關掉，`prompt.closed` 等使用者自己關 |
| `media` | 要看進度：`start` 拿到 `id`，一直呼叫 `next`，直到沒有東西 |
| `files.info` | 不給 `task` 是插件自己的資料夾 |
| `files.mount`、`files.unmount` | 只有 WASM 能用。Linux 用 [`mount`](linux.md#掛載) |
| `daemon.browser` 的回傳 | `false` 是不處理，和 JS 沒有註冊一樣；`openApp` 是能不能離開 |

## JSON

Linux 用的。WIT 的型別這樣寫：

| WIT | JSON |
|---|---|
| 名稱 | 改成 camelCase：`set-file-name` 是 `setFileName` |
| `record` | 物件。沒有的 `option` 不寫 |
| `variant` | 名稱，有內容的是 `{ "名稱": 內容 }` |
| `list<tuple<string, T>>` | 物件 |
| `list<u8>` | base64 |
| `any` | 值本身 |

錯誤是 `{ name, message }`，`name` 和 JS 的一樣。`MessageError` 的訊息照原文給使用者看。

## handle 變成原生的物件

[handle](types.md#handle) 的操作每種 runtime 都能用。各 runtime 另外有自己習慣的樣子，用不用都可以，效果一樣：

| | JS | WASM | Linux |
|---|---|---|---|
| `page`、`tab`、`task`、`subtask` | 有方法的物件：`page.navigate(url)` | 函式：`page::navigate(id, …)` | JSON |
| `file` | 瀏覽器的 [`File`](https://developer.mozilla.org/docs/Web/API/File) | | |
| `file`、`folder` 掛載 | [`indium.fs.mount(handle)`](files.md#fsmount) | [`files.mount(id)`](wasm.md#檔案) | [`mount -t indium`](linux.md#掛載) |

掛載之後就是一般的檔案和資料夾，兩邊寫的東西互相馬上看得到。檔案唯讀；資料夾看使用者給了什麼。

| 操作的錯誤 | 掛載後 |
|---|---|
| `NotFoundError` | `ENOENT` |
| `NotAllowedError`：唯讀 | `EROFS`，WASM 是 `not-permitted` |
| `TypeError`：[放不下的名稱](files.md#檔名) | `EINVAL`、`EILSEQ`、`ENAMETOOLONG`，WASM 是 `invalid` |
| `InvalidStateError` | `ENXIO`、`ENOENT`、`EIO` |
