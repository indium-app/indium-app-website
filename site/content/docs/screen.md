---
title: 畫面
nav: 畫面
description: 插件自己的頁面、瀏覽器，和使用者看不到的背景網頁。
---
# 畫面

| 你拿到 | 你給 |
|---|---|
| 頁面的請求：`fetch('/api/…')` | HTML 頁面、請求的回答 |
| 瀏覽器的事件：換頁、下載、找到的媒體、按了按鈕 | 要開的網址、按鈕、[網頁腳本](scripts.md) |
| 網頁的內容 | 要在網頁上做的事 |

## 怎麼接

| | 你拿到 | 你給 |
|---|---|---|
| [JS](js.md) | 註冊 [`indium.operation.onRequest()`](ui.md#operationonrequest)、[`indium.on()`](ui.md#on)、[`indium.engine.onPage()`](engine.md#engineonpage) | 回傳值；呼叫 [`indium.browser`](browser.md)、[`indium.web`](web.md) |
| [WASM](wasm.md) | 匯出 `daemon.request`、`daemon.browser`、`engine.page` | 回傳值；呼叫匯入的 `browser.*`、`tab.*`、`web.*`、`page.*` |
| [Linux](linux.md#格式) | 收到同名的 `call` | 回 `reply`；送同名的 `call` |

頁面是插件裡的 HTML，寫在 [`pages`](manifest.md#operation)，三種都一樣。Linux 也可以由程式回答頁面，見 [`runtime.ui`](manifest.md#runtime)。

## 函式

| | |
|---|---|
| [UI](ui.md) | App 呼叫你的 |
| [瀏覽器](browser.md) | 分頁、工具列、下載和找到的媒體 |
| [背景網頁](web.md) | 開使用者看不到的網頁、操作它 |
