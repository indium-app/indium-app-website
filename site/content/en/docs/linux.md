---
title: Linux
nav: Linux
description: The plug-in's programs, or existing Linux programs, run in an arm64 Linux container.
---
# Linux

With the Linux runtime, a plug-in runs ordinary Linux programs in a container. It suits plug-ins that wrap existing command-line tools or services. The app emulates an arm64 CPU and a Linux system, and each plug-in has its own container. Because the CPU is emulated, programs run more slowly than JavaScript and WASM.

| Item | Content |
|---|---|
| Programs that can be written | [Daemon](daemon.md) |
| Declaration | `image`, `overlay`, `init` and `port` in [`runtime`](manifest.md#runtime) |
| Format of programs | `linux/arm64` |
| Log | stdout, stderr and `log.write` |
| Running in the background | Not supported. The app must stay open |

## Communicating with the app

1. The plug-in puts its program into the `overlay`, a zip or tar file whose content is laid over the `image`.
2. The app starts the container and runs `init`.
3. The program [listens on `$INDIUM_PORT`](#connection) with `AF_VSOCK`, and the app connects to this port.
4. From then on, both sides [send one JSON object per line](#format) on this connection. The app calls [`engine.*` and `daemon.*`](runtime.md#functions-the-app-calls) of the program, and the program calls the [functions](runtime.md#functions-the-program-calls) of the app.

To wrap an existing program, one usually writes a small program for steps 3 and 4 that then starts the existing one.

## Example

This plug-in does the same as [the first plug-in](start.md) and is written in Go:

{{file examples/hello-linux/plugin.json}}

{{file examples/hello-linux/go.mod}}

{{file examples/hello-linux/main.go}}

These commands compile and pack it:

```sh
go mod tidy
CGO_ENABLED=0 GOOS=linux GOARCH=arm64 go build -trimpath -o opt/hello .
zip -r overlay.zip opt
```

`Samples/indium-plugin-linux-fetch` in the app's source code is a more complete example.

## Connection

The program must listen on `$INDIUM_PORT` with `AF_VSOCK` and accept the connection within 60 seconds after it was started.

```c
struct sockaddr_vm at = { .svm_family = AF_VSOCK, .svm_cid = VMADDR_CID_ANY, .svm_port = atoi(getenv("INDIUM_PORT")) };
int fd = socket(AF_VSOCK, SOCK_STREAM, 0);
bind(fd, (struct sockaddr *)&at, sizeof at);
listen(fd, 1);
```

- Only the app and the container itself can connect to this port. Every plug-in has its own ports, so they do not conflict.
- The program cannot connect to the app. `connect` results in `ECONNRESET`.
- To end the program, the app closes the connection and sends `SIGTERM`. It terminates the program 5 seconds later. When the app goes to the background, it closes the connection 2 seconds after `stop`.

## Format

Every line on the connection is a JSON object of up to 32 MB.

| `type` | Other properties | Description |
|---|---|---|
| `hello` | `version` | The first line, sent by the app |
| `call` | `id`, `method`, `params` | Calls a [function](runtime.md#interface) of the other side. Both sides use the same format |
| `reply` | `id`, and `result` or `error` | Answers a `call` |

- Calls of `engine.add` and `daemon.request` by the app must be answered. Other calls only need an answer if they fail. If `engine.start` fails, the task fails.
- The program can leave out `id` when it calls the app. The app then does not answer. This suits `report.*`.
- The program should ignore functions that it does not know.

```json
{ "type": "call", "id": 1, "method": "engine.start", "params": { "begin": { "task": "…", "folder": "/indium/tasks/…", "mark": 7, "descriptor": { } } } }
{ "type": "call", "method": "report.progress", "params": { "task": "…", "progress": { "received": 10, "expected": 100 } } }
{ "type": "call", "method": "report.state", "params": { "task": "…", "state": "completed" } }
{ "type": "call", "id": 7, "method": "subtasks.create", "params": { "task": "…", "order": { "files": [ { "name": "a.iso", "request": { "url": "https://…" } } ] } } }
{ "type": "reply", "id": 1, "result": { "files": { "files": [ { "name": "a.iso", "size": 100 } ] } } }
{ "type": "reply", "id": 2, "error": { "name": "MessageError", "message": "The file was not found" } }
```

## Environment variables

The app sets these environment variables when it starts the program:

| Name | Content |
|---|---|
| `INDIUM_PORT` | The vsock port to listen on, which is `runtime.port` |
| `INDIUM_DATA` | `/indium/data`, the plug-in's own folder |
| `INDIUM_TASKS` | `/indium/tasks`, with a folder for each running task, named after the id of the task |
| `INDIUM_SETTINGS` | `/indium/settings`, the [settings](#settings) of the plug-in, one file for each |

## Files

How long files are kept and which names are supported depends on their location in the container:

| Location | After an update of the plug-in or image | Supported names |
|---|---|---|
| `/indium/data` | Kept | [Names that the disk supports](files.md#file-names) |
| `/indium/tasks/<task id>` | Belongs to the task | [Names that the disk supports](files.md#file-names) |
| Folders in [`runtime.volumes`](manifest.md#runtime) | Kept | All names that Linux supports |
| Everything else | Cleared, back to the content of the image and the `overlay` | All names that Linux supports |

If the program is only closed and started again, everything that was written is kept.

When a folder in `runtime.volumes` is used for the first time, the app copies the files that the image and the `overlay` have there. After that, its content is independent of the image. Folders that are no longer listed after a change of the declaration are cleared.

```json
"runtime": { "volumes": ["/root/.config/rclone", "/var/lib/my-tool"] }
```

Files below `/indium` have exactly the same names in the container and on the disk, so the limits of the disk apply:

| Situation | Error |
|---|---|
| The name contains a character that the disk does not support | `EINVAL` |
| The name is not UTF-8 | `EILSEQ` |
| The name is too long | `ENAMETOOLONG` |
| The file exceeds the size limit of the disk | `EFBIG` |
| Creating a link, a named pipe or a device | `EPERM` |

What the disk supports can be looked up with `files.info`, or read directly from the files in `/sys/fs/indium/<major>:<minor>/`. The numbers are `st_dev` of `stat`.

| File | Content |
|---|---|
| `mode` | `direct`: names are the same in the container and on the disk, and names that the disk does not support are refused. `escape`: all names of Linux are supported |
| `type`, `forbidden`, `max_name` | The same as in [`indium.fs.info()`](files.md#fsinfo) |
| `case_sensitive`, `normalized`, `reserved`, `sparse`, `permissions` | The same as in [`indium.fs.info()`](files.md#fsinfo), as `1` or `0` |
| `names` | `utf8` or `bytes` |
| `max_file` | The same as in [`indium.fs.info()`](files.md#fsinfo). `0` means no limit |

## Settings

The [settings](settings.md) of the plug-in are available as read-only files at `/indium/settings/<name>`. Programs that do not know `indium.wit` can read settings in this way, too:

```sh
exec my-tool --quality "$(cat "$INDIUM_SETTINGS/quality")"
```

- The content of a file is the value of the setting, without a line break at the end. Numbers and switches are text such as `1080` and `true`, and lists are JSON.
- When the user changes settings, the app first updates the files and then sends `engine.settings`. A program that is reading a file at that moment reads the complete old content.
- A setting without a value has no file.
- Settings of the kind `secret` are not written to files. They are available through `context.settings`.
- Settings whose name contains `/` have no file.

## Mounting

Files and folders that the user chose are [handles](types.md#handle). After mounting them by the `id` of the handle, programs can access them as ordinary files:

```sh
mount -t indium d_1a2b3c4d /mnt/movies
mount -t indium -o ro f_5e6f7a8b /mnt/picked
umount /mnt/movies
```

A program can also call `mount` directly:

```c
mount("d_1a2b3c4d", "/mnt/movies", "indium", 0, NULL);
```

- A mounted file appears as a folder that only contains this file.
- The mount point must be an existing folder.
- The supported names are those of `/indium`.
- When the user takes back access or the task ends, everything is unmounted automatically. Files that are already open can be used until they are closed.

| Situation | Error |
|---|---|
| The handle does not exist, or the user has taken back access | `ENOENT` |
| The drive is not connected | `ENXIO` |
| The handle is read-only but `ro` was not given. The `mount` command adds `ro` and tries again | `EROFS` |
| Something else is mounted at the mount point | `EBUSY` |
| The type is `real`, `erofs` or `dbfs`, or the user is not root | `EPERM` |
| Files are still open while unmounting | `EBUSY` |
| The mount to be unmounted was made by the app | `EINVAL` |

## Video encoding and decoding

With the declaration `"devices": ["video"]`, the container has two V4L2 devices. They are available on all platforms.

| Device | Input formats | Output formats |
|---|---|---|
| `/dev/video0` (decoder) | `H264`, `HEVC`, `VP90`, `VP80`, `MPG2`, `MPG4`, and `AV01` if the chip supports it | `NV12`, `YU12`, and `P010` for 10-bit video |
| `/dev/video1` (encoder) | `NV12`, `YU12` | `H264`, `HEVC`, `VP80`, `VP90` |

Programs that support V4L2 can use them directly, for example FFmpeg:

```sh
ffmpeg -c:v h264_v4l2m2m -i in.mp4 -c:v hevc_v4l2m2m -b:v 4M out.mp4
```

- The devices follow the Linux interfaces of [stateful decoders](https://docs.kernel.org/userspace-api/media/v4l/dev-decoder.html) and [encoders](https://docs.kernel.org/userspace-api/media/v4l/dev-encoder.html), with multi-planar formats and `V4L2_MEMORY_MMAP`.
- Each buffer holds the compressed data of one frame.
- The hardware is used where possible. Software is used automatically if the hardware does not support a format, if the hardware is not available while the app is in the background, or if the platform has no hardware for it.
- Up to 8 can be open at the same time. Beyond that, `open` results in `EBUSY`.

## Encryption

Programs can use the AES, PMULL, SHA-1, SHA-2, SHA-512 and CRC32 instructions of the CPU. `AT_HWCAP` and `/proc/cpuinfo` list them. OpenSSL and the libraries of Go and Rust use them automatically.

## Firewall

- Connections inside the container are not restricted. Other connections need `tcp` or `udp` in `sockets`. To let other devices connect to the container, `listen` is needed as well.
- Blocked domains cannot be looked up, and connecting to a blocked address results in `EPERM`.
- The program itself must follow the [firewall of a task](daemon.md#firewall-of-a-task). If it marks each socket for a task with `begin.mark` before connecting, the app applies the rules of that task. For connections that cannot be marked, the program must check `descriptor.firewall` itself.

```c
setsockopt(fd, SOL_SOCKET, SO_MARK, &mark, sizeof mark);
```

## Licence

Programs in the container are independent of the app and can have any licence. A plug-in that contains GPL programs of others must provide their source code as that licence requires.
