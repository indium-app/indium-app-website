---
title: 守護進程
description: 整個插件只有一份程式，管理所有的任務：什麼時候用、怎麼寫、怎麼一直往同一個任務加檔案。
---
# 守護進程

`type: "daemon"` 的插件只有一份程式，所有任務共用。適合這些情況：

- 任務之間要共用東西：同一條連線、同一份快取；
- 要一直往同一個任務加檔案，不要每次都問；
- 把現成的下載服務包起來，例如一個 [Linux 程式](linux.md)。

一個任務做一件事的，用一般的[引擎](engine.md)比較簡單。

{{file examples/inbox/plugin.json}}

{{file examples/inbox/daemon.js}}

{{file examples/inbox/ui/index.html}}

## 和一般插件的差別

| | 一般插件 | 守護進程 |
|---|---|---|
| 解析新的連結 | `indium.operation.onResolve` | `indium.daemon.onAdd` |
| 引擎的事件 | 不用說是哪個任務 | 每則都有 `task` |
| 回報 | `indium.progress(…)` | `indium.task(id).progress(…)` |
| 任務的資料夾 | `indium.fs` | `indium.task(id).fs` |
| `indium.fs` | 任務的資料夾 | 插件自己的資料夾，所有任務共用 |

`onAdd` 回傳 `{ name, files }`，每個檔案都交給這個守護進程下載。檔案沒寫 `request` 時就是使用者輸入的那個連結。

事件的處理要很快結束，長的工作讓它自己在背後跑。

## 什麼時候在跑

有任務在跑、畫面開著、或有人在問它的時候。都沒有就在 30 秒後結束，下次有事再啟動。啟動後先收到 `onTasks`：

```js
indium.daemon.onTasks((tasks) => {
  // [{ task, title, state, descriptor, saved }]：Indium 記著的任務，你不用自己存
});
```

接著每個要繼續的任務各收到一次 `onStart`。

App 進背景時，只在等委託傳輸的任務會繼續：程式先結束，傳輸完成後再啟動。

## 一直加檔案的任務

`indium.tasks.create` 建立的**資料夾任務**，使用者同意後歸守護進程管，`managed` 是 `true`，之後加檔案不用再問：

```js
const folder = await indium.tasks.create({ name: '收件匣', folder: true, engine: 'self', files });
await folder.add([{ name: '3.mp3', request: 'https://…' }]);
```

| 方法 | 說明 |
|---|---|
| `add(files)` | 加檔案。App 在背景也可以 |
| `info()` | 狀態和每個檔案 |
| `pause()`、`resume()` | 暫停、繼續。App 要在前景 |

- 把 `id` 存起來，下次啟動用 `indium.tasks.handle(id)` 拿回來。使用者刪了任務，或在任務詳細頁收回管理權，就會是 `null`。
- 不能改名、搬位置或刪除：那是使用者的事。
- 問使用者的視窗開著時，程式可能先被結束。這時答案在下次啟動後送到 `indium.tasks.onAnswer((request, task) => …)`，
  `request` 是 `create` 時你自己給的名字。
