---
title: 設定和登入
nav: 設定和登入
description: 請使用者填的欄位，和要登入的網站。App 照宣告畫出表單。
---
# 設定和登入

```json
"settings": [
  { "name": "quality", "title": "畫質", "type": "select", "value": "1080",
    "options": [ { "label": "1080p", "value": "1080" }, { "label": "720p", "value": "720" } ] },
  { "name": "token", "title": "API 金鑰", "type": "secret", "required": true }
]
```

程式用 [`indium.settings`](storage.md#settings) 讀。

## 位置

同一種欄位，寫在不同的地方。`newTask` 在 [`engine`](manifest.md#engine) 或 [`runtime`](manifest.md#runtime) 裡，其他的在最外層。

| 位置 | 顯示在 | 程式從哪裡讀 |
|---|---|---|
| `settings` | 插件設定頁 | [`indium.settings`](storage.md#settings) |
| `newTask` | 新增下載視窗，選了這個插件時 | [`onAdd`](engine.md#engineonadd) 的 `options`、[`descriptor.options`](types.md#taskdescriptor) |
| `taskOptions` | 任務詳細頁，進度旁的設定按鈕裡 | `descriptor.options`、[`onUpdate`](engine.md#engineonupdate)。用 [`fields`](report.md#fields) 改 |
| `taskInfo` | 任務詳細頁，只能看 | 用 [`progress`](report.md#progress) 的 `info` 填 |

`options` 裡不一定有預設值，例如使用者選「自動」時。程式裡寫 `options.quality ?? '1080'`。

## `Field`

| 屬性 | 型別 | |
|---|---|---|
| `name` | `string` | 程式裡的名稱 |
| `title` | `string` | |
| `type` | `string` | [種類](#種類) |
| `description` | `string?` | |
| `value` | `any?` | 預設值 |
| `options` | `{ label, value }[]?` | 選單 |
| `required` | `boolean?` | `settings` 裡沒填時，插件標成「需要設定」 |
| `advanced` | `boolean?` | 收在「顯示詳細資料」裡 |
| `account` | `string?` | `account` 型的[帳號](#accounts) id |
| `icon` | `string?` | SF Symbols 的名稱 |
| `min`、`max`、`step` | `number?` | `number` 的範圍和間隔。`step: 1` 只收整數 |
| `format` | `'bytes' \| 'rate' \| 'ratio'?` | `taskInfo` 的數字怎麼顯示：大小、每秒的大小、兩位小數 |
| `always` | `boolean?` | `taskOptions`、`taskInfo` 的欄位在任務完成後也在；`action` 在任務暫停、失敗時也能按 |

### 種類

| `type` | |
|---|---|
| `string`、`number`、`boolean` | 文字、數字、開關 |
| `select` | 選單 |
| `secret` | 密碼欄。`settings` 裡的值存在系統的鑰匙圈 |
| `account` | 登入的一列 |
| `action` | 按鈕。放在 `taskOptions`，按了送 [`onUpdate`](engine.md#engineonupdate) 的 `action` |
| `link` | 可以複製和分享的文字。放在 `taskInfo` |

## `accounts`

要登入的網站。使用者在 App 的登入視窗登入，程式[用得到登入](storage.md#登入)，看不到密碼。

| 屬性 | 型別 | |
|---|---|---|
| `id` | `string` | |
| `type` | `'web'` | 一定要寫 |
| `title` | `string?` | |
| `start` | `string` | 登入頁的網址 |
| `doneWhenCookie` | `string?` | 這個 cookie 出現就算完成。別的主機寫成 `api.photos.example:session`。不寫就由使用者按「完成」 |

```json
"accounts": [
  { "id": "site", "type": "web", "title": "相簿會員", "start": "https://photos.example/login", "doneWhenCookie": "session" }
],
"settings": [
  { "name": "login", "title": "帳號", "type": "account", "account": "site" }
]
```
