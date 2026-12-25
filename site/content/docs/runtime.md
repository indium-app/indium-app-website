---
title: 執行環境
nav: 執行環境
description: 給使用者看的錯誤、紀錄、有哪些標準函式，和限制。
---
# 執行環境

`env: "js"` 是 QuickJS，支援新的 JavaScript 語法。沒有 DOM 和 Node 的模組，套件要先打包成一個檔案。

{{summary}}

## `MessageError`

```ts
new MessageError(message: string)
```

給使用者看的錯誤，訊息照原文顯示。`MessageError` 是全域的，也是 `indium.MessageError`。

```js
throw new MessageError('這本相簿已經刪除。');
```

## `log()`

```ts
indium.log(...values: any[]): void
```

寫進插件的紀錄，和 `console.log` 一樣。留最近 300 行。

沒接住的錯誤也會寫進去。

## 標準函式

| | |
|---|---|
| 連線 | [`fetch`](fetch.md)、[`indium.net`](net.md)、`XMLHttpRequest`、`Headers`、`Request`、`Response`、`FormData`、`URL`、`URLSearchParams` |
| 資料 | `Blob`、`File`、`ReadableStream`、`WritableStream`、`TextEncoder`、`TextDecoder`、`atob`、`btoa`、`structuredClone` |
| 時間和中止 | `setTimeout`、`setInterval`、`queueMicrotask`、`performance`、`AbortController`、`AbortSignal` |
| 事件 | `Event`、`CustomEvent`、`EventTarget`、`DOMException` |
| 加密 | `crypto.getRandomValues`、`crypto.randomUUID`、[`crypto.subtle`](#加密) |

## 加密

```ts
crypto.subtle
```

和瀏覽器的 [`SubtleCrypto`](https://developer.mozilla.org/docs/Web/API/SubtleCrypto) 一樣，由 App 用 CPU 的指令算。

| 函式 | 演算法 |
|---|---|
| `digest` | `SHA-1`、`SHA-256`、`SHA-384`、`SHA-512` |
| `encrypt`、`decrypt` | `AES-CBC`、`AES-CTR`、`AES-GCM` |
| `sign`、`verify` | `HMAC` |
| `generateKey`、`importKey`、`exportKey` | 上面的金鑰，格式是 `raw` 或 `jwk` |

- `AES-GCM` 的 `iv` 至少 12 bytes，`tagLength` 只有 128。
- 其他的得到 `NotSupportedError`。

```js
const key = await crypto.subtle.importKey('raw', keyBytes, 'AES-CBC', false, ['decrypt']);
const plain = await crypto.subtle.decrypt({ name: 'AES-CBC', iv }, key, data);
```

## 限制

| | |
|---|---|
| 記憶體 | 64 MB |
| Task 的一個處理函式 | 60 秒，等 [`indium.prompt`](prompt.md)、[`indium.net`](net.md) 和 [FFmpeg](media.md) 的時間不算。[`onAdd`](engine.md#onadd) 沒有限制 |
| `onRequest`、UI 的事件 | 15 分鐘，全部都算 |
| `fetch` 的回應 | 64 MB |
| `fs.readBase64`、[`PickedFile.read`](types.md#pickedfile) 一次 | 16 MB |
| `host.post` | 1 MB |
| 畫面送出的內容 | 8 MB |
