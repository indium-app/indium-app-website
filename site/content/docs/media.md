---
title: 加速
nav: 加速
description: 影音和加密。交給 App 做，用得到手機的硬體。
---
# 加速

| | 你拿到 | 你給 |
|---|---|---|
| 影音 | 轉好的檔案、進度、媒體的資訊 | 任務資料夾裡的檔案，和 FFmpeg 的參數 |
| 加密 | 結果 | 內容、金鑰 |

## 怎麼接

| | 影音 | 加密 |
|---|---|---|
| [JS](js.md) | [`indium.ffmpeg()`](#ffmpeg)、[`ffprobe()`](#ffprobe) | [`crypto.subtle`](#cryptosubtle) |
| [WASM](wasm.md) | [`media.*`](runtime.md#你的程式呼叫的) | [`crypto.*`](wasm.md#加密) |
| [Linux](linux.md) | [V4L2 裝置](linux.md#影片編解碼)，或 `media.*` | [CPU 的指令](linux.md#加密) |

FFmpeg 只有 Task 和守護進程的 [`indium.task(id)`](daemon.md#task) 有。

## 函式

{{summary}}

## `ffmpeg()`

```ts
indium.ffmpeg(args: string[], options?: MediaOptions): Promise<void>
```

{{call media.ffmpeg media.start media.next media.stop}}

執行 FFmpeg 9.1。`args` 是命令列上 `ffmpeg` 後面的參數。只開得到任務資料夾裡的檔案，和[權限](permissions.md)允許的網址。

**參數** `MediaOptions`

| 屬性 | 型別 | |
|---|---|---|
| `onProgress` | `(progress) => void` | `seconds`（輸出的長度）、`bytes`、`speed`（播放速度的倍數）、`frame` |
| `signal` | `AbortSignal` | 中途停止 |
| `credentials` | `'jar'` | 讀網址時帶上[登入](storage.md#登入) |

**錯誤** `Error`，訊息是 FFmpeg 說的原因。

**編碼** `h264_videotoolbox`、`hevc_videotoolbox`（要給 `-b:v`）、`libvpx`、`libvpx-vp9`、`libopus`、`libmp3lame`、`aac`。沒有 x264、x265。

App 進背景時會停，回來後從頭再做。不算進處理函式的時間限制。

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

讀媒體的資訊。

給檔名回傳 `{ streams, format, chapters }`；給參數回傳那些參數的 JSON。

```js
const { streams, format } = await indium.ffprobe('out.mp4');
```

## `crypto.subtle`

```ts
crypto.subtle: SubtleCrypto
```

{{call crypto.digest crypto.hmac crypto.encrypt crypto.decrypt}}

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
