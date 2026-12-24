---
title: Gopeed 擴充
nav: Gopeed 擴充
description: 支援哪些 Gopeed 的 API，和 Gopeed 不同的地方。
---
# Gopeed 擴充

資料夾裡有 `manifest.json` 就能安裝，程式不用改。

## 支援的 API

| | |
|---|---|
| 事件 | `onResolve`、`onStart`、`onError`、`onDone` |
| 執行環境 | `gopeed.runtime.webview`、`runtime.blob`、`runtime.ffmpeg` |
| 請求 | 代理、`skipVerifyCert`、`__gopeed_setFingerprint` |
| 其他 | 設定、儲存 |

## 不同的地方

- 執行環境是 [QuickJS](runtime.md)，沒有 Node 的模組。
- `onResolve` 和 [`onAdd`](engine.md#onadd) 一樣，在按下「下載」之前呼叫；使用者不等清單時，在任務開始後呼叫。解析出來的檔案是一個任務。
- `runtime.ffmpeg` 不支援章節（`supportsChapters` 是 `false`）。
- 沒有 `ftp:`。ed2k 和 BT 只有完整版有。

## `plugin.json`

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

上架別人的擴充，見[別人的 Gopeed 擴充和使用者腳本](publish.md#別人的-gopeed-擴充和使用者腳本)。
