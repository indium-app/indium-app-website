---
title: 第一個插件
nav: 第一個插件
description: 用兩個檔案做出一個可以執行的插件，處理 hello:// 開頭的連結，並產生一個文字檔。
---
# 第一個插件

這一章用兩個檔案做出一個可以執行的插件。它處理 `hello://` 開頭的連結，並在下載資料夾裡產生一個文字檔。過程包含撰寫、安裝和執行，不需要任何開發工具。

首先建立一個名為 `hello` 的資料夾，並放入以下兩個檔案。`plugin.json` 是宣告，說明插件的名稱、程式的檔名和處理的連結：

{{file examples/hello/plugin.json}}

`engine.js` 是程式。它註冊兩個函式：`onAdd` 在使用者貼上連結時執行，回傳連結裡的檔案；`onStart` 在任務開始時執行，負責產生檔案：

{{file examples/hello/engine.js}}

## 安裝

從資料夾安裝插件需要完整版。完整版可以從[首頁](../index.html)下載，也可以從[原始碼](https://github.com/HuJK/indium-download-manager)編譯，並在模擬器裡執行。

1. 在「設定 → 更新源」打開「未簽名插件」。
2. 把 `hello` 資料夾放到裝置上。在 iPhone 和 iPad 上放進「檔案」App。
3. 在「插件 → 管理」按右上角的資料夾按鈕，選擇這個資料夾。

## 執行

1. 新增一個下載，並貼上 `hello://world`。檔名會顯示為 `world.txt`，這是 `onAdd` 回傳的結果。
2. 按下「下載」。App 呼叫 `onStart`，檔案隨後出現在下載資料夾裡。

修改程式之後，要把 `version` 加大並重新安裝。更新時會保留設定和資料。如果版本沒有加大，正在執行的程式和 `engine` 的宣告仍然是舊的。

`indium.log()` 的輸出和程式沒有處理的錯誤，會記錄在插件設定頁最下方的[紀錄](runtime.md#紀錄)裡。

## 下載實際的檔案

大部分的插件只需要告訴 App 檔案在哪裡。插件沒有提供 `onStart` 時，由 App 負責下載，包括續傳、背景下載和進度。以下的插件把一個相簿連結解析成多張相片：

{{file examples/album/plugin.json}}

{{file examples/album/engine.js}}

`network` 必須列出插件會連線的每一台主機，寫法見[權限](permissions.md)。

## 後續閱讀

- [需要撰寫的部分](index.md#需要撰寫的部分)：依照需求選擇插件的組成。
- [`plugin.json`](manifest.md)：宣告檔的所有欄位。
- [打包和安裝](package.md)：把插件提供給其他使用者。

App 的原始碼裡還有幾個完整的插件可以參考：

| 位置 | 內容 |
|---|---|
| `App/PreinstalledPlugins/web-media` | 使用瀏覽器尋找影片、判斷下載和錄製 |
| `Samples/indium-plugin-hello` | 畫面、翻譯和選擇資料夾 |
| `Samples/indium-plugin-ipfs` | 用 JavaScript 撰寫的守護進程 |
| `Samples/indium-plugin-unpack` | 用 Rust 撰寫的 WASM Task |
| `Samples/indium-plugin-linux-fetch` | 用 Go 撰寫的 Linux 守護進程 |
