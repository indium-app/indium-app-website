---
title: Acceleration
nav: Acceleration
description: Media processing and encryption that the app performs, with the hardware of the device where possible.
---
# Acceleration

Converting media and encrypting need a lot of computation and would be slow in a plug-in's program. The app provides functions for this work and uses the hardware of the device where possible.

- **Media**: the program passes files in the task's folder and arguments for FFmpeg to the app. It receives the processed files, the progress and information about media.
- **Encryption**: the program passes content and a key to the app and receives the result.

## Integration

| Runtime | Media | Encryption |
|---|---|---|
| [JS](js.md) | [`indium.ffmpeg()`](#ffmpeg), [`ffprobe()`](#ffprobe) | [`crypto.subtle`](#cryptosubtle) |
| [WASM](wasm.md) | [`media.*`](runtime.md#functions-the-program-calls) | [`crypto.*`](wasm.md#encryption) |
| [Linux](linux.md) | [V4L2 devices](linux.md#video-encoding-and-decoding), or `media.*` | [Instructions of the CPU](linux.md#encryption) |

FFmpeg is only available in a task and in [`indium.task(id)`](daemon.md#task) of a daemon.

## Functions

{{summary}}

## `ffmpeg()`

```ts
indium.ffmpeg(args: string[], options?: MediaOptions): Promise<void>
```

{{call media.ffmpeg media.start media.next media.stop}}

Runs FFmpeg 9.1. `args` are the arguments that follow `ffmpeg` on a command line. FFmpeg can only open files in the task's folder and URLs that the [permissions](permissions.md) allow.

**Parameter** `MediaOptions`

| Property | Type | Description |
|---|---|---|
| `onProgress` | `(progress) => void` | A function that receives the progress: `seconds` (the length of the output so far), `bytes`, `speed` (as a multiple of the playback speed) and `frame` |
| `signal` | `AbortSignal` | Stops the work before it is done |
| `credentials` | `'jar'` | Uses the plug-in's [login](storage.md#login) when reading URLs |

**Errors** A failure throws an `Error` whose message is the reason that FFmpeg gave.

**Available encoders** `h264_videotoolbox`, `hevc_videotoolbox` (`-b:v` is required), `libvpx`, `libvpx-vp9`, `libopus`, `libmp3lame` and `aac`. x264 and x265 are not included.

FFmpeg stops when the app goes to the background and starts from the beginning when the app returns. The time it takes does not count toward the time limit of a handler.

This example joins separate video and audio into one file:

```js
await indium.ffmpeg(['-i', 'video.m4s', '-i', 'audio.m4s', '-c', 'copy', 'out.mp4'], {
  onProgress: ({ bytes }) => indium.progress({ received: bytes, phase: 'Joining' }),
});
```

## `ffprobe()`

```ts
indium.ffprobe(file: string | string[], options?: MediaOptions): Promise<object>
```

{{call media.ffprobe}}

Reads information about a media file, such as its length, resolution and codecs.

With a file name, the result is `{ streams, format, chapters }`. With an array of arguments, ffprobe runs with these arguments, and the result is the JSON that it prints.

```js
const { streams, format } = await indium.ffprobe('out.mp4');
```

## `crypto.subtle`

```ts
crypto.subtle: SubtleCrypto
```

{{call crypto.digest crypto.hmac crypto.encrypt crypto.decrypt}}

Computes hashes and signatures, encrypts and decrypts. It works like [`SubtleCrypto`](https://developer.mozilla.org/docs/Web/API/SubtleCrypto) in browsers. The app computes the results with special instructions of the CPU. These algorithms are supported:

| Function | Algorithms |
|---|---|
| `digest` | `SHA-1`, `SHA-256`, `SHA-384`, `SHA-512` |
| `encrypt`, `decrypt` | `AES-CBC`, `AES-CTR`, `AES-GCM` |
| `sign`, `verify` | `HMAC` |
| `generateKey`, `importKey`, `exportKey` | Keys of the algorithms above in the formats `raw` and `jwk` |

- For `AES-GCM`, `iv` needs at least 12 bytes, and `tagLength` can only be 128.
- Other algorithms and parameters throw a `NotSupportedError`.

```js
const key = await crypto.subtle.importKey('raw', keyBytes, 'AES-CBC', false, ['decrypt']);
const plain = await crypto.subtle.decrypt({ name: 'AES-CBC', iv }, key, data);
```
