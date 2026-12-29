---
title: plugin.json
nav: `plugin.json`
description: 宣告：你是誰、認得什麼、能做什麼。放在插件資料夾的最上層。
---
# `plugin.json`

| 你給 | 你拿到 |
|---|---|
| [認得哪些連結](#accepts)、[收什麼](#parameters) | 使用者貼上時，App 來問你 |
| [頁面、瀏覽器](#operation) | App 替你顯示 |
| [設定的欄位、要登入的網站](settings.md) | App 畫好表單和登入視窗 |
| [權限](permissions.md) | 能用的功能 |
| [程式的檔名](#type) | App 替你[啟動](runtime.md#啟動) |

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

`operation` 是 UI，`engine` 是 Task，`runtime` 是守護進程。只寫用到的。

不認得的欄位會被忽略。型別不對的不能安裝。

## 欄位

| 欄位 | 型別 | |
|---|---|---|
| `id` | `string` | 必填。1–64 個小寫英文、數字、`.`、`_`、`-`，開頭是英文或數字。上架後不能改 |
| `name` | `string` | 必填 |
| `version` | `string` | 必填。用點分隔的數字，例如 `1.2.0` |
| `apiVersion` | `string`、`{ "min", "max" }` | 能用的 [API 版本](runtime.md#api-版本)。沒寫是 `"1.0.0"` |
| `type` | `string` | [`task`（預設）、`daemon`、`script`](#type) |
| `operation` | [`Operation`](#operation) | UI |
| `engine` | [`Engine`](#engine) | Task |
| `runtime` | [`Runtime`](#runtime) | 守護進程 |
| `settings`、`taskOptions`、`taskInfo` | [`Field[]`](settings.md#field) | [設定和任務的欄位](settings.md) |
| `accounts` | [`Account[]`](settings.md#accounts) | 登入的網站 |
| `author`、`summary`、`description` | `string` | 作者、一行說明、插件目錄上的長說明 |
| `homepage` | `string` | https 網址 |
| `icon` | `string` | 插件裡的圖檔，正方形，PNG、JPEG、GIF、WebP 或 ICO。顯示成 40×40 點，120 像素以上才清楚。超過 256 KB 的不會出現在插件目錄 |
| `minAppVersion` | `string` | 需要的 App 版本，插件目錄會看 |
| `language`、`defaultLanguage` | `string` | [多語言](locales.md) |
| `compat` | `string` | [相容格式](compat.md)：`gopeed@2`、`userscript@1` |

## `type`

| 值 | 寫哪幾區 | runtime |
|---|---|---|
| `task` | `operation` 和 `engine`，可以只寫一個 | UI：`js`。Task：`js`、`wasm` |
| `daemon` | `runtime` | `js`、`wasm`、`linux` |
| `script` | `operation.scripts`，[附加到別人的瀏覽器](scripts.md#附加腳本) | 跑在網頁裡 |

## `accepts`

使用者貼上哪些連結時問你。寫在 [`engine`](#engine) 或 [`runtime`](#runtime)。

| 欄位 | 型別 | |
|---|---|---|
| `urls` | `string[]` | [網址的樣式](#網址的樣式) |
| `extensions` | `string[]` | 路徑的副檔名，例如 `torrent` |
| `schemes` | `string[]` | 自己的協定，例如 `ipfs` |

好幾個插件都認得時，`urls` 先，再來 `extensions`，最後 `schemes`。一樣的內建的先，再照來源和資料夾的名稱。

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

`<scheme>://<主機><路徑>`

- scheme 的 `*` 是 http 和 https。
- `*.photos.example` 包含 `photos.example`，`*` 是全部的主機。
- 路徑的 `*` 是任何文字。只比路徑，不比 `?` 後面。

## `parameters`

一個任務收什麼。寫在 [`engine`](#engine) 或 [`runtime`](#runtime)。

一個任務收一個或幾個網址，**或**一個檔案，**或**一個分頁。

| 值 | |
|---|---|
| `"url"` | 一個網址 |
| `"url[]"` | 可以有好幾個網址。使用者一次貼好幾行時，能合併成一個任務 |
| `"method"`、`"headers"`、`"cookie"`、`"body"` | 請求的其他部分 |
| `"proxy"`、`"fingerprint"`、`"skipVerify"` | 沒列時，填了這些的請求不會交給這個插件 |
| `{ "file": string[] }` | [使用者選的檔案](files.md#pickedfile)，寫副檔名，不含點 |
| `"webview"` | 瀏覽器[交來的分頁](types.md#分頁) |
| `"firewall"` | [任務的防火牆](daemon.md#任務的防火牆)。守護進程一定要有 |

- 不寫是 `["url", "method", "headers", "cookie", "body"]`。
- 沒列的不會出現在新增下載視窗，也不會交給程式。
- 只寫 `file` 或 `webview` 時不收網址。
- 寫了別的名稱不能安裝。

```json
"engine": {
  "entry": "engine.js",
  "parameters": ["url[]", "headers", "cookie", { "file": ["linklist"] }]
}
```

## `handles`

下載到一半時使用者還能做什麼。寫在 [`engine`](#engine) 或 [`runtime`](#runtime)，收到時是 [`onUpdate`](engine.md#engineonupdate)。

| 值 | |
|---|---|
| `"leaveOut"` | 不要其中幾個檔案 |
| `"rename"` | 改檔名 |
| `"again"` | 重新下載其中幾個檔案 |
| `"remove"` | 沒在跑的任務被刪除時，也要收到 [`onStop`](engine.md#engineonstop) |

已經完成的檔案，不用宣告也能刪除和改名。

## `operation`

[UI](ui.md)。

| 欄位 | 型別 | |
|---|---|---|
| `env` | `'js' \| 'web'` | `web` 是沒有程式。預設 `js` |
| `entry` | `string` | 程式的檔名 |
| `pages` | [`Page[]`](#page) | 畫面，第一個是主畫面 |
| `browser` | [`Browser`](#browser) | 瀏覽器 |
| `scripts` | [`PageScript[]`](scripts.md#pagescript) | 網頁腳本 |
| `permissions` | [`Permissions`](permissions.md) | |

### `Page`

| 欄位 | 型別 | |
|---|---|---|
| `id`、`title` | `string` | |
| `entry` | `string` | 插件裡的 HTML。用 [`/api/…`](ui.md#operationonrequest) 找程式 |
| `url` | `string` | 一個網站，代替 `entry`。沒有網址列和分頁。不能和 `browser` 一起寫 |

`url` 的畫面，下載、腳本、[事件](browser.md#事件)都和瀏覽器一樣。連到 `web.navigate` 以外的網站時，問使用者要不要用系統的瀏覽器打開。

```json
"operation": {
  "env": "web",
  "pages": [ { "id": "main", "title": "相簿", "url": "https://photos.example/" } ],
  "permissions": { "web": { "navigate": ["*.photos.example"] } }
}
```

### `Browser`

| 欄位 | 型別 | |
|---|---|---|
| `title` | `string` | |
| `home` | `string` | 新分頁打開的網頁 |
| `toolbar` | `object[]` | 按鈕：`id`、`icon`（SF Symbols 的名稱）、`title`、`panel`（插件裡的 HTML，從下面打開）。沒有 `panel` 就送 [`toolbar`](browser.md#toolbar) 事件 |
| `attach` | `object` | 開放別人的[附加腳本](scripts.md#附加腳本) |

## `engine`

[Task](engine.md)。

| 欄位 | 型別 | |
|---|---|---|
| `env` | `'js' \| 'wasm'` | 預設 `js` |
| `entry` | `string` | 程式的檔名 |
| `accepts` | [`Accepts`](#accepts) | 認得的連結。不寫就只收自己的 UI 交來的，和使用者在新增下載視窗選的 |
| `parameters` | [`Parameter[]`](#parameters) | 一個任務收什麼 |
| `newTask` | [`Field[]`](settings.md#field) | 新增下載視窗的欄位 |
| `handles` | `string[]` | [下載到一半還能做什麼](#handles) |
| `permissions` | [`Permissions`](permissions.md) | |

## `runtime`

[守護進程](daemon.md)。

| 欄位 | 型別 | |
|---|---|---|
| `env` | `'js' \| 'wasm' \| 'linux'` | 預設 `js` |
| `entry` | `string` | 程式的檔名。`linux` 不用 |
| `accepts`、`parameters`、`newTask`、`handles` | | 和 [`engine`](#engine) 的一樣。`parameters` 一定要有 `firewall` |
| `pages`、`browser`、`scripts` | | 和 [`operation`](#operation) 的一樣 |
| `permissions` | [`Permissions`](permissions.md) | |

[`linux`](linux.md) 另外有：

| 欄位 | 型別 | |
|---|---|---|
| `image` | `string` | 目前只有 `alpine:3.22.8`，第一次用到時下載 |
| `overlay` | `string` | 插件裡的 zip 或 tar，蓋在映像上面。程式放在這裡，要有執行權限。資料夾不能和映像裡的連結同名 |
| `init`、`args` | `string`、`string[]` | 要跑的程式和參數 |
| `port` | `number` | 程式[聽的 vsock 埠](linux.md#連線) |
| `volumes` | `string[]` | [更新之後還留著](linux.md#檔案)的資料夾，寫完整路徑。不能是 `/`，也不能在 `/indium`、`/proc`、`/sys`、`/dev`、`/tmp` 下面 |
| `devices` | `string[]` | `video`：[影片編解碼](linux.md#影片編解碼) |
| `ui` | `object` | `serve: "runtime"`：畫面也由程式回答。`start` 是第一頁 |
