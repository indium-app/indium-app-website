---
title: 背景網頁
nav: 背景網頁
description: 打開使用者看不到的網頁、操作網頁，並接收網頁提供的檔案。
---
# 背景網頁

有些網站的下載連結必須由網頁上的程式產生，或要按下按鈕才會出現。背景網頁讓插件的程式載入這類網頁，讀取內容、操作按鈕，並接收網頁提供的檔案。整個過程不會顯示給使用者。

| 項目 | 內容 |
|---|---|
| 可用的程式 | Task、UI、守護進程（任務的網頁使用 [`indium.task(id).web`](daemon.md#task)） |
| 權限 | [`web.navigate`](permissions.md#web) |

背景網頁和插件的瀏覽器共用同一份登入。程式結束時，背景網頁會一併關閉。需要讓使用者操作網頁時，使用 [`prompt.web()`](prompt.md#promptweb)。

{{summary}}

## `web.open()`

```ts
indium.web.open(options?: string | OpenOptions): Promise<Page>
```

{{call web.open}}

打開一個網頁，並在載入完成後回傳。參數可以是網址，也可以是 `OpenOptions` 物件。

**參數** `OpenOptions`

| 屬性 | 型別 | 預設 | 說明 |
|---|---|---|---|
| `url` | `string` | 空白頁 | 要打開的網址 |
| `until` | `'load' \| 'domcontentloaded'` | `'load'` | 等待到哪個階段才回傳 |
| `timeout` | `number` | `30` | 等待的時間上限，範圍是 1 到 300 秒。等待的時間會計入處理函式的 60 秒 |
| `userAgent` | `string` | | 網頁使用的 User-Agent |
| `record` | `'mse'` | | 開啟 MSE 錄製，見 [`Page.record`](#page) |

**錯誤**

| 丟出的錯誤 | 原因 |
|---|---|
| `TypeError` | 網址不是 http 或 https |
| `NetworkError` | 網頁載入失敗 |
| `AbortError` | 換頁被阻擋、變成下載，或網頁已經關閉 |

## `web.pages()`

```ts
indium.web.pages(): Promise<Page[]>
```

{{call web.pages}}

取得目前打開的所有背景網頁。

## `Page`

{{call page.navigate page.back page.forward page.reload page.stop page.state page.evaluate page.addScript page.record page.close}}

一個背景網頁。物件的屬性是取得當時的狀態。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `kind`、`id`、`title` | `string` | 種類、識別名稱和標題。`kind` 是 `page`，見 [handle](types.md#handle) |
| `url` | `string \| null` | 目前的網址 |
| `loading` | `boolean` | 是否正在載入 |
| `given` | `boolean` | 是否是從瀏覽器[轉移來的分頁](types.md#分頁) |
| `moved` | `boolean` | 網頁是否已經交給子任務。這時不能關閉網頁 |
| `gone` | `string \| null` | 轉移來的分頁無法使用的原因，見 [handle](types.md#handle) |

| 函式 | 回傳 | 說明 |
|---|---|---|
| `navigate(url, { until?, timeout? }?)` | `Promise<Page>` | 前往一個網址。錯誤和 `open()` 相同 |
| `back()`、`forward()`、`reload()`、`stop()` | `Promise<void>` | 上一頁、下一頁、重新載入、停止載入 |
| `state()` | `Promise<Page>` | 取得最新的狀態 |
| `evaluate(script, arg?)` | `Promise<any>` | 在網頁裡執行程式並取得結果，用法和 [`Tab`](browser.md#tab) 的 `evaluate` 相同 |
| `addScript(script, { runAt? }?)` | `Promise<void>` | 加入一段程式，之後每次換頁都會執行。`runAt` 是 `'start'`（預設，在網頁的程式之前）或 `'end'`。程式裡可以使用 `host.post(data)` |
| `record('mse', on?)` | `Promise<void>` | 開啟（預設）或關閉 MSE 錄製，從下一次載入開始生效。開啟後，網頁要用 MSE 播放時會送出 `mediaSource`。需要在 `web.sniff` 宣告 `mse` |
| `close()` | `Promise<void>` | 關閉網頁 |

網頁關閉之後，這些函式會丟出 `InvalidStateError`。

## `PageEvent`

背景網頁的消息。Task 和守護進程從 [`indium.engine.onPage`](engine.md#engineonpage) 接收，UI 從 [`page`](ui.md#page) 事件接收。每個事件都有 `type` 和 `page`。

| `type` | 其他屬性 | 送出的時機 |
|---|---|---|
| `navigation` | `state`：`committed`、`finished`、`failed`；`error` | 網頁換頁 |
| `message` | `data`、`url`、`mainFrame` | 腳本呼叫 `host.post()` |
| `download` | `ref`、`url`、`method`、`name`、`size`、`mime`、`content`：`http`、`blob`、`data`、`other` | 網頁要下載檔案 |
| `mediaSource` | `ref`、`title`、`url` | 錄製開啟時，網頁要播放影片 |
| `closed` | `by`：`program`、`page`、`user`、`task` | 網頁關閉 |

事件裡的[代號](types.md#代號) `ref` 必須在處理函式結束之前交給 [`indium.create`](subtasks.md#create)。沒有交出時，下載會取消，影片則照常播放。

```js
indium.engine.onPage(async (event) => {
  if (event.type === 'download') await indium.create({ files: [{ ref: event.ref }] });
});
```

## 範例

以下的插件從需要密碼的網頁下載檔案。它在背景打開網頁，詢問使用者密碼，填入之後按下網頁上的下載按鈕。

{{file examples/locker/plugin.json}}

{{file examples/locker/engine.js}}
