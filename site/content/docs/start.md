---
title: 第一個插件
nav: 第一個插件
description: 兩個檔案，收 hello:// 開頭的連結，做出一個文字檔。
---
# 第一個插件

建立資料夾 `hello`，放兩個檔案。

{{file examples/hello/plugin.json}}

{{file examples/hello/engine.js}}

## 安裝

要用完整版，目前從[原始碼](https://github.com/HuJK/indium-download-manager)編譯，模擬器就能跑。

1. 「設定 → 更新源」，打開「未簽名插件」。
2. 把資料夾放進「檔案」App。
3. 「插件 → 管理」，按右上角的資料夾按鈕，選那個資料夾。

## 執行

1. 新增下載，貼上 `hello://world`。檔名變成 `world.txt`，是 `onAdd` 回答的。
2. 按「下載」。App 呼叫 `onStart`，檔案出現在下載的資料夾。

改了程式，把 `version` 加大再安裝一次。設定和資料會留著。沒有加大的話，正在跑的程式和 `engine` 的宣告還是舊的。

`indium.log()` 和沒接住的錯誤在插件設定頁最下面的[紀錄](runtime.md#紀錄)裡。

## 下載真的檔案

只要回答檔案在哪裡。沒有寫 `onStart`，就由 App 下載：續傳、背景、進度都不用管。

{{file examples/album/plugin.json}}

{{file examples/album/engine.js}}

`network` 要列出每一台會連的主機，見[權限](permissions.md)。

## 接下來

- [要寫哪些](index.md#要寫哪些)：依想做的事選。
- [`plugin.json`](manifest.md)：全部的欄位。
- [打包](package.md)：做給別人用。

完整的插件，在 App 的原始碼裡：

| | |
|---|---|
| `App/PreinstalledPlugins/web-media` | 瀏覽器：找影片、判斷下載、錄製 |
| `Samples/indium-plugin-hello` | 畫面、翻譯、選資料夾 |
| `Samples/indium-plugin-ipfs` | JS 守護進程 |
| `Samples/indium-plugin-unpack` | Rust 寫的 WASM Task |
| `Samples/indium-plugin-linux-fetch` | Go 寫的 Linux 守護進程 |
