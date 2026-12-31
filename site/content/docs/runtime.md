---
title: Runtime
nav: Runtime
description: 執行插件程式的環境。JavaScript、WASM 和 Linux 使用相同的介面，只有呼叫的方式不同。
---
# Runtime

runtime 是執行插件程式的環境。App 提供三種 runtime，它們和 App 之間往來的內容相同，差別只在呼叫的方式、執行速度和適合的用途。

| | [JavaScript](js.md) | [WASM](wasm.md) | [Linux](linux.md) |
|---|---|---|---|
| 可以撰寫的程式 | UI、Task、守護進程 | Task、守護進程 | 守護進程 |
| 適合的用途 | 大部分的插件 | 需要大量計算，或已經有 Rust、Go 的程式庫 | 執行現成的 Linux 程式 |
| 執行速度 | 直譯執行 | 直譯執行，計算比 JavaScript 快 | 模擬 CPU，速度最慢 |
| 記憶體上限 | 64 MB | 1 GB | 和 App 共用 |

沒有特別的需求時，建議使用 JavaScript。

## 啟動

App 依照宣告啟動程式。三種 runtime 啟動的步驟和之後溝通的方式如下：

| runtime | 宣告 | App 執行的步驟 | 之後的溝通方式 |
|---|---|---|---|
| [JS](js.md#和-app-溝通) | `entry` 是一個 JavaScript 檔 | 執行檔案一次，程式在最外層註冊函式 | App 呼叫註冊的函式，程式呼叫 `indium.*` |
| [WASM](wasm.md#和-app-溝通) | `entry` 是一個 component | 載入 component | App 呼叫匯出的函式，程式呼叫匯入的函式 |
| [Linux](linux.md#和-app-溝通) | `image`、`overlay`、`init`、`port` | 啟動容器，執行 `init`，並連到程式監聽的埠 | 在 vsock 連線上，每行傳送一個 JSON，雙方都可以呼叫對方 |

程式啟動和結束的時機，見 [UI](ui.md#生命週期)、[Task](engine.md#生命週期) 和[守護進程](daemon.md#生命週期)的生命週期。

## 各部分的串接方式

| 部分 | JS | WASM | Linux |
|---|---|---|---|
| [畫面](screen.md#串接方式) | `onRequest`、`indium.browser` | `daemon.request`、`browser.*` | JSON |
| [任務](task.md#串接方式) | `onStart`、`indium.progress` | `engine.start`、`report.*` | JSON |
| [提問](prompt.md#串接方式) | `indium.prompt` | `prompt.*` | JSON |
| [資料](storage.md#串接方式) | `indium.settings`、`storage`、`jar` | `context`、`storage`、`jar` | `/indium/settings`、JSON |
| [網路](network.md#串接方式) | `fetch`、`indium.net` | `http.fetch`、WASI | 系統的 socket、`http.fetch` |
| [檔案](files.md#串接方式) | `indium.fs` | WASI | 一般的檔案 |
| [加速](media.md#串接方式) | `indium.ffmpeg`、`crypto.subtle` | `media`、`crypto` | V4L2、CPU 的指令、`media` |
| [紀錄](#紀錄) | `indium.log()` | stdout、stderr、`log.write` | stdout、stderr、`log.write` |

## 介面

所有函式的定義都在 [`Wasm/wit/indium.wit`](https://github.com/HuJK/indium-download-manager/blob/main/Wasm/wit/indium.wit)。手冊以 JavaScript 的形式說明函式，並在簽名下方的「介面」列出該函式在這個檔案裡的名稱。

以 `report.setFileName` 為例，各種 runtime 的寫法如下：

| runtime | 寫法 |
|---|---|
| JS | `indium.setFileName(name)` |
| Rust | `report::set_file_name(&task, name)` |
| Go（WASM） | `indium_plugin_report.SetFileName(task, name)` |
| Linux | `{ "type": "call", "method": "report.setFileName", "params": { "task": …, "name": … } }` |

在 JavaScript 以外的 runtime，和任務有關的函式都需要提供 `task`。`web` 和 `prompt` 不屬於任何任務時可以省略，例如在 `engine.add` 裡。

## API 版本

```ts
indium.apiVersion: string
```

{{call context.apiVersion}}

App 提供的 API 版本，目前是 `1.0.0`。App 的版本仍是 0.x 時，API 版本固定不變。之後函式、事件或 `plugin.json` 有更動時，依照以下的規則增加：

| 數字 | 增加的時機 |
|---|---|
| 第一個數字 | 有不相容的更動 |
| 第二個數字 | 增加了新的功能 |
| 第三個數字 | 修正錯誤 |

插件在 `plugin.json` 的 `apiVersion` 宣告支援的版本：

| `apiVersion` | 支援的版本 |
|---|---|
| `"1.2.0"` | 1.2.0 以上的 1.x 版本。省略時是 `"1.0.0"` |
| `{ "min": "1.2.0", "max": "2.0.0" }` | 1.2.0 以上的 1.x 版本，以及所有的 2.x 版本。程式可以用 `indium.apiVersion` 判斷目前的版本 |

App 的 API 版本不在支援的範圍時，插件不能安裝。已經安裝的插件會停止執行，但設定和資料仍然保留，更新到支援的版本後就會恢復。

上架時，宣告的版本不能超過目前的 API 版本。第一個數字增加之後，應該先測試插件，再提高 `max`。[相容格式](compat.md)的插件不需要宣告。

## App 呼叫的函式

下表列出 App 會呼叫的所有函式，每個名稱都連到對應的說明。

{{called}}

Task 只需要提供 `engine` 的函式，守護進程兩組都需要。

`engine.start` 可以執行到任務完成才結束，這段期間 App 仍會呼叫其他函式。它也可以提早結束，程式會繼續等待下一個事件。和 JavaScript 相比，它的參數多了 `folder`，也就是任務資料夾的位置。

## 程式呼叫的函式

下表列出程式可以呼叫的所有函式。

{{calls}}

`tasks`、`task`、`browser` 和 `tab` 只有守護進程可以使用。

## 紀錄

每個插件有一份紀錄，位於插件設定頁的最下方，保留最近的 300 筆。每筆紀錄包含時間、來源、等級和內容。

| 來源 | 內容 |
|---|---|
| 插件 | `log.write`、`console`、stdout 和 stderr 的輸出。等級是 `debug`、`info`、`warn` 或 `error` |
| App | 程式沒有處理的錯誤，以及程式意外結束的原因。另外有 `fatal` 等級 |

`fatal` 表示執行這個插件時，整個 App 意外結束，內容包含當時的呼叫堆疊。App 下次啟動時會停用這個插件，並通知使用者。使用者可以重新啟用。回報問題時，請附上這一筆紀錄。

## 和 JS 的差異

WASM 和 Linux 使用的資料格式，和 JavaScript 有以下的差異：

| 項目 | WASM 和 Linux 的寫法 |
|---|---|
| `engine.add` 的回傳值 | `"no"`、`"asIs"`、`{ "files": { "name", "files" } }`、`{ "needsLogin": { "account", "message" } }`、`{ "needsSettings": "…" }` |
| `report.state` | `"running"`、`"elsewhere"`、`"seeding"`、`"completed"`、`{ "failed": "…" }`、`{ "needsUser": "…" }`、`{ "needsLogin": { "account", "message" } }` |
| `engine.stop` 的 `reason` | `"pause"`、`"background"`、`{ "cancel": { "deleteFiles", "descriptor", "saved" } }` |
| 檔案 | 網址必須放在 `request` 裡，`origin` 也是一個 `request`。[代號](types.md#代號)放在 `ref` |
| 事件 | 種類是外層的名稱，例如 `{ "message": { "data": … } }` |
| `prompt.web` | 回傳 `{ "page": … }`，或先前的答案 `{ "answer": … }`。完成後用 `prompt.end` 關閉網站，`prompt.closed` 則會等待使用者自行關閉 |
| `media` | 需要進度時，先用 `start` 取得 `id`，再重複呼叫 `next`，直到沒有回傳內容 |
| `files.info` | 省略 `task` 時，對象是插件自己的資料夾 |
| `files.mount`、`files.unmount` | 只有 WASM 可以使用。Linux 使用 [`mount`](linux.md#掛載) |
| `daemon.browser` 的回傳值 | `false` 表示不處理，等同 JavaScript 沒有註冊該事件。事件是 `openApp` 時，回傳值表示能否離開網頁 |

## JSON

Linux 以 JSON 傳送資料。WIT 的型別依照以下的規則對應到 JSON：

| WIT | JSON |
|---|---|
| 名稱 | 轉換成 camelCase，例如 `set-file-name` 寫成 `setFileName` |
| `record` | 物件。沒有值的 `option` 不寫 |
| `variant` | 名稱的文字。有內容時寫成 `{ "名稱": 內容 }` |
| `list<tuple<string, T>>` | 物件 |
| `list<u8>` | base64 文字 |
| `any` | 值本身 |

錯誤的格式是 `{ name, message }`，`name` 和 JavaScript 的錯誤名稱相同。`MessageError` 的訊息會原樣顯示給使用者。

## handle 和原生物件

[handle](types.md#handle) 的操作在每種 runtime 都可以使用。各種 runtime 另外提供比較習慣的形式，兩種方式的結果相同：

| handle | JS | WASM | Linux |
|---|---|---|---|
| `page`、`tab`、`task`、`subtask` | 有方法的物件，例如 `page.navigate(url)` | 函式，例如 `page::navigate(id, …)` | JSON |
| `file` | 瀏覽器的 [`File`](https://developer.mozilla.org/docs/Web/API/File) 物件 | | |
| 掛載 `file` 和 `folder` | [`indium.fs.mount(handle)`](files.md#fsmount) | [`files.mount(id)`](wasm.md#檔案) | [`mount -t indium`](linux.md#掛載) |

掛載之後，程式可以用一般的檔案函式存取。經由 handle 和經由掛載寫入的內容，雙方都能立即看到。檔案是唯讀的，資料夾能否寫入則由使用者的授權決定。

操作失敗時，兩種方式的錯誤對應如下：

| 操作的錯誤 | 掛載後的錯誤 |
|---|---|
| `NotFoundError` | `ENOENT` |
| `NotAllowedError`（唯讀） | `EROFS`，WASM 是 `not-permitted` |
| `TypeError`（[磁碟不支援的名稱](files.md#檔名)） | `EINVAL`、`EILSEQ`、`ENAMETOOLONG`，WASM 是 `invalid` |
| `InvalidStateError` | `ENXIO`、`ENOENT`、`EIO` |
