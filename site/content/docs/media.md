---
title: 加速
nav: 加速
description: 由 App 執行的影音處理和加密，可以使用裝置的硬體。
---
# 加速

轉檔和加密需要大量計算，在插件的程式裡執行會很慢。App 提供現成的函式執行這些工作，並在可能的情況下使用裝置的硬體。

- **影音**：程式把任務資料夾裡的檔案和 FFmpeg 的參數交給 App，並得到處理後的檔案、進度和媒體的資訊。
- **加密**：程式把內容和金鑰交給 App，並得到結果。

## 串接方式

| runtime | 影音 | 加密 |
|---|---|---|
| [JS](js.md) | [`indium.ffmpeg()`](#ffmpeg)、[`ffprobe()`](#ffprobe) | [`crypto.subtle`](#cryptosubtle) |
| [WASM](wasm.md) | [`media.*`](runtime.md#程式呼叫的函式) | [`crypto.*`](wasm.md#加密) |
| [Linux](linux.md) | [V4L2 裝置](linux.md#影片編解碼)，或 `media.*` | [CPU 的指令](linux.md#加密) |

FFmpeg 只有 Task 和守護進程的 [`indium.task(id)`](daemon.md#task) 可以使用。

## 函式

{{summary}}

## `ffmpeg()`

```ts
indium.ffmpeg(args: string[], options?: MediaOptions): Promise<void>
```

{{call media.ffmpeg media.start media.next media.stop}}

執行 FFmpeg 9.1。`args` 是在命令列上寫在 `ffmpeg` 之後的參數。FFmpeg 只能打開任務資料夾裡的檔案，以及[權限](permissions.md)允許的網址。

**參數** `MediaOptions`

| 屬性 | 型別 | 說明 |
|---|---|---|
| `onProgress` | `(progress) => void` | 接收進度的函式。進度包含 `seconds`（已經輸出的長度）、`bytes`、`speed`（相對於播放速度的倍數）和 `frame` |
| `signal` | `AbortSignal` | 用來中途停止 |
| `credentials` | `'jar'` | 讀取網址時使用插件的[登入](storage.md#登入) |

**錯誤** 失敗時丟出 `Error`，訊息是 FFmpeg 回報的原因。

**可用的編碼器** `h264_videotoolbox`、`hevc_videotoolbox`（必須指定 `-b:v`）、`libvpx`、`libvpx-vp9`、`libopus`、`libmp3lame` 和 `aac`。不包含 x264 和 x265。

App 進入背景時，FFmpeg 會停止，回到前景後從頭執行。執行的時間不計入處理函式的時間限制。

以下的例子把分開的影像和聲音合併成一個檔案：

```js
await indium.ffmpeg(['-i', 'video.m4s', '-i', 'audio.m4s', '-c', 'copy', 'out.mp4'], {
  onProgress: ({ bytes }) => indium.progress({ received: bytes, phase: '合併' }),
});
```

## `ffprobe()`

```ts
indium.ffprobe(file: string | string[], options?: MediaOptions): Promise<object>
```

{{call media.ffprobe}}

讀取媒體檔案的資訊，例如長度、解析度和編碼。

傳入檔名時，回傳 `{ streams, format, chapters }`。傳入參數的陣列時，以這些參數執行 ffprobe，並回傳輸出的 JSON。

```js
const { streams, format } = await indium.ffprobe('out.mp4');
```

## `crypto.subtle`

```ts
crypto.subtle: SubtleCrypto
```

{{call crypto.digest crypto.hmac crypto.encrypt crypto.decrypt}}

計算雜湊、簽章和加解密。用法和瀏覽器的 [`SubtleCrypto`](https://developer.mozilla.org/docs/Web/API/SubtleCrypto) 相同，由 App 使用 CPU 的專用指令計算。支援以下的演算法：

| 函式 | 演算法 |
|---|---|
| `digest` | `SHA-1`、`SHA-256`、`SHA-384`、`SHA-512` |
| `encrypt`、`decrypt` | `AES-CBC`、`AES-CTR`、`AES-GCM` |
| `sign`、`verify` | `HMAC` |
| `generateKey`、`importKey`、`exportKey` | 以上演算法的金鑰，格式是 `raw` 或 `jwk` |

- `AES-GCM` 的 `iv` 至少需要 12 個位元組，`tagLength` 只支援 128。
- 使用其他的演算法或參數時，會丟出 `NotSupportedError`。

```js
const key = await crypto.subtle.importKey('raw', keyBytes, 'AES-CBC', false, ['decrypt']);
const plain = await crypto.subtle.decrypt({ name: 'AES-CBC', iv }, key, data);
```
