---
title: 相容格式
nav: 相容格式
description: 不需要修改就能安裝的格式：Gopeed 擴充和 .user.js 使用者腳本。
---
# 相容格式

除了自己的插件格式，Indium 也能直接安裝以下兩種格式。App 在安裝時把它們轉換成插件，原本的程式不需要修改。

| 檔案 | 安裝後的形式 |
|---|---|
| 包含 `manifest.json` 的資料夾 | [Gopeed 擴充](#gopeed-擴充) |
| [`.user.js`](#userjs) | [附加腳本](scripts.md#附加腳本) |

要把其他人的作品上架到插件目錄，見[上架其他人的 Gopeed 擴充和使用者腳本](publish.md#上架其他人的-gopeed-擴充和使用者腳本)。

## Gopeed 擴充

資料夾裡有 Gopeed 的 `manifest.json` 時，就可以安裝。

### 支援的 API

| 類別 | 支援的內容 |
|---|---|
| 事件 | `onResolve`、`onStart`、`onError`、`onDone` |
| 執行環境 | `gopeed.runtime.webview`、`runtime.blob`、`runtime.ffmpeg` |
| 請求 | 代理、`skipVerifyCert`、`__gopeed_setFingerprint` |
| 其他 | 設定和儲存 |

### 不同的地方

- 執行環境是 [QuickJS](js.md)，沒有 Node 的模組。
- `onResolve` 的時機和 [`onAdd`](engine.md#engineonadd) 相同，在使用者按下「下載」之前呼叫。使用者沒有等待檔案清單就建立任務時，在任務開始後呼叫。解析出來的所有檔案屬於同一個任務。
- `runtime.ffmpeg` 不支援章節，`supportsChapters` 是 `false`。
- 不支援 `ftp:`。ed2k 和 BitTorrent 只有完整版支援。

### `plugin.json`

`manifest.json` 旁邊可以再放一個 `plugin.json`，用來限制權限和提供翻譯。這個檔案可以省略，省略時擴充可以連到任何主機。

| 屬性 | 說明 |
|---|---|
| `compat` | 固定是 `"gopeed@2"` |
| `version` | 必須和 `manifest.json` 的版本相同 |
| `permissions` | 整個擴充共用的權限，寫在最外層。只支援 `network` 和 `web.navigate` |
| `language`、`locales` | 翻譯，每種語言的格式和[語言檔](locales.md#語言檔)相同 |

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

`.user.js` 是瀏覽器擴充 Tampermonkey 等使用的腳本格式。Indium 會把它安裝成[附加腳本](scripts.md#附加腳本)。

### 標頭

支援以下的標頭：

| 標頭 | 用途 |
|---|---|
| `@match`、`@include`、`@exclude`、`@exclude-match` | 執行腳本的網頁 |
| `@run-at`、`@noframes`、`@inject-into`、`@sandbox`、`@unwrap` | 執行的方式 |
| `@connect` | 可以連線的主機 |
| `@require`、`@resource` | 使用的其他檔案 |
| `@icon`，以及標示語言的標頭，例如 `@name:ja` | 圖示和翻譯 |

不支援 `@run-in`。

### 函式

`GM_*` 和 `GM.*` 兩種寫法都支援，但 `log` 只有 `GM_log`。使用 `addValueChangeListener` 和 `removeValueChangeListener` 時，`@grant` 必須寫成以 `GM_` 開頭的名稱。

| 類別 | 函式 |
|---|---|
| 資料 | `getValue`、`setValue`、`deleteValue`、`listValues`、`getValues`、`setValues`、`deleteValues`、`addValueChangeListener`、`removeValueChangeListener` |
| 連線 | `xmlhttpRequest`、`download`、`cookie` |
| 網頁 | `addStyle`、`addElement`、`getResourceText`、`getResourceURL`、`unsafeWindow` |
| 介面 | `registerMenuCommand`、`unregisterMenuCommand`、`notification`、`setClipboard`、`openInTab`、`audio` |
| 分頁 | `getTab`、`saveTab`、`getTabs`、`window.close`、`window.focus`、`window.onurlchange` |
| 其他 | `info`、`log` |

`GM_info.scriptHandler` 的值是 `Indium`。不支援 `GM_webRequest`。腳本使用不支援的功能時，插件設定頁會列出這些功能。
