---
title: 架構
nav: 架構
description: 插件分成哪幾層，程式什麼時候在跑，每種環境怎麼和 App 溝通。
---
# 架構

![插件的架構：plugin.json 宣告；程式透過互動和 IO 兩條路和外面溝通；程式有兩種，task 分成 UI 和 Task，daemon 只有一份](/assets/architecture.svg)

| 層 | |
|---|---|
| 宣告 | [`plugin.json`](manifest.md)：什麼時候找這個插件、交給它什麼、它能做什麼。別的插件也能指名[用它的 Task](types.md#引擎) |
| 互動 | 任務、畫面、設定、提問，和 App 交來的 [handle](handle.md)。每種環境的[函式一樣](interface.md)，只有傳法不同 |
| IO | 檔案、網路，和交給硬體加速的影音、加密。只碰得到[權限和防火牆](permissions.md)允許的 |
| 邏輯 | 插件的程式，跑在沙盒裡。要做的事都經過互動和 IO |

[網頁腳本](scripts.md)跑在網頁裡，不在這幾層。

## 程式

| `type` | 程式 | `env` | 什麼時候在跑 |
|---|---|---|---|
| `task` | UI，整個插件一份 | `js` | [畫面或分頁開著時](operation.md#生命週期)，最後一個關掉就結束 |
| | Task，每個任務一份 | `js`、`wasm` | [任務進行時](engine.md#生命週期)，中間可能結束再啟動 |
| `daemon` | 整個插件一份 | `js`、`wasm`、`linux` | [有事做時](daemon.md#生命週期)，閒置 30 秒後結束 |

UI 和 Task 看不到對方的變數。共用的有：

- [`indium.settings`](settings.md)：使用者的設定；
- [`indium.storage`](storage.md)：插件自己的資料；
- [`indium.jar`](accounts.md)：登入。

一個任務要用的東西，由 UI 寫在 [`tasks.create`](tasks.md#create)，使用者確認後交給 Task。

## 環境

| `env` | 互動 | 檔案 | 網路 | 加速 |
|---|---|---|---|---|
| `js` | 呼叫 `indium.*`，App 呼叫註冊的函式 | [`indium.fs`](fs.md) | [`fetch`](fetch.md)、[`indium.net`](net.md) | [`indium.ffmpeg`](media.md)、[`crypto.subtle`](runtime.md#加密) |
| [`wasm`](wasm.md) | 呼叫匯入的函式，App 呼叫匯出的函式 | WASI：`/task`，或 `/tasks`、`/data` | WASI 的 socket 和 HTTP、`http.fetch` | [`media`](interface.md)、[`crypto`](wasm.md#加密) |
| [`linux`](linux.md) | vsock，一行一個 JSON | `/indium/tasks`、`/indium/data` | 系統的 socket、`http.fetch` | [V4L2 裝置](linux.md#影片編解碼)、[`media`](interface.md)、[CPU 的加密指令](linux.md#加密) |
