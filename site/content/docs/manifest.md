---
title: plugin.json
description: plugin.json 的每一個欄位：插件的種類、認得的連結、各區的程式、設定欄位。
---
# plugin.json

每個插件的最上層都有這個檔案。不認得的欄位會被忽略。

## 基本資料

| 欄位 | 必填 | 說明 |
|---|---|---|
| `id` | 是 | 1–64 個小寫英文、數字、`.`、`_`、`-`。上架後不能改 |
| `name` | 是 | 顯示的名稱 |
| `version` | 是 | 用點分隔的數字，例如 `1.2.0`。更新要比舊的大 |
| `type` | | `task`（預設）、`daemon` 或 `script` |
| `author`、`summary` | | 作者和一行說明 |
| `description` | | 比較長的說明，顯示在插件目錄的網頁上 |
| `homepage` | | https 網址 |
| `icon` | | 插件資料夾裡的圖檔 |
| `minAppVersion` | | 需要的最低 App 版本 |

## 三種插件

| `type` | 程式放在哪裡 | 什麼時候跑 |
|---|---|---|
| `task` | `operation`（操作區）和 `engine`（引擎區），兩個都可以省略 | 操作區在有人用到時才跑；引擎區每個任務一份，任務結束就結束 |
| `daemon` | `runtime` | 整個插件一份，有事做時才跑。見[守護進程](daemon.md) |
| `script` | `operation.scripts` | 跑在別的插件的瀏覽器裡。見[使用者腳本](compat.md#使用者腳本) |

大部分的插件是 `task`。分成兩區的原因：操作區碰得到使用者（畫面、登入），引擎區只管把檔案抓下來，兩邊的權限分開給。

## `accepts`：認得哪些輸入

```json
"accepts": {
  "urls": ["*://photos.example/album/*", "*://*.photos.example/set/*"],
  "extensions": ["torrent"],
  "schemes": ["ipfs"]
}
```

- `urls`：`<scheme>://<主機><路徑>`。scheme 的 `*` 是 http 和 https；主機的 `*.photos.example` 包含 `photos.example` 自己；
  路徑的 `*` 是任何文字。**只比路徑，不看 `?` 後面**，所以 `/watch/*` 也認得 `/watch?v=1`。
- `extensions`：路徑的副檔名，不含點。
- `schemes`：自己的協定。

有好幾個插件都認得時，先問 `urls` 符合的，再問 `extensions`，最後 `schemes`。前一個沒有結果就問下一個。

## 一區的欄位

`operation`、`engine`、`runtime` 用同樣的格式：

| 欄位 | 用在 | 說明 |
|---|---|---|
| `env` | 全部 | `js`（預設）、`wasm`、`linux`；操作區只有網頁、沒有程式時寫 `web` |
| `entry` | 全部 | 程式的檔名 |
| `permissions` | 全部 | 這一區能做的事，見[權限](permissions.md) |
| `pages` | 操作區、守護進程 | 自己的畫面，見[操作畫面](ui.md) |
| `browser`、`scripts` | 操作區 | 瀏覽器和放進網頁的程式，見[瀏覽器](browser.md) |
| `accepts` | 引擎區 | 除了自己的插件交來的，還能下載哪些請求 |
| `image`、`overlay`、`init`、`args`、`port`、`ui` | 守護進程 | Linux 程式用的，見 [Linux 程式](linux.md) |

## 要使用者填的欄位

同樣的格式，放在不同的地方就出現在不同的畫面：

| 欄位 | 出現在 | 程式從哪裡讀 |
|---|---|---|
| `settings` | 插件的設定頁 | `indium.settings.名稱` |
| `newTask` | 新增下載視窗（使用者選了這個插件時） | `onResolve` 的第二個參數 |
| `taskOptions` | 這個引擎的任務詳細頁 | `start.descriptor.options` 和 `onUpdate` |
| `taskInfo` | 任務詳細頁，只能看 | 引擎用 `indium.progress({ info })` 填 |

```json
"settings": [
  { "name": "quality", "title": "畫質", "type": "select", "value": "1080",
    "options": [ { "label": "1080p", "value": "1080" }, { "label": "720p", "value": "720" } ] },
  { "name": "token", "title": "API 金鑰", "type": "secret", "required": true,
    "description": "在網站的帳號頁面產生" }
]
```

| `type` | 畫面 |
|---|---|
| `string` | 文字；有 `options` 時是選單 |
| `number`、`boolean`、`select` | 數字、開關、選單 |
| `secret` | 密碼欄，值存在系統的鑰匙圈 |
| `account` | 「登入」一列，`account` 寫帳號的 id，見[登入](login.md) |
| `action` | 按鈕，按了送 `true` 給引擎的 `onUpdate` |

`value` 是預設值。`required` 的欄位沒填，插件會標「需要設定」。`advanced: true` 的欄位收在「顯示詳細資料」裡。
