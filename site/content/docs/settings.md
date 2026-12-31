---
title: 設定和登入
nav: 設定和登入
description: 需要使用者填寫的欄位，以及需要登入的網站。
---
# 設定和登入

插件可以宣告需要使用者填寫的欄位，以及需要登入的網站。App 依照宣告產生表單和登入視窗，插件不需要自己製作畫面。

```json
"settings": [
  { "name": "quality", "title": "畫質", "type": "select", "value": "1080",
    "options": [ { "label": "1080p", "value": "1080" }, { "label": "720p", "value": "720" } ] },
  { "name": "token", "title": "API 金鑰", "type": "secret", "required": true }
]
```

程式用 [`indium.settings`](storage.md#settings) 讀取使用者填寫的值。

## 位置

欄位的格式都相同，寫在哪裡決定它顯示的位置和讀取的方式。`newTask` 寫在 [`engine`](manifest.md#engine) 或 [`runtime`](manifest.md#runtime) 裡，其他的寫在 `plugin.json` 的最外層。

| 位置 | 顯示的地方 | 程式讀取的方式 |
|---|---|---|
| `settings` | 插件設定頁 | [`indium.settings`](storage.md#settings) |
| `newTask` | 新增下載視窗，在使用者選擇這個插件時顯示 | [`onAdd`](engine.md#engineonadd) 的 `options`，以及 [`descriptor.options`](types.md#taskdescriptor) |
| `taskOptions` | 任務詳細頁，從進度旁的設定按鈕打開 | `descriptor.options`，以及 [`onUpdate`](engine.md#engineonupdate)。程式可以用 [`fields`](report.md#fields) 更改欄位的狀態 |
| `taskInfo` | 任務詳細頁，只供閱讀 | 由程式用 [`progress`](report.md#progress) 的 `info` 填入 |

`options` 不一定包含欄位的預設值，例如使用者讓 App 自動選擇引擎時。因此程式應該自行處理沒有值的情況，例如 `options.quality ?? '1080'`。

## `Field`

`Field` 是一個欄位的宣告。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `name` | `string` | 欄位在程式裡的名稱 |
| `title` | `string` | 顯示給使用者的名稱 |
| `type` | `string` | 欄位的[種類](#種類) |
| `description` | `string?` | 欄位的說明 |
| `value` | `any?` | 預設值 |
| `options` | `{ label, value }[]?` | 選單的選項 |
| `required` | `boolean?` | 是否必填。`settings` 裡的必填欄位沒有填寫時，插件會標示為「需要設定」 |
| `advanced` | `boolean?` | 是否收合在「顯示詳細資料」裡 |
| `account` | `string?` | `account` 種類的欄位對應的[帳號](#accounts) id |
| `icon` | `string?` | 圖示，值是 SF Symbols 的名稱 |
| `min`、`max`、`step` | `number?` | `number` 種類的範圍和間隔。`step: 1` 表示只接受整數 |
| `format` | `'bytes' \| 'rate' \| 'ratio'?` | `taskInfo` 裡數字的顯示方式，依序是檔案大小、每秒傳輸量和兩位小數 |
| `always` | `boolean?` | 讓 `taskOptions` 和 `taskInfo` 的欄位在任務完成後仍然顯示。`action` 種類的欄位在任務暫停或失敗時也可以按下 |

### 種類

| `type` | 說明 |
|---|---|
| `string`、`number`、`boolean` | 文字、數字和開關 |
| `select` | 選單 |
| `secret` | 密碼欄位。`settings` 裡的值會存放在系統的鑰匙圈 |
| `account` | 顯示登入狀態，並讓使用者登入 |
| `action` | 按鈕，用在 `taskOptions`。使用者按下時，程式會收到 [`onUpdate`](engine.md#engineonupdate) 的 `action` |
| `link` | 可以複製和分享的文字，用在 `taskInfo` |

## `accounts`

`accounts` 列出需要登入的網站。使用者在 App 的登入視窗裡登入，之後程式連線時就能[使用這份登入](storage.md#登入)，但不會看到密碼。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `id` | `string` | 帳號的識別名稱 |
| `type` | `'web'` | 必填，固定是 `web` |
| `title` | `string?` | 顯示給使用者的名稱 |
| `start` | `string` | 登入頁的網址 |
| `doneWhenCookie` | `string?` | 用來判斷登入完成的 cookie。這個 cookie 出現時，登入視窗自動關閉。cookie 屬於其他主機時，寫成 `api.photos.example:session`。省略時由使用者按下「完成」 |

以下的例子宣告一個帳號，並在設定頁加上對應的欄位：

```json
"accounts": [
  { "id": "site", "type": "web", "title": "相簿會員", "start": "https://photos.example/login", "doneWhenCookie": "session" }
],
"settings": [
  { "name": "login", "title": "帳號", "type": "account", "account": "site" }
]
```
