---
title: Indium 插件 API
nav: 概觀
description: 插件的組成、每個模組，和它們在哪裡可以用。
---
# Indium 插件 API

插件是一個資料夾：[`plugin.json`](manifest.md)，加上它的程式。程式分四區，各寫各的，需要哪個寫哪個。它們怎麼配合見[架構](architecture.md)。

| 區 | `plugin.json` | 用途 |
|---|---|---|
| UI | [`operation`](manifest.md#operation) | 畫面、瀏覽器，請使用者新增任務 |
| Task | [`engine`](manifest.md#engine) | 解析連結和檔案、下載，每個任務一份 |
| Setting | [`settings`](settings.md)、[`accounts`](accounts.md) | 設定、登入 |
| UserScript | [`operation.scripts`](scripts.md) | 網頁裡的腳本 |

任務都從新增下載視窗建立：

1. 使用者貼連結、選檔案，或 UI 呼叫 [`tasks.create`](tasks.md#create)。
2. Task 的 [`onAdd`](engine.md#onadd) 回答裡面有哪些檔案。
3. 使用者勾選、確認，Task 的 [`onStart`](engine.md#onstart) 開始下載。沒有寫 `onStart` 時，由[內建的引擎](types.md#引擎)下載。

## 範例

{{file examples/album/plugin.json}}

{{file examples/album/engine.js}}

## 模組

| 模組 | UI | Task | [守護進程](daemon.md) | 權限 |
|---|---|---|---|---|
| [`indium.operation`](operation.md) | ✓ | | ✓ | |
| [`indium.tasks`](tasks.md) | ✓ | | ✓ | `tasks` |
| [`indium.browser`](browser.md) | ✓ | | ✓ | `web` |
| [`indium.on`](events.md) | ✓ | `settings` | ✓ | |
| [`indium.engine`](engine.md) | | ✓ | ✓ | |
| [`indium.progress`、`files`、`state`、`save`、`setFileName`](report.md) | | ✓ | `task(id)` | |
| [`indium.create`](subtasks.md) | | ✓ | `task(id)` | `network` |
| [`indium.fs`](fs.md) | | ✓ | ✓ | |
| [`indium.ffmpeg`、`ffprobe`](media.md) | | ✓ | `task(id)` | |
| [`indium.web`](web.md) | ✓ | ✓ | ✓ | `web` |
| [`indium.prompt`](prompt.md) | ✓ | ✓ | ✓ | `web`：只有 `web()` 要 |
| [`indium.settings`](settings.md) | ✓ | ✓ | ✓ | |
| [`indium.jar`](accounts.md) | ✓ | ✓ | ✓ | `cookies` |
| [`indium.texts`、`language`、`languages`](locales.md) | ✓ | ✓ | ✓ | |
| [`fetch`](fetch.md) | ✓ | ✓ | ✓ | `network` |
| [`indium.net`](net.md) | ✓ | ✓ | ✓ | `sockets` |
| [`indium.storage`](storage.md) | ✓ | ✓ | ✓ | `storage` |
| [`indium.daemon`、`indium.task`](daemon.md) | | | ✓ | |

`task(id)`：用 [`indium.task(id)`](daemon.md#task) 底下的同名函式。

## 記法

- 簽名用 TypeScript 的寫法。型別的名稱只用在文件裡，程式裡沒有。
- `?` 是可以不寫。
- 沒有權限的函式丟出 `TypeError`。

## 安裝到 App

要用完整版，目前從[原始碼](https://github.com/HuJK/indium-download-manager)編譯，模擬器就能跑。

1. 「設定 → 更新源」，打開「未簽名插件」。
2. 把插件資料夾放進「檔案」App。
3. 「插件 → 管理」，按右上角的資料夾按鈕，選那個資料夾。

改了就把 `version` 加大再裝一次，設定和資料會留著。版本沒變時，正在跑的程式和 `engine` 的宣告還是舊的。[紀錄](runtime.md#log)在插件設定頁的最下面。也可以在電腦上開[開發用的插件目錄](https://github.com/HuJK/indium-download-manager/tree/main/Samples/dev-server)，在 App 裡更新。

## 完整的插件

| 原始碼 | |
|---|---|
| `App/PreinstalledPlugins/web-media` | 瀏覽器：找影片、判斷下載、錄製 |
| `Samples/indium-plugin-ipfs` | JS 守護進程 |
| `Samples/indium-plugin-unpack` | Rust 寫的 WASM Task |
| `Samples/indium-plugin-linux-fetch` | Go 寫的 Linux 守護進程 |
