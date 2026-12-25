---
title: Indium 插件手冊
nav: 架構
description: 插件是一份宣告加上你的程式。程式跑在 App 的沙盒裡，要做的事都經過 App。
---
# Indium 插件手冊

{{map}}

[寫第一個插件](start.md)

## 任務怎麼跑

1. 使用者貼上連結。App 看每個插件的 [`accepts`](manifest.md#accepts)，決定問誰。
2. App 呼叫你的 [`onAdd`](engine.md#engineonadd)，你回答裡面有哪些檔案。
3. 使用者勾選，按下載。任務建立。
4. App 呼叫你的 [`onStart`](engine.md#engineonstart)。沒有寫，就由 App 下載。
5. 你[回報](report.md)進度，最後回報 `completed`。

從插件的畫面開始時，UI 呼叫 [`tasks.create`](tasks.md#taskscreate)，接第 3 步。

## 要寫哪些

| 想做的事 | 要寫 | 範例 |
|---|---|---|
| 一個連結變成一串檔案，交給 App 下載 | 宣告、`onAdd` | [album](start.md#下載真的檔案) |
| 自己處理檔案：合併、解密、轉檔 | 再加 `onStart` | [parts](engine.md#範例) |
| 要登入，或要按網頁上的按鈕 | 再加[帳號](settings.md#accounts)、[背景網頁](web.md) | [locker](web.md#範例) |
| 有自己的畫面 | [UI](ui.md) | [bookmarks](ui.md#範例) |
| 有自己的瀏覽器 | [瀏覽器](browser.md)、[網頁腳本](scripts.md) | [pictures](browser.md#範例) |
| 一支程式管理全部的任務 | [守護進程](daemon.md) | [inbox](daemon.md#範例) |
| 用 Rust 或 Go 寫 | 宣告、[WASM](wasm.md) | [hello-wasm](wasm.md#範例) |
| 跑現成的 Linux 程式 | 宣告、[Linux](linux.md) | [hello-linux](linux.md#範例) |

## 範圍

UI 和每個 Task 都是獨立的程式，看不到對方的變數。共用的只有[資料](storage.md)。UI 要交東西給 Task，寫在 [`tasks.create`](tasks.md#taskscreate)。

## 記法

- 簽名用 TypeScript 的寫法。型別的名稱只在手冊裡有。
- `?` 是可以不寫。
- 「介面」是同一個函式在 [WASM 和 Linux](runtime.md#介面) 裡的名稱。
- 沒有宣告權限就呼叫，得到 `TypeError`。
