---
title: Linux
nav: Linux
description: env: "linux"。arm64 的 Linux 容器，跑你的程式或現成的程式。
---
# Linux

| | |
|---|---|
| 可以寫 | [守護進程](daemon.md) |
| 宣告 | [`runtime`](manifest.md#runtime)：`image`、`overlay`、`init`、`port` |
| 程式 | `linux/arm64` |
| 紀錄 | stdout、stderr、`log.write` |
| 背景 | App 要開著 |

App 裡模擬 arm64 的 Linux，每個插件一個容器。比 JS 和 WASM 慢。

## 接上 App

1. 把程式放進 `overlay`，一個 zip 或 tar，蓋在 `image` 上面。
2. App 啟動容器，執行 `init`。
3. 你的程式用 `AF_VSOCK` [聽 `$INDIUM_PORT`](#連線)。App 連進來。
4. 之後兩邊在這條連線上[一行送一個 JSON](#格式)：App 呼叫你的 [`engine.*`、`daemon.*`](runtime.md#app-呼叫你的)，你呼叫 App 的[函式](runtime.md#你的程式呼叫的)。

要包現成的程式，寫一支小程式做第 3、4 步，由它啟動現成的那支。

## 範例

和[第一個插件](start.md)一樣，用 Go 寫：

{{file examples/hello-linux/plugin.json}}

{{file examples/hello-linux/go.mod}}

{{file examples/hello-linux/main.go}}

```sh
go mod tidy
CGO_ENABLED=0 GOOS=linux GOARCH=arm64 go build -trimpath -o opt/hello .
zip -r overlay.zip opt
```

大一點的例子是 `Samples/indium-plugin-linux-fetch`。

## 連線

用 `AF_VSOCK` 聽 `$INDIUM_PORT`，60 秒內要接受連線。

```c
struct sockaddr_vm at = { .svm_family = AF_VSOCK, .svm_cid = VMADDR_CID_ANY, .svm_port = atoi(getenv("INDIUM_PORT")) };
int fd = socket(AF_VSOCK, SOCK_STREAM, 0);
bind(fd, (struct sockaddr *)&at, sizeof at);
listen(fd, 1);
```

- 只有 App 和容器自己連得進來。埠是每個插件自己的，不會和別人衝突。
- 不能反過來連到 App：`connect` 得到 `ECONNRESET`。
- 要結束時斷線，同時送 `SIGTERM`，5 秒後強制結束。App 進背景時，`stop` 之後 2 秒斷線。

## 格式

每行一個 JSON，一行最多 32 MB。

| `type` | 其他屬性 | |
|---|---|---|
| `hello` | `version` | App 送的第一行 |
| `call` | `id`、`method`、`params` | 呼叫對方的[函式](runtime.md#介面)，兩邊都一樣 |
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

## 環境變數

| | |
|---|---|
| `INDIUM_PORT` | 要聽的 vsock 埠，就是 `runtime.port` |
| `INDIUM_DATA` | `/indium/data`，插件的資料夾 |
| `INDIUM_TASKS` | `/indium/tasks`，在跑的任務各有一個 `<任務 id>` 資料夾 |
| `INDIUM_SETTINGS` | `/indium/settings`，[設定](#設定)，每個一個檔案 |

## 檔案

| | 更新插件或映像之後 | 檔名 |
|---|---|---|
| `/indium/data` | 留著 | [磁碟能放的](files.md#檔名) |
| `/indium/tasks/<任務 id>` | 屬於任務 | [磁碟能放的](files.md#檔名) |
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
| 建立連結、具名管線、裝置 | `EPERM` |

磁碟的規則可以呼叫 `files.info`，也可以直接讀 `/sys/fs/indium/<major>:<minor>/`，編號是 `stat` 的 `st_dev`：

| 檔案 | |
|---|---|
| `mode` | `direct`：名稱裡外一樣，放不下就拒絕。`escape`：Linux 能用的都可以 |
| `type`、`forbidden`、`max_name` | 和 [`indium.fs.info()`](files.md#fsinfo) 一樣 |
| `case_sensitive`、`normalized`、`reserved`、`sparse`、`permissions` | 同上，`1` 或 `0` |
| `names` | `utf8` 或 `bytes` |
| `max_file` | 同上，`0` 是沒有限制 |

## 設定

`/indium/settings/<名稱>` 是[設定](settings.md)的值，唯讀。不認得 `indium.wit` 的程式也能用：

```sh
exec my-tool --quality "$(cat "$INDIUM_SETTINGS/quality")"
```

- 內容就是值，後面沒有換行。數字和開關是 `1080`、`true`，清單是 JSON。
- 使用者改了就換成新的，然後才送 `engine.settings`。讀到一半的程式讀完的是舊的。
- 沒有值就沒有檔案。
- `secret` 型的不在這裡，用 `context.settings` 拿。
- 名稱有 `/` 的沒有檔案。

## 掛載

使用者選的檔案和資料夾是 [handle](types.md#handle)，用它的 `id` 掛載，之後就是一般的檔案：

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
| `real`、`erofs`、`dbfs`，或不是 root | `EPERM` |
| `umount` 時還有檔案開著 | `EBUSY` |
| `umount` 的是 App 掛的 | `EINVAL` |

## 影片編解碼

宣告 `"devices": ["video"]` 之後有兩個 V4L2 裝置，每個平台都有：

| | 送進去 | 拿出來 |
|---|---|---|
| `/dev/video0` 解碼 | `H264`、`HEVC`、`VP90`、`VP80`、`MPG2`、`MPG4`，晶片支援時還有 `AV01` | `NV12`、`YU12`，10 位元的影片還有 `P010` |
| `/dev/video1` 編碼 | `NV12`、`YU12` | `H264`、`HEVC`、`VP80`、`VP90` |

```sh
ffmpeg -c:v h264_v4l2m2m -i in.mp4 -c:v hevc_v4l2m2m -b:v 4M out.mp4
```

- 介面是 Linux 的[有狀態解碼器](https://docs.kernel.org/userspace-api/media/v4l/dev-decoder.html)和[編碼器](https://docs.kernel.org/userspace-api/media/v4l/dev-encoder.html)，用多平面的格式和 `V4L2_MEMORY_MMAP`。
- 每個緩衝區放一格畫面的壓縮資料。
- 有硬體時用硬體。硬體不支援的格式、App 在背景用不到硬體時，或平台沒有硬體編解碼時，自動改用軟體。
- 同時最多開 8 個，超過時 `open` 得到 `EBUSY`。

## 加密

CPU 的 AES、PMULL、SHA-1、SHA-2、SHA-512、CRC32 指令都能用，`AT_HWCAP` 和 `/proc/cpuinfo` 看得到。OpenSSL、Go、Rust 的程式庫會自己用。

## 防火牆

- 容器裡自己連自己都可以。其他的要宣告 `sockets`：`tcp`、`udp`；要讓別的裝置連進來，還要 `listen`。
- 被擋的網域查不到，被擋的位址連線時得到 `EPERM`。
- [任務的防火牆](daemon.md#任務的防火牆)由程式遵守：替任務開的每個 socket，連線前標上 `begin.mark`，App 就照那個任務的規則擋。做不到的要自己照 `descriptor.firewall` 擋。

```c
setsockopt(fd, SOL_SOCKET, SO_MARK, &mark, sizeof mark);
```

## 授權

程式是獨立的，可以用任何授權。插件包裡別人的 GPL 程式，照它的授權提供原始碼。
