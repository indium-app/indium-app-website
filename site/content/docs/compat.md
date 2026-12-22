---
title: Gopeed 和使用者腳本
description: 現成的 Gopeed 擴充和網頁使用者腳本怎麼在 Indium 裡用，哪些功能有支援。
---
# Gopeed 和使用者腳本

這兩種不用改，Indium 安裝時會自己轉換。

## Gopeed 擴充

資料夾裡有 `manifest.json` 就行。支援 `onResolve`、`onStart`、`onError`、`onDone`、設定、儲存、`gopeed.runtime.webview`、
`runtime.blob`，以及用 `runtime.ffmpeg` 合併影片和音訊。

和 Gopeed 不同的地方：

- 執行環境是 QuickJS，不是完整的瀏覽器，也不能用 Node 的模組。
- `runtime.ffmpeg` 只有合併（`merge`），輸入要是 MP4 類的 H.264、HEVC、AAC；不支援 WebM 和 MKV。
- 上架時要有權限：從程式碼整理出它連的網站，見[上架](publish.md#別人的-gopeed-擴充和使用者腳本)。

自己寫的擴充想同時給兩邊用，在旁邊放一份 `plugin.json`：

```json
{
  "id": "my-extension",
  "name": "我的擴充",
  "version": "1.0.0",
  "compat": "gopeed@2",
  "permissions": { "network": ["api.example.com"], "tasks": true }
}
```

兩個檔案的版本要一樣。只想給 Indium 用的話，照[第一個插件](index.md#第一個插件)寫比較簡單。

## 使用者腳本

`.user.js` 會變成一個附加腳本：它沒有自己的畫面，跑在別的插件的瀏覽器裡。內建的「網頁下載」開放所有腳本，由使用者在「腳本」選單裡勾選。

和 Tampermonkey 的腳本相容。支援：

- 標頭：`@match`、`@include`、`@exclude`、`@exclude-match`、`@run-at`、`@noframes`、`@connect`、`@require`、`@resource`、
  `@icon`、`@inject-into`、`@sandbox`、`@unwrap`。
- `GM_*` 和 `GM.*`：

  | 種類 | 函式 |
  |---|---|
  | 資料 | `getValue`、`setValue`、`deleteValue`、`listValues`（和一次多個的版本）、`addValueChangeListener` |
  | 連線 | `xmlhttpRequest`、`download`、`cookie` |
  | 網頁 | `addStyle`、`addElement`、`getResourceText`、`getResourceURL`、`unsafeWindow` |
  | 介面 | `registerMenuCommand`、`notification`、`openInTab`、`setClipboard` |
  | 分頁 | `getTab`、`saveTab`、`getTabs`、`window.onurlchange`、`window.close`、`window.focus` |

不支援 `GM_webRequest` 和只給無痕分頁的 `@run-in`。用到這些的腳本，設定頁會寫出來。

`GM_info.scriptHandler` 是 `Indium`。

### 自己做一個附加腳本

不想用 `.user.js` 的格式時，寫一個 `script` 型的插件：

```json
{
  "id": "wide-video",
  "name": "寬螢幕影片",
  "version": "1.0.0",
  "type": "script",
  "operation": {
    "env": "web",
    "scripts": [ { "matches": ["https://video.example/*"], "file": "wide.js", "runAt": "end" } ]
  }
}
```

`scripts` 的欄位和[瀏覽器](browser.md#放進網頁的程式)一樣。
