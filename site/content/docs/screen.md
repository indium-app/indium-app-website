---
title: 畫面
nav: 畫面
description: 插件自己的頁面、瀏覽器，以及使用者看不到的背景網頁。
---
# 畫面

這一章說明插件如何顯示內容，以及如何操作網頁。插件可以使用三種畫面：

- **頁面**是插件裡的 HTML，用來顯示插件自己的介面。
- **瀏覽器**由 App 提供，有網址列和分頁，讓使用者瀏覽網站。插件可以得知換頁、下載和找到的媒體，也可以加入按鈕和[網頁腳本](scripts.md)。
- **背景網頁**不會顯示給使用者。程式用它載入網頁、讀取內容和操作按鈕。

App 負責顯示，並把使用者的操作和瀏覽器的事件交給插件的程式。

## 串接方式

| runtime | 接收 App 的呼叫 | 呼叫 App |
|---|---|---|
| [JS](js.md) | 註冊 [`indium.operation.onRequest()`](ui.md#operationonrequest)、[`indium.on()`](ui.md#on)、[`indium.engine.onPage()`](engine.md#engineonpage)，並以回傳值回答 | 使用 [`indium.browser`](browser.md) 和 [`indium.web`](web.md) |
| [WASM](wasm.md) | 匯出 `daemon.request`、`daemon.browser`、`engine.page`，並以回傳值回答 | 使用匯入的 `browser.*`、`tab.*`、`web.*`、`page.*` |
| [Linux](linux.md#格式) | 接收同名的 `call`，並以 `reply` 回答 | 送出同名的 `call` |

頁面寫在 [`pages`](manifest.md#operation)，三種 runtime 的寫法相同。Linux 還可以由程式提供頁面的內容，見 [`runtime.ui`](manifest.md#runtime)。

## 函式

| 章節 | 內容 |
|---|---|
| [UI](ui.md) | App 呼叫的函式 |
| [瀏覽器](browser.md) | 分頁、工具列、下載和找到的媒體 |
| [背景網頁](web.md) | 打開和操作使用者看不到的網頁 |
