---
title: 相容格式
nav: 相容格式
description: 不用改就能裝的：Gopeed 擴充和 .user.js。
---
# 相容格式

| 檔案 | 裝成 |
|---|---|
| 資料夾裡有 `manifest.json` | [Gopeed 擴充](#gopeed-擴充) |
| [`.user.js`](#userjs) | [附加腳本](scripts.md#附加腳本) |

上架別人的，見[別人的 Gopeed 擴充和使用者腳本](publish.md#別人的-gopeed-擴充和使用者腳本)。

## Gopeed 擴充

資料夾裡有 `manifest.json` 就能安裝，程式不用改。

### 支援的 API

| | |
|---|---|
| 事件 | `onResolve`、`onStart`、`onError`、`onDone` |
| 執行環境 | `gopeed.runtime.webview`、`runtime.blob`、`runtime.ffmpeg` |
| 請求 | 代理、`skipVerifyCert`、`__gopeed_setFingerprint` |
| 其他 | 設定、儲存 |

### 不同的地方

- 執行環境是 [QuickJS](js.md)，沒有 Node 的模組。
- `onResolve` 和 [`onAdd`](engine.md#engineonadd) 一樣，在按下「下載」之前呼叫；使用者不等清單時，在任務開始後呼叫。解析出來的檔案是一個任務。
- `runtime.ffmpeg` 不支援章節（`supportsChapters` 是 `false`）。
- 沒有 `ftp:`。ed2k 和 BT 只有完整版有。

### `plugin.json`

放在 `manifest.json` 旁邊，限制權限、加翻譯。可以不寫，不寫時擴充可以連任何地方。

| 屬性 | |
|---|---|
| `compat` | `"gopeed@2"` |
| `version` | 要和 `manifest.json` 一樣 |
| `permissions` | 只有一份，寫在最外層。只看 `network` 和 `web.navigate` |
| `language`、`locales` | 翻譯，每種語言的格式和[語言檔](locales.md#語言檔)一樣 |

```json
{
  "id": "my-extension",
  "name": "我的擴充",
  "version": "1.0.0",
  "compat": "gopeed@2",
  "permissions": { "network": ["api.example.com"] },
  "language": "zh-Hant",
  "locales": { "en": { "name": "My Extension" } }
}
```

## `.user.js`

和 Tampermonkey 的腳本相容，直接安裝成[附加腳本](scripts.md#附加腳本)。

### 標頭

| 標頭 | |
|---|---|
| `@match`、`@include`、`@exclude`、`@exclude-match` | 哪些網頁 |
| `@run-at`、`@noframes`、`@inject-into`、`@sandbox`、`@unwrap` | 怎麼跑 |
| `@connect` | 能連哪些主機 |
| `@require`、`@resource` | 其他檔案 |
| `@icon`、`@name:ja` 這類標了語言的 | |

沒有 `@run-in`。

### 函式

`GM_*` 和 `GM.*` 兩種寫法都有，`log` 只有 `GM_log`。`addValueChangeListener`、`removeValueChangeListener` 的 `@grant` 要寫 `GM_` 的名稱。

| 種類 | 函式 |
|---|---|
| 資料 | `getValue`、`setValue`、`deleteValue`、`listValues`、`getValues`、`setValues`、`deleteValues`、`addValueChangeListener`、`removeValueChangeListener` |
| 連線 | `xmlhttpRequest`、`download`、`cookie` |
| 網頁 | `addStyle`、`addElement`、`getResourceText`、`getResourceURL`、`unsafeWindow` |
| 介面 | `registerMenuCommand`、`unregisterMenuCommand`、`notification`、`setClipboard`、`openInTab`、`audio` |
| 分頁 | `getTab`、`saveTab`、`getTabs`、`window.close`、`window.focus`、`window.onurlchange` |
| 其他 | `info`、`log` |

`GM_info.scriptHandler` 是 `Indium`。沒有 `GM_webRequest`。用到沒有的功能時，插件設定頁會寫出來。
