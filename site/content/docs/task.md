---
title: 任務
nav: 任務
description: 下載清單上的一列，以及插件和 App 之間關於任務的往來。
---
# 任務

任務是下載清單上的一列，內容可以是一個檔案或一個資料夾。App 負責保存任務、顯示狀態和處理使用者的操作，插件負責說明有哪些檔案，並在需要時執行下載。

兩者之間往來的內容如下：

- **解析連結**：App 把使用者提供的網址或檔案，以及使用者填寫的選項交給插件，插件回傳其中有哪些檔案。
- **執行下載**：App 把要下載的內容和上次保存的進度交給插件，插件回報進度、檔案和結果。
- **子任務**：插件可以請 App 內建的引擎下載檔案，並接收子任務的消息。
- **播放**：使用者邊下載邊播放時，App 告訴插件正在播放哪一段，讓插件先下載那個部分。
- **建立和管理任務**：插件可以請使用者新增任務，並查詢這個插件有哪些任務。

## 串接方式

| runtime | 接收 App 的呼叫 | 呼叫 App |
|---|---|---|
| [JS](js.md) | 註冊 [`indium.engine.onAdd()`、`onStart()`](engine.md) 等函式，並以回傳值回答 | 使用 `indium.progress()`、`indium.create()`、`indium.tasks.create()` |
| [WASM](wasm.md) | 匯出 `engine.add`、`engine.start` 等函式，並以回傳值回答 | 使用匯入的 `report.*`、`subtasks.*`、`tasks.*` |
| [Linux](linux.md#格式) | 接收 `engine.start` 等 `call`，並以 `reply` 回答 | 送出 `report.progress` 等 `call` |

## 函式

| 章節 | 內容 |
|---|---|
| [Task](engine.md) | App 呼叫的函式 |
| [建立任務](tasks.md) | 請使用者新增下載，以及管理插件自己的任務 |
| [回報](report.md) | 回報進度、檔案和狀態 |
| [子任務](subtasks.md) | 使用內建的引擎下載檔案 |
