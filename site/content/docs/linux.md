---
title: Linux
nav: Linux
description: 在 arm64 的 Linux 容器裡執行插件的程式，或執行現成的 Linux 程式。
---
# Linux

Linux runtime 讓插件在容器裡執行一般的 Linux 程式，適合用來包裝現成的命令列工具或服務。App 模擬 arm64 的 CPU 和 Linux 系統，每個插件有自己的容器。由於 CPU 是模擬的，執行速度比 JavaScript 和 WASM 慢。

| 項目 | 內容 |
|---|---|
| 可以撰寫的程式 | [守護進程](daemon.md) |
| 宣告 | [`runtime`](manifest.md#runtime) 的 `image`、`overlay`、`init` 和 `port` |
| 程式的格式 | `linux/arm64` |
| 紀錄 | stdout、stderr 和 `log.write` |
| 背景執行 | 不支援，App 必須保持開啟 |

## 和 App 溝通

1. 插件把程式放進 `overlay`。這是一個 zip 或 tar 檔，內容會覆蓋在 `image` 上。
2. App 啟動容器，並執行 `init`。
3. 程式用 `AF_VSOCK` [監聽 `$INDIUM_PORT`](#連線)，App 連線到這個埠。
4. 之後雙方在這條連線上，[每行傳送一個 JSON](#格式)。App 呼叫程式的 [`engine.*` 和 `daemon.*`](runtime.md#app-呼叫的函式)，程式呼叫 App 的[函式](runtime.md#程式呼叫的函式)。

包裝現成的程式時，通常另外撰寫一支小程式負責第 3 和第 4 步，再由它啟動現成的程式。

## 範例

以下的插件和[第一個插件](start.md)的功能相同，以 Go 撰寫：

{{file examples/hello-linux/plugin.json}}

{{file examples/hello-linux/go.mod}}

{{file examples/hello-linux/main.go}}

編譯和打包的指令如下：

```sh
go mod tidy
CGO_ENABLED=0 GOOS=linux GOARCH=arm64 go build -trimpath -o opt/hello .
zip -r overlay.zip opt
```

App 原始碼的 `Samples/indium-plugin-linux-fetch` 是比較完整的例子。

## 連線

程式必須用 `AF_VSOCK` 監聽 `$INDIUM_PORT`，並在啟動後 60 秒內接受連線。

```c
struct sockaddr_vm at = { .svm_family = AF_VSOCK, .svm_cid = VMADDR_CID_ANY, .svm_port = atoi(getenv("INDIUM_PORT")) };
int fd = socket(AF_VSOCK, SOCK_STREAM, 0);
bind(fd, (struct sockaddr *)&at, sizeof at);
listen(fd, 1);
```

- 只有 App 和容器自己可以連到這個埠。每個插件的埠是獨立的，不會互相衝突。
- 程式不能主動連到 App，`connect` 會得到 `ECONNRESET`。
- 需要結束程式時，App 會中斷連線並送出 `SIGTERM`，5 秒後強制結束。App 進入背景時，在呼叫 `stop` 的 2 秒後中斷連線。

## 格式

連線上每行是一個 JSON 物件，一行最多 32 MB。

| `type` | 其他屬性 | 說明 |
|---|---|---|
| `hello` | `version` | App 送出的第一行 |
| `call` | `id`、`method`、`params` | 呼叫對方的[函式](runtime.md#介面)，雙方使用相同的格式 |
| `reply` | `id`，以及 `result` 或 `error` | 回答一個 `call` |

- App 呼叫的 `engine.add` 和 `daemon.request` 一定要回答。其他函式只有失敗時才需要回答。`engine.start` 失敗時，任務就會失敗。
- 程式呼叫 App 時可以省略 `id`，App 就不會回答。這種寫法適合 `report.*`。
- 程式應該略過不認得的函式。

```json
{ "type": "call", "id": 1, "method": "engine.start", "params": { "begin": { "task": "…", "folder": "/indium/tasks/…", "mark": 7, "descriptor": { } } } }
{ "type": "call", "method": "report.progress", "params": { "task": "…", "progress": { "received": 10, "expected": 100 } } }
{ "type": "call", "method": "report.state", "params": { "task": "…", "state": "completed" } }
{ "type": "call", "id": 7, "method": "subtasks.create", "params": { "task": "…", "order": { "files": [ { "name": "a.iso", "request": { "url": "https://…" } } ] } } }
{ "type": "reply", "id": 1, "result": { "files": { "files": [ { "name": "a.iso", "size": 100 } ] } } }
{ "type": "reply", "id": 2, "error": { "name": "MessageError", "message": "找不到檔案" } }
```

## 環境變數

App 啟動程式時，會設定以下的環境變數：

| 名稱 | 內容 |
|---|---|
| `INDIUM_PORT` | 要監聽的 vsock 埠，也就是 `runtime.port` |
| `INDIUM_DATA` | `/indium/data`，插件自己的資料夾 |
| `INDIUM_TASKS` | `/indium/tasks`，每個執行中的任務各有一個以任務 id 命名的資料夾 |
| `INDIUM_SETTINGS` | `/indium/settings`，插件的[設定](#設定)，每項設定一個檔案 |

## 檔案

容器裡不同位置的檔案，保留的時間和支援的檔名不同：

| 位置 | 更新插件或映像之後 | 支援的檔名 |
|---|---|---|
| `/indium/data` | 保留 | [磁碟支援的名稱](files.md#檔名) |
| `/indium/tasks/<任務 id>` | 屬於任務 | [磁碟支援的名稱](files.md#檔名) |
| [`runtime.volumes`](manifest.md#runtime) 的資料夾 | 保留 | Linux 支援的所有名稱 |
| 其他位置 | 清除，回到映像加上 `overlay` 的內容 | Linux 支援的所有名稱 |

只是關閉再重新啟動時，所有寫入的內容都會保留。

`runtime.volumes` 的資料夾第一次使用時，App 會複製映像和 `overlay` 裡原有的檔案，之後的內容就和映像無關。更改宣告後，不再列出的資料夾會被清除。

```json
"runtime": { "volumes": ["/root/.config/rclone", "/var/lib/my-tool"] }
```

`/indium` 底下的檔案，名稱在容器裡和磁碟上完全相同，因此受到磁碟的限制：

| 情況 | 錯誤 |
|---|---|
| 名稱包含磁碟不支援的字元 | `EINVAL` |
| 名稱不是 UTF-8 | `EILSEQ` |
| 名稱太長 | `ENAMETOOLONG` |
| 檔案超過磁碟的大小上限 | `EFBIG` |
| 建立連結、具名管線或裝置 | `EPERM` |

磁碟的特性可以用 `files.info` 查詢，也可以直接讀取 `/sys/fs/indium/<major>:<minor>/` 裡的檔案。編號是 `stat` 的 `st_dev`。

| 檔案 | 內容 |
|---|---|
| `mode` | `direct` 表示名稱在容器裡和磁碟上相同，磁碟不支援的名稱會被拒絕。`escape` 表示支援 Linux 的所有名稱 |
| `type`、`forbidden`、`max_name` | 和 [`indium.fs.info()`](files.md#fsinfo) 相同 |
| `case_sensitive`、`normalized`、`reserved`、`sparse`、`permissions` | 和 [`indium.fs.info()`](files.md#fsinfo) 相同，以 `1` 或 `0` 表示 |
| `names` | `utf8` 或 `bytes` |
| `max_file` | 和 [`indium.fs.info()`](files.md#fsinfo) 相同，`0` 表示沒有限制 |

## 設定

插件的[設定](settings.md)以唯讀檔案的形式放在 `/indium/settings/<名稱>`。即使程式不支援 `indium.wit`，也能用這種方式讀取設定：

```sh
exec my-tool --quality "$(cat "$INDIUM_SETTINGS/quality")"
```

- 檔案的內容就是設定的值，結尾沒有換行。數字和開關寫成 `1080`、`true` 這樣的文字，清單則是 JSON。
- 使用者更改設定時，App 先更新檔案，再送出 `engine.settings`。正在讀取檔案的程式會讀到完整的舊內容。
- 沒有值的設定沒有檔案。
- `secret` 種類的設定不會寫成檔案，必須用 `context.settings` 取得。
- 名稱包含 `/` 的設定沒有檔案。

## 掛載

使用者選擇的檔案和資料夾是 [handle](types.md#handle)。用 handle 的 `id` 掛載之後，程式就能以一般的檔案存取：

```sh
mount -t indium d_1a2b3c4d /mnt/movies
mount -t indium -o ro f_5e6f7a8b /mnt/picked
umount /mnt/movies
```

在程式裡可以直接呼叫 `mount`：

```c
mount("d_1a2b3c4d", "/mnt/movies", "indium", 0, NULL);
```

- 掛載檔案時，掛載點會成為一個資料夾，裡面只有該檔案。
- 掛載點必須是已經存在的資料夾。
- 支援的檔名和 `/indium` 相同。
- 使用者收回權限或任務結束時，會自動卸載。已經打開的檔案可以繼續使用，直到關閉為止。

| 情況 | 錯誤 |
|---|---|
| handle 不存在，或使用者已經收回權限 | `ENOENT` |
| 硬碟沒有連接 | `ENXIO` |
| handle 是唯讀的，但沒有指定 `ro`。`mount` 指令會自動加上 `ro` 再試一次 | `EROFS` |
| 掛載點已經掛載了其他內容 | `EBUSY` |
| 掛載類型是 `real`、`erofs` 或 `dbfs`，或執行的使用者不是 root | `EPERM` |
| 卸載時仍有打開的檔案 | `EBUSY` |
| 卸載的對象是由 App 掛載的 | `EINVAL` |

## 影片編解碼

宣告 `"devices": ["video"]` 之後，容器裡會有兩個 V4L2 裝置。所有平台都支援這項功能。

| 裝置 | 輸入的格式 | 輸出的格式 |
|---|---|---|
| `/dev/video0`（解碼） | `H264`、`HEVC`、`VP90`、`VP80`、`MPG2`、`MPG4`。晶片支援時還有 `AV01` | `NV12`、`YU12`。10 位元的影片還有 `P010` |
| `/dev/video1`（編碼） | `NV12`、`YU12` | `H264`、`HEVC`、`VP80`、`VP90` |

支援 V4L2 的程式可以直接使用，例如 FFmpeg：

```sh
ffmpeg -c:v h264_v4l2m2m -i in.mp4 -c:v hevc_v4l2m2m -b:v 4M out.mp4
```

- 裝置遵循 Linux 的[有狀態解碼器](https://docs.kernel.org/userspace-api/media/v4l/dev-decoder.html)和[編碼器](https://docs.kernel.org/userspace-api/media/v4l/dev-encoder.html)介面，使用多平面的格式和 `V4L2_MEMORY_MMAP`。
- 每個緩衝區存放一格畫面的壓縮資料。
- 可以使用硬體時，由硬體處理。以下的情況會自動改用軟體：硬體不支援該格式、App 在背景時無法使用硬體，或平台沒有硬體編解碼功能。
- 最多可以同時打開 8 個，超過時 `open` 會得到 `EBUSY`。

## 加密

程式可以使用 CPU 的 AES、PMULL、SHA-1、SHA-2、SHA-512 和 CRC32 指令，`AT_HWCAP` 和 `/proc/cpuinfo` 會列出這些功能。OpenSSL 以及 Go 和 Rust 的程式庫會自動使用這些指令。

## 防火牆

- 容器內部的連線不受限制。其他連線需要宣告 `sockets` 的 `tcp` 或 `udp`。要讓其他裝置連入時，還需要 `listen`。
- 被阻擋的網域無法查詢，連到被阻擋的位址時會得到 `EPERM`。
- [任務的防火牆](daemon.md#任務的防火牆)由程式自己遵守。替任務建立 socket 時，在連線之前標上 `begin.mark`，App 就會套用該任務的規則。無法標記的連線，程式必須自行依照 `descriptor.firewall` 判斷。

```c
setsockopt(fd, SOL_SOCKET, SO_MARK, &mark, sizeof mark);
```

## 授權

容器裡的程式獨立於 App，可以使用任何授權。插件包含其他人的 GPL 程式時，必須依照該授權提供原始碼。
