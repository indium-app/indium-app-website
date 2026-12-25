---
title: 任務
nav: 任務
description: 下載清單上的一列。App 把要下載的交給你，你回報做到哪裡。
---
# 任務

| 你拿到 | 你給 |
|---|---|
| 使用者貼的網址或選的檔案、填的選項 | 裡面有哪些檔案 |
| 要下載什麼、上次存的進度 | 進度、檔案、結果 |
| 子任務的消息、使用者正在播哪一段 | 要 App 代抓的檔案 |
| 這個插件有哪些任務 | 要新增的任務 |

## 怎麼接

| | 你拿到 | 你給 |
|---|---|---|
| [JS](js.md) | 註冊 [`indium.engine.onAdd()`、`onStart()`](engine.md) 這些函式 | 回傳值；呼叫 `indium.progress()`、`indium.create()`、`indium.tasks.create()` |
| [WASM](wasm.md) | 匯出 `engine.add`、`engine.start` | 回傳值；呼叫匯入的 `report.*`、`subtasks.*`、`tasks.*` |
| [Linux](linux.md#格式) | 收到 `engine.start` 這些 `call` | 回 `reply`；送 `report.progress` 這些 `call` |

## 函式

| | |
|---|---|
| [Task](engine.md) | App 呼叫你的 |
| [建立任務](tasks.md) | 請使用者新增下載，管理自己的任務 |
| [回報](report.md) | 進度、檔案、狀態 |
| [子任務](subtasks.md) | 請內建引擎下載 |
