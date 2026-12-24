---
title: indium.ffmpeg
nav: `indium.ffmpeg`
description: 在任務資料夾裡執行 FFmpeg 和 ffprobe。
---
# FFmpeg

| | |
|---|---|
| 可用 | Task。守護進程用 [`indium.task(id)`](daemon.md#task) |
| 權限 | [`network`](permissions.md)，讀網址時 |

FFmpeg 9.1。只開得到任務資料夾裡的檔案，和權限允許的網址。

{{summary}}

## `ffmpeg()`

```ts
indium.ffmpeg(args: string[], options?: MediaOptions): Promise<void>
```

執行 FFmpeg。`args` 是命令列上 `ffmpeg` 後面的參數。

**參數** `MediaOptions`

| 屬性 | 型別 | |
|---|---|---|
| `onProgress` | `(progress) => void` | `seconds`（輸出的長度）、`bytes`、`speed`（播放速度的倍數）、`frame` |
| `signal` | `AbortSignal` | 中途停止 |
| `credentials` | `'jar'` | 讀網址時帶上[登入](accounts.md) |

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

讀媒體的資訊。

給檔名回傳 `{ streams, format, chapters }`；給參數回傳那些參數的 JSON。

```js
const { streams, format } = await indium.ffprobe('out.mp4');
```
