---
title: Indium 插件手冊
nav: 架構
description: 撰寫 Indium 插件的說明，包括插件的組成、可以使用的功能和上架的方式。
---
# Indium 插件手冊

插件用來擴充 Indium，例如支援新的網站、處理特殊的檔案格式，或加入自己的畫面和瀏覽器。一個插件就是一個資料夾，裡面一定有宣告檔 `plugin.json`，說明插件處理哪些連結、需要哪些權限，其餘是程式、頁面和圖示。

插件的程式在 App 的沙盒裡執行。連線、存取檔案、詢問使用者這些操作，都要呼叫 App 提供的函式，而且只能做宣告過的事。

下圖是插件和 App 的關係。藍紫色的部分由插件提供，綠色的部分由 App 提供。每一格和每一條線都連到對應的章節。

{{map}}

第一次撰寫插件時，建議先閱讀[第一個插件](start.md)。

## 任務的流程

任務是下載清單上的一列。使用者貼上連結之後，App 和插件依照以下的順序合作：

1. 使用者貼上連結。App 比對每個插件宣告的 [`accepts`](manifest.md#accepts)，決定由哪個插件處理。
2. App 呼叫插件的 [`onAdd`](engine.md#engineonadd)，由插件回傳連結裡有哪些檔案。
3. 使用者勾選檔案並按下「下載」，任務在這時建立。
4. App 呼叫插件的 [`onStart`](engine.md#engineonstart)，由插件開始下載。插件沒有提供 `onStart` 時，由 App 下載。
5. 下載期間，插件向 App [回報](report.md)進度，完成時回報 `completed`。

任務也可以從插件的畫面建立。這時 UI 呼叫 [`tasks.create`](tasks.md#taskscreate)，之後的流程從第 3 步開始。

## 需要撰寫的部分

插件只需要包含用得到的部分。下表列出常見的需求、對應的部分和可以參考的範例。

| 需求 | 需要的部分 | 範例 |
|---|---|---|
| 把一個連結解析成多個檔案，交給 App 下載 | 宣告、`onAdd` | [album](start.md#下載實際的檔案) |
| 自行處理檔案，例如合併、解密、轉檔 | 加上 `onStart` | [parts](engine.md#範例) |
| 需要登入，或需要操作網頁上的按鈕 | 加上[帳號](settings.md#accounts)、[背景網頁](web.md) | [locker](web.md#範例) |
| 提供自己的畫面 | [UI](ui.md) | [bookmarks](ui.md#範例) |
| 提供自己的瀏覽器 | [瀏覽器](browser.md)、[網頁腳本](scripts.md) | [pictures](browser.md#範例) |
| 用一支程式管理所有的任務 | [守護進程](daemon.md) | [inbox](daemon.md#範例) |
| 使用 Rust 或 Go 撰寫 | 宣告、[WASM](wasm.md) | [hello-wasm](wasm.md#範例) |
| 執行現成的 Linux 程式 | 宣告、[Linux](linux.md) | [hello-linux](linux.md#範例) |

## 執行環境之間的關係

UI 和每個 Task 都是獨立執行的程式，彼此看不到對方的變數，唯一共用的是[資料](storage.md)。UI 要把內容交給 Task 時，寫在 [`tasks.create`](tasks.md#taskscreate) 的參數裡。

## 記法

- 函式的簽名使用 TypeScript 的寫法。型別的名稱只用在手冊裡，程式中並沒有這些名稱。
- 名稱後面的 `?` 表示可以省略。
- 簽名下方的「介面」，是同一個函式在 [WASM 和 Linux](runtime.md#介面) 裡的名稱。
- 呼叫需要權限的函式，但插件沒有宣告那項權限時，會丟出 `TypeError`。
