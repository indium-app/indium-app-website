---
title: plugin.json
nav: `plugin.json`
description: 插件的宣告檔，放在插件資料夾的最上層。
---
# `plugin.json`

`plugin.json` 是插件的宣告。App 只讀這個檔案，就能知道插件叫什麼、什麼時候該呼叫它、要顯示哪些畫面，以及它可以做哪些事，不需要先執行插件的程式。

宣告的內容分成以下幾類：

- [處理的連結](#accepts)和[任務接受的內容](#parameters)：使用者貼上符合的連結時，App 會呼叫這個插件。
- [頁面和瀏覽器](#operation)：由 App 負責顯示。
- [設定的欄位和需要登入的網站](settings.md)：由 App 產生表單和登入視窗。
- [權限](permissions.md)：決定程式能使用哪些功能。
- [程式的檔名](#type)：App 依照它[啟動](runtime.md#啟動)程式。

```json
{
  "id": "photos",
  "name": "相簿",
  "version": "1.0.0",
  "apiVersion": "1.0.0",
  "type": "task",
  "operation": {
    "entry": "ui.js",
    "pages": [ { "id": "main", "title": "相簿", "entry": "ui/index.html" } ],
    "permissions": { "tasks": true }
  },
  "engine": {
    "entry": "engine.js",
    "accepts": { "urls": ["*://photos.example/album/*"] },
    "permissions": { "network": ["photos.example"] }
  },
  "settings": [ { "name": "quality", "title": "畫質", "type": "string" } ]
}
```

程式的部分寫在三個區段裡：`operation` 是 UI，`engine` 是 Task，`runtime` 是守護進程。插件只需要寫用得到的區段。

App 會忽略不認得的欄位。欄位的型別不正確時，插件不能安裝。

## 欄位

以下是最外層的欄位。

| 欄位 | 型別 | 說明 |
|---|---|---|
| `id` | `string` | 必填，插件的識別名稱。長度是 1–64 個字元，可以使用小寫英文字母、數字、`.`、`_`、`-`，開頭必須是英文字母或數字。上架之後不能更改 |
| `name` | `string` | 必填，插件的名稱 |
| `version` | `string` | 必填，插件的版本。由點分隔的數字組成，例如 `1.2.0` |
| `apiVersion` | `string`、`{ "min", "max" }` | 插件支援的 [API 版本](runtime.md#api-版本)。省略時是 `"1.0.0"` |
| `type` | `string` | 插件的[類型](#type)：`task`（預設）、`daemon` 或 `script` |
| `operation` | [`Operation`](#operation) | UI 的宣告 |
| `engine` | [`Engine`](#engine) | Task 的宣告 |
| `runtime` | [`Runtime`](#runtime) | 守護進程的宣告 |
| `settings`、`taskOptions`、`taskInfo` | [`Field[]`](settings.md#field) | [設定和任務的欄位](settings.md) |
| `accounts` | [`Account[]`](settings.md#accounts) | 需要登入的網站 |
| `author`、`summary`、`description` | `string` | 作者、一行的簡介，以及顯示在插件目錄上的詳細說明 |
| `homepage` | `string` | 插件的網站，必須是 https 網址 |
| `icon` | `string` | 插件的圖示，值是資料夾裡的檔名。圖片應為正方形，格式可以是 PNG、JPEG、GIF、WebP 或 ICO。圖示以 40×40 點顯示，邊長 120 像素以上才會清晰。超過 256 KB 的圖示不會顯示在插件目錄 |
| `minAppVersion` | `string` | 插件需要的最低 App 版本，由插件目錄檢查 |
| `language`、`defaultLanguage` | `string` | 宣告檔使用的語言和預設語言，見[多語言](locales.md) |
| `compat` | `string` | [相容格式](compat.md)，值是 `gopeed@2` 或 `userscript@1` |

## `type`

插件的類型決定要寫哪些區段，以及可以使用哪些 runtime。

| 值 | 使用的區段 | 可用的 runtime |
|---|---|---|
| `task` | `operation` 和 `engine`，可以只寫其中一個 | UI 使用 `js`；Task 使用 `js` 或 `wasm` |
| `daemon` | `runtime` | `js`、`wasm` 或 `linux` |
| `script` | `operation.scripts`。這類插件會[附加到其他插件的瀏覽器](scripts.md#附加腳本) | 在網頁裡執行 |

## `accepts`

`accepts` 說明插件處理哪些連結，寫在 [`engine`](#engine) 或 [`runtime`](#runtime) 裡。使用者貼上符合的連結時，App 會呼叫這個插件的 [`onAdd`](engine.md#engineonadd)。

| 欄位 | 型別 | 說明 |
|---|---|---|
| `urls` | `string[]` | [網址的樣式](#網址的樣式) |
| `extensions` | `string[]` | 網址路徑的副檔名，例如 `torrent` |
| `schemes` | `string[]` | 自訂的協定，例如 `ipfs` |

多個插件都符合同一個連結時，App 先選擇以 `urls` 符合的插件，其次是 `extensions`，最後是 `schemes`。符合的方式相同時，內建的插件優先，其餘依照來源的名稱和資料夾的名稱排列。

```json
"engine": {
  "accepts": {
    "urls": ["*://photos.example/album/*"],
    "extensions": ["torrent"],
    "schemes": ["ipfs"]
  }
}
```

### 網址的樣式

網址樣式的格式是 `<scheme>://<主機><路徑>`。

- scheme 寫成 `*` 時，代表 http 和 https。
- 主機寫成 `*.photos.example` 時，也包含 `photos.example` 本身。寫成 `*` 時代表所有主機。
- 路徑裡的 `*` 代表任意文字。App 只比對路徑，不比對 `?` 之後的部分。

## `parameters`

`parameters` 說明一個任務接受哪些內容，寫在 [`engine`](#engine) 或 [`runtime`](#runtime) 裡。

一個任務的來源只能是以下其中一種：一個或多個網址、一個檔案，或一個分頁。

| 值 | 說明 |
|---|---|
| `"url"` | 一個網址 |
| `"url[]"` | 可以包含多個網址。使用者一次貼上多行時，可以合併成一個任務 |
| `"method"`、`"headers"`、`"cookie"`、`"body"` | HTTP 請求的其他部分 |
| `"proxy"`、`"fingerprint"`、`"skipVerify"` | 代理、瀏覽器指紋和略過憑證檢查。沒有列出時，填寫了這些項目的請求不會交給這個插件 |
| `{ "file": string[] }` | [使用者選擇的檔案](files.md#pickedfile)。陣列的內容是副檔名，不包含點 |
| `"webview"` | 瀏覽器[轉移的分頁](types.md#分頁) |
| `"firewall"` | [任務的防火牆規則](daemon.md#任務的防火牆)。守護進程必須列出這一項 |

- 省略 `parameters` 時，預設值是 `["url", "method", "headers", "cookie", "body"]`。
- 沒有列出的項目不會出現在新增下載視窗，也不會交給程式。
- 只寫 `file` 或 `webview` 時，插件不接受網址。
- 使用表格以外的名稱時，插件不能安裝。

```json
"engine": {
  "entry": "engine.js",
  "parameters": ["url[]", "headers", "cookie", { "file": ["linklist"] }]
}
```

## `handles`

`handles` 說明下載期間使用者還能對任務做哪些操作，寫在 [`engine`](#engine) 或 [`runtime`](#runtime) 裡。使用者執行這些操作時，程式會收到 [`onUpdate`](engine.md#engineonupdate)。

| 值 | 說明 |
|---|---|
| `"leaveOut"` | 取消下載其中幾個檔案 |
| `"rename"` | 更改檔名 |
| `"again"` | 重新下載其中幾個檔案 |
| `"remove"` | 任務沒有執行時被刪除，程式也會收到 [`onStop`](engine.md#engineonstop) |

已經完成的檔案不需要宣告就能刪除和改名。

## `operation`

`operation` 是 [UI](ui.md) 的宣告，包含插件的頁面、瀏覽器和背後的程式。

| 欄位 | 型別 | 說明 |
|---|---|---|
| `env` | `'js' \| 'web'` | UI 的 runtime，預設是 `js`。`web` 表示只有頁面，沒有程式 |
| `entry` | `string` | 程式的檔名 |
| `pages` | [`Page[]`](#page) | 插件的頁面，第一個是主畫面 |
| `browser` | [`Browser`](#browser) | 插件的瀏覽器 |
| `scripts` | [`PageScript[]`](scripts.md#pagescript) | 在網頁裡執行的腳本 |
| `permissions` | [`Permissions`](permissions.md) | UI 需要的權限 |

### `Page`

`Page` 是插件的一個頁面。內容可以是插件裡的 HTML，也可以是一個網站。

| 欄位 | 型別 | 說明 |
|---|---|---|
| `id`、`title` | `string` | 頁面的識別名稱和標題 |
| `entry` | `string` | 插件裡的 HTML 檔。頁面用 [`/api/…`](ui.md#operationonrequest) 的請求和程式溝通 |
| `url` | `string` | 要顯示的網站，用來取代 `entry`。這種頁面沒有網址列和分頁，而且不能和 `browser` 一起使用 |

使用 `url` 的頁面，在下載、腳本和[事件](browser.md#事件)方面都和瀏覽器相同。網頁要前往 `web.navigate` 沒有列出的網站時，App 會詢問使用者是否用系統的瀏覽器打開。

```json
"operation": {
  "env": "web",
  "pages": [ { "id": "main", "title": "相簿", "url": "https://photos.example/" } ],
  "permissions": { "web": { "navigate": ["*.photos.example"] } }
}
```

### `Browser`

`Browser` 是插件的[瀏覽器](browser.md)。App 提供網址列和分頁，插件宣告首頁和工具列的按鈕。

| 欄位 | 型別 | 說明 |
|---|---|---|
| `title` | `string` | 瀏覽器的標題 |
| `home` | `string` | 新分頁打開的網頁 |
| `toolbar` | `object[]` | 工具列的按鈕，每個按鈕包含 `id`、`icon`（SF Symbols 的名稱）、`title` 和 `panel`。`panel` 是插件裡的 HTML，按下按鈕時從下方打開。沒有 `panel` 的按鈕會送出 [`toolbar`](browser.md#toolbar) 事件 |
| `attach` | `object` | 允許其他插件的[附加腳本](scripts.md#附加腳本)在這個瀏覽器裡執行 |

## `engine`

`engine` 是 [Task](engine.md) 的宣告。

| 欄位 | 型別 | 說明 |
|---|---|---|
| `env` | `'js' \| 'wasm'` | Task 的 runtime，預設是 `js` |
| `entry` | `string` | 程式的檔名 |
| `accepts` | [`Accepts`](#accepts) | 插件處理的連結。省略時，只接受插件自己的 UI 建立的任務，以及使用者在新增下載視窗指定這個插件的任務 |
| `parameters` | [`Parameter[]`](#parameters) | 一個任務接受的內容 |
| `newTask` | [`Field[]`](settings.md#field) | 在新增下載視窗顯示的欄位 |
| `handles` | `string[]` | [下載期間可以執行的操作](#handles) |
| `permissions` | [`Permissions`](permissions.md) | Task 需要的權限 |

## `runtime`

`runtime` 是[守護進程](daemon.md)的宣告。

| 欄位 | 型別 | 說明 |
|---|---|---|
| `env` | `'js' \| 'wasm' \| 'linux'` | 守護進程的 runtime，預設是 `js` |
| `entry` | `string` | 程式的檔名。`linux` 不使用這個欄位 |
| `accepts`、`parameters`、`newTask`、`handles` | | 和 [`engine`](#engine) 的欄位相同。`parameters` 必須包含 `firewall` |
| `pages`、`browser`、`scripts` | | 和 [`operation`](#operation) 的欄位相同 |
| `permissions` | [`Permissions`](permissions.md) | 守護進程需要的權限 |

[`linux`](linux.md) 另外有以下的欄位：

| 欄位 | 型別 | 說明 |
|---|---|---|
| `image` | `string` | 容器的映像。目前只支援 `alpine:3.22.8`，第一次使用時下載 |
| `overlay` | `string` | 插件裡的 zip 或 tar 檔，內容會覆蓋在映像上。程式放在這個檔案裡，而且必須有執行權限。裡面的資料夾不能和映像裡的連結同名 |
| `init`、`args` | `string`、`string[]` | 要執行的程式和它的參數 |
| `port` | `number` | 程式[監聽的 vsock 埠](linux.md#連線) |
| `volumes` | `string[]` | [更新後仍然保留](linux.md#檔案)的資料夾，寫成完整路徑。不能是 `/`，也不能在 `/indium`、`/proc`、`/sys`、`/dev`、`/tmp` 底下 |
| `devices` | `string[]` | 需要的裝置。`video` 是[影片編解碼](linux.md#影片編解碼) |
| `ui` | `object` | 設定 `serve: "runtime"` 時，頁面也由程式提供，`start` 是第一個頁面 |
