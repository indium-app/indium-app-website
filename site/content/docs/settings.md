---
title: indium.settings
nav: `indium.settings`
description: 設定的值，和欄位的寫法。
---
# `indium.settings`

```ts
indium.settings: { [name: string]: any }
```

| | |
|---|---|
| 可用 | 全部 |
| 宣告 | `plugin.json` 的 `settings` |

使用者在插件設定頁填的值。使用者存了新的設定，正在跑的程式從 [`settings`](events.md#settings) 事件知道。

```json
"settings": [
  { "name": "quality", "title": "畫質", "type": "select", "value": "1080",
    "options": [ { "label": "1080p", "value": "1080" }, { "label": "720p", "value": "720" } ] },
  { "name": "token", "title": "API 金鑰", "type": "secret", "required": true }
]
```

```js
const quality = indium.settings.quality;
```

## `Field`

| 屬性 | 型別 | |
|---|---|---|
| `name` | `string` | 程式裡的名稱 |
| `title` | `string` | |
| `description` | `string?` | |
| `type` | `string` | 見下面 |
| `value` | `any?` | 預設值 |
| `options` | `{ label, value }[]?` | 選單 |
| `required` | `boolean?` | `settings` 裡沒填時，插件標成「需要設定」 |
| `advanced` | `boolean?` | 收在「顯示詳細資料」裡 |
| `account` | `string?` | `account` 型的[帳號](accounts.md#accounts) id |

| `type` | |
|---|---|
| `string`、`number`、`boolean` | 文字、數字、開關 |
| `select` | 選單 |
| `secret` | 密碼欄。`settings` 裡的值存在系統的鑰匙圈 |
| `account` | 登入的一列 |
| `action` | 按鈕。放在 `taskOptions`，按了送 [`onUpdate`](engine.md#onupdate)，值是 `true` |

## 位置

同一種欄位，寫在 `plugin.json` 不同的地方。`newTask` 在 [`engine`](manifest.md#engine) 或 [`runtime`](manifest.md#runtime) 裡，其他的在最外層。

| 位置 | 顯示在 | 讀取 |
|---|---|---|
| `settings` | 插件設定頁 | `indium.settings` |
| `newTask` | 新增下載視窗，選了這個插件時 | [`onAdd`](engine.md#onadd) 的 `options`、[`descriptor.options`](types.md#taskdescriptor) |
| `taskOptions` | 任務詳細頁 | `descriptor.options`、[`onUpdate`](engine.md#onupdate) |
| `taskInfo` | 任務詳細頁，只能看 | 用 [`progress`](report.md#progress) 的 `info` 填 |

`options` 裡不一定有預設值，例如使用者選「自動」時。程式裡寫 `options.quality ?? '1080'`。
