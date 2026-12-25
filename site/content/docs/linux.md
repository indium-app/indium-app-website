---
title: Linux
nav: Linux
description: Linux 程式寫的守護進程：環境變數、連線、防火牆。
---
# Linux

| | |
|---|---|
| 可用 | [守護進程](daemon.md) |
| 宣告 | [`runtime.env: "linux"`](manifest.md#runtime) |
| 程式 | `linux/arm64`。Go：`CGO_ENABLED=0 GOOS=linux GOARCH=arm64` |
| 函式 | [介面](interface.md) |
| 背景 | App 要開著 |

Indium 在 App 裡模擬 arm64 的 Linux，每個插件一個容器。比 JS 和 WASM 慢。

```json
"type": "daemon",
"runtime": {
  "env": "linux",
  "accepts": { "schemes": ["mfetch"] },
  "image": "alpine:3.22.8",
  "overlay": "overlay.zip",
  "init": "/opt/my-tool/daemon",
  "args": [],
  "port": 7310,
  "ui": { "serve": "runtime", "start": "/" },
  "parameters": ["firewall"],
  "permissions": { "network": ["*"], "sockets": ["tcp"] }
}
```

完整的例子是 `Samples/indium-plugin-linux-fetch`。

## 環境變數

| | |
|---|---|
| `INDIUM_PORT` | 要聽的 vsock 埠，就是 `runtime.port` |
| `INDIUM_DATA` | `/indium/data`，插件的資料夾 |
| `INDIUM_TASKS` | `/indium/tasks`，在跑的任務各有一個 `<任務 id>` 資料夾 |

## 檔案

| | 更新插件或映像之後 | 檔名 |
|---|---|---|
| `/indium/data` | 留著 | [磁碟能放的](fs.md#檔名) |
| `/indium/tasks/<任務 id>` | 屬於任務 | [磁碟能放的](fs.md#檔名) |
| [`runtime.volumes`](manifest.md#runtime) 的資料夾 | 留著 | Linux 能用的都可以 |
| 其他地方 | 清掉，回到映像加 `overlay` | Linux 能用的都可以 |

平常關掉再開，寫過的都還在。

`runtime.volumes` 的資料夾第一次用到時，先複製映像和 `overlay` 裡原有的檔案，之後就和映像無關。改了宣告、不再列出的會清掉。

```json
"runtime": { "volumes": ["/root/.config/rclone", "/var/lib/my-tool"] }
```

`/indium` 下面的資料夾，名稱在 App 裡和磁碟上一模一樣：

| 做了什麼 | 錯誤 |
|---|---|
| 名稱有磁碟不能放的字元 | `EINVAL` |
| 名稱不是 UTF-8 | `EILSEQ` |
| 名稱太長 | `ENAMETOOLONG` |
| 檔案超過磁碟的上限 | `EFBIG` |
| 建立連結、管線、裝置 | `EPERM` |

磁碟的規則可以呼叫 `files.info`，也可以直接讀 `/sys/fs/indium/<major>:<minor>/`，編號是 `stat` 的 `st_dev`：

| 檔案 | |
|---|---|
| `mode` | `direct`：名稱裡外一樣，放不下就拒絕。`escape`：Linux 能用的都可以 |
| `type`、`forbidden`、`max_name` | 和 [`indium.fs.info()`](fs.md#info) 一樣 |
| `case_sensitive`、`normalized`、`reserved`、`sparse`、`permissions` | 同上，`1` 或 `0` |
| `names` | `utf8` 或 `bytes` |
| `max_file` | 同上，`0` 是沒有限制 |

## 掛載

使用者選的檔案和資料夾是 [handle](handle.md)，用它的 `id` 掛載，之後就是一般的檔案：

```sh
mount -t indium d_1a2b3c4d /mnt/movies
mount -t indium -o ro f_5e6f7a8b /mnt/picked
umount /mnt/movies
```

```c
mount("d_1a2b3c4d", "/mnt/movies", "indium", 0, NULL);
```

- 檔案掛上去是一個資料夾，裡面只有那個檔案。
- 掛載點是已經存在的資料夾。
- 名稱的規則和 `/indium` 一樣。
- 使用者收回，或任務結束時自動卸下。已經打開的檔案可以用到關掉。

| | 錯誤 |
|---|---|
| 沒有這個 handle，或已經收回 | `ENOENT` |
| 硬碟沒接 | `ENXIO` |
| 只能讀，但沒有加 `ro`。`mount` 指令會自己加上再試 | `EROFS` |
| 那裡已經掛了 | `EBUSY` |
| 其他類型的檔案系統，或不是 root | `EPERM` |
| `umount` 時還有檔案開著 | `EBUSY` |
| `umount` 的是 Indium 掛的 | `EPERM` |

## 連線

用 `AF_VSOCK` 聽 `$INDIUM_PORT`，60 秒內要接受連線。

```c
struct sockaddr_vm at = { .svm_family = AF_VSOCK, .svm_cid = VMADDR_CID_ANY, .svm_port = atoi(getenv("INDIUM_PORT")) };
int fd = socket(AF_VSOCK, SOCK_STREAM, 0);
bind(fd, (struct sockaddr *)&at, sizeof at);
listen(fd, 1);
```

- 只有 Indium 連得進來。埠是每個插件自己的，不會和別人衝突。
- 不能反過來連到 Indium：`connect` 得到 `ECONNRESET`。
- 要結束時斷線，同時送 `SIGTERM`，5 秒後強制結束。App 進背景時，`stop` 之後 2 秒斷線。

## 格式

每行一個 JSON，一行最多 32 MB。

| `type` | 其他屬性 | |
|---|---|---|
| `hello` | `version` | App 送的第一行 |
| `call` | `id`、`method`、`params` | 呼叫對方的[函式](interface.md)，兩邊都一樣 |
| `reply` | `id`，`result` 或 `error` | 回答 `call` |

- App 呼叫的 `engine.add`、`daemon.request` 一定要回答。其他的只有失敗時需要回答，`engine.start` 失敗就是任務失敗。
- 程式呼叫時不寫 `id`，App 就不回答，適合 `report.*`。
- 不認得的函式請略過。

```json
{ "type": "call", "id": 1, "method": "engine.start", "params": { "begin": { "task": "…", "folder": "/indium/tasks/…", "mark": 7, "descriptor": { } } } }
{ "type": "call", "method": "report.progress", "params": { "task": "…", "progress": { "received": 10, "expected": 100 } } }
{ "type": "call", "method": "report.state", "params": { "task": "…", "state": "completed" } }
{ "type": "call", "id": 7, "method": "subtasks.create", "params": { "task": "…", "order": { "files": [ { "name": "a.iso", "request": { "url": "https://…" } } ] } } }
{ "type": "reply", "id": 1, "result": { "files": { "files": [ { "name": "a.iso", "size": 100 } ] } } }
{ "type": "reply", "id": 2, "error": { "name": "MessageError", "message": "找不到檔案" } }
```

## 影片編解碼

宣告 `"devices": ["video"]` 之後有兩個 V4L2 裝置，用手機的硬體編解碼：

| | 送進去 | 拿出來 |
|---|---|---|
| `/dev/video0` 解碼 | `H264`、`HEVC`、`VP90`、`VP80`、`MPG2`、`MPG4`，晶片支援時還有 `AV01` | `NV12`、`YU12`，10 位元的影片還有 `P010` |
| `/dev/video1` 編碼 | `NV12`、`YU12` | `H264`、`HEVC`、`VP80`、`VP90` |

```sh
ffmpeg -c:v h264_v4l2m2m -i in.mp4 -c:v hevc_v4l2m2m -b:v 4M out.mp4
```

- 介面是 Linux 的[有狀態解碼器](https://docs.kernel.org/userspace-api/media/v4l/dev-decoder.html)和[編碼器](https://docs.kernel.org/userspace-api/media/v4l/dev-encoder.html)，用多平面的格式和 `V4L2_MEMORY_MMAP`。
- 每個緩衝區放一格畫面的壓縮資料。
- 硬體不支援的格式，或 App 在背景用不到硬體時，自動改用軟體。
- 同時最多開 8 個，超過時 `open` 得到 `EBUSY`。
- 沒有編解碼器的平台沒有這兩個檔案，請改用自己的軟體編解碼。

## 加密

CPU 的 AES、PMULL、SHA-1、SHA-2、SHA-512、CRC32 指令都能用，`AT_HWCAP` 和 `/proc/cpuinfo` 看得到。OpenSSL、Go、Rust 的程式庫會自己用。

## 防火牆

- 容器裡自己連自己都可以。其他的要宣告 `sockets`：`tcp`、`udp`；要讓別的裝置連進來，還要 `listen`。
- 被擋的網域查不到，被擋的位址連線時得到 `EPERM`。
- [任務的防火牆](daemon.md#任務的防火牆)由程式遵守：替任務開的每個 socket，連線前標上 `begin.mark`，Indium 就照那個任務的規則擋。做不到的要自己照 `descriptor.firewall` 擋。

```c
setsockopt(fd, SOL_SOCKET, SO_MARK, &mark, sizeof mark);
```

## 授權

程式是獨立的，可以用任何授權。插件包裡別人的 GPL 程式，照它的授權提供原始碼。
