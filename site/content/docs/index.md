---
title: 寫一個 Indium 插件
nav: 開始
description: 從十幾行 JavaScript 開始，讓 Indium 看懂一個網站的連結。
---
# 寫一個 Indium 插件

插件是一個資料夾：一份 `plugin.json` 說明自己是誰、要什麼權限，加上你的程式。
不管插件怎麼做，結果都一樣：使用者的「下載」分頁多了一個**任務**，也就是一個檔案或一個資料夾。

## 插件能做的事

| 想做的事 | 看哪一頁 |
|---|---|
| 看懂某個網站的連結，找出真正的檔案 | [解析連結](resolve.md) |
| 做一個自己的操作畫面 | [操作畫面](ui.md) |
| 讓使用者逛網站，順手下載 | [瀏覽器](browser.md) |
| 用自己的方法下載，或下載後再處理 | [自己的引擎](engine.md) |
| 需要登入的網站 | [登入](login.md) |
| 一直開著、管理很多任務的服務 | [守護進程](daemon.md) |
| 用 Go、Rust、C 寫 | [WASM](wasm.md)、[Linux 程式](linux.md) |
| 用現成的 Gopeed 擴充或使用者腳本 | [Gopeed 和使用者腳本](compat.md) |

一個插件可以同時做好幾件。

## 第一個插件

假設 `photos.example` 上有相簿，網址是 `https://photos.example/album/42`。這個插件把相簿變成一個資料夾任務。

建立一個資料夾 `album`，放兩個檔案。

{{file examples/album/plugin.json}}

- `accepts` 說它認得哪些連結。使用者貼上符合的連結時，Indium 就會問這個插件。
- `operation` 是**操作區**：和使用者有關的程式都在這裡。
- `permissions` 是它能做的事。這個插件只能連到 `photos.example`，連別的網站會失敗。
- `newTask` 是新增下載視窗裡多出來的選項。

{{file examples/album/operation.js}}

就這樣。檔案由 Indium 下載，在背景也會繼續，你不用處理進度、暫停或續傳。

## 試試看

從資料夾安裝插件是**完整版**的功能，App Store 版不行。

1. 把 `album` 資料夾放進 iPhone 的「檔案」App，或用 AirDrop 傳過去。
2. 打開 Indium 的「插件」分頁，按 +，選「從資料夾或 .user.js 安裝插件」，選那個資料夾。
   沒有這個選項的話，到「設定 → 更新源」打開「未簽名插件」。
3. 在「下載」分頁按 +，貼上一個符合的連結，按「預覽」。

改了程式就再安裝一次，設定和儲存的資料會留著。

`console.log` 和 `indium.log` 印的東西，以及沒接住的錯誤，都在插件設定頁最下面的「紀錄」。

> 還沒有現成的完整版可以下載。現在要從[原始碼](https://github.com/HuJK/indium-download-manager)自己編譯，模擬器就可以跑。

## 完整的範例

上面的 `photos.example` 是假的網站。這些是真的能跑的插件，都在原始碼的 `Samples` 資料夾：

| 插件 | 示範什麼 |
|---|---|
| `indium-plugin-web-media` | 瀏覽器、嗅探影片和音訊、工具列面板 |
| `indium-plugin-ipfs` | 守護進程、共用資料、自己的介面、一直加檔案的任務 |
| `indium-plugin-unpack` | 用 Go 寫的 WASM 引擎，下載後解壓縮 |
| `indium-plugin-linux-fetch` | 用 Go 寫的 Linux 程式，多連線下載 |

寫好之後，看[上架](publish.md)。
