---
title: 背景網頁
nav: 背景網頁
description: indium.web：開使用者看不到的網頁、操作它、接收它給的檔案。
---
# 背景網頁

| | |
|---|---|
| 可用 | Task、UI、守護進程（任務的用 [`indium.task(id).web`](daemon.md#task)） |
| 權限 | [`web.navigate`](permissions.md#web) |

和插件的瀏覽器用同一份登入。程式結束時跟著關。要讓使用者看到，用 [`prompt.web()`](prompt.md#promptweb)。

{{summary}}

## `web.open()`

```ts
indium.web.open(options?: string | OpenOptions): Promise<Page>
```

{{call web.open}}

開一個網頁，載入完成才回來。

**參數** `OpenOptions`

| 屬性 | 型別 | 預設 | |
|---|---|---|---|
| `url` | `string` | 空白頁 | |
| `until` | `'load' \| 'domcontentloaded'` | `'load'` | 等到什麼時候 |
| `timeout` | `number` | `30` | 秒，1 到 300。算進處理函式的 60 秒 |
| `userAgent` | `string` | | |
| `record` | `'mse'` | | 見 [`Page.record`](#page) |

**錯誤**

| 丟出 | |
|---|---|
| `TypeError` | 不是 http 或 https |
| `NetworkError` | 網頁載入失敗 |
| `AbortError` | 換頁被擋下、變成下載，或網頁關了 |

## `web.pages()`

```ts
indium.web.pages(): Promise<Page[]>
```

{{call web.pages}}

目前全部的網頁。

## `Page`

{{call page.navigate page.back page.forward page.reload page.stop page.state page.evaluate page.addScript page.record page.close}}

網頁。屬性是拿到它時的狀態。

| 屬性 | 型別 | |
|---|---|---|
| `kind`、`id`、`title` | `string` | `kind` 是 `page`，見 [handle](types.md#handle) |
| `url` | `string \| null` | |
| `loading` | `boolean` | |
| `given` | `boolean` | 瀏覽器[交來的分頁](types.md#分頁) |
| `moved` | `boolean` | 已經交給子任務，不能關 |
| `gone` | `string \| null` | 交來的分頁為什麼沒了，見 [handle](types.md#handle) |

| 函式 | 回傳 | |
|---|---|---|
| `navigate(url, { until?, timeout? }?)` | `Promise<Page>` | 錯誤和 `open()` 一樣 |
| `back()`、`forward()`、`reload()`、`stop()` | `Promise<void>` | |
| `state()` | `Promise<Page>` | 最新的狀態 |
| `evaluate(script, arg?)` | `Promise<any>` | 和 [`Tab`](browser.md#tab) 的一樣 |
| `addScript(script, { runAt? }?)` | `Promise<void>` | 之後每次換頁都執行。`runAt` 是 `'start'`（預設，網頁的程式之前）或 `'end'`。裡面可以用 `host.post(data)` |
| `record('mse', on?)` | `Promise<void>` | `true`（預設）或 `false`。網頁要用 MSE 播放時送 `mediaSource`。下一次載入開始生效。要宣告 `web.sniff` 的 `mse` |
| `close()` | `Promise<void>` | |

網頁關掉後，丟出 `InvalidStateError`。

## `PageEvent`

網頁的消息，送到 [`indium.engine.onPage`](engine.md#engineonpage)；UI 是 [`page`](ui.md#page) 事件。每個都有 `type` 和 `page`。

| `type` | 其他屬性 | 什麼時候 |
|---|---|---|
| `navigation` | `state`：`committed`、`finished`、`failed`；`error` | 換頁 |
| `message` | `data`、`url`、`mainFrame` | 腳本呼叫 `host.post()` |
| `download` | `ref`、`url`、`method`、`name`、`size`、`mime`、`content`：`http`、`blob`、`data`、`other` | 網頁要下載檔案 |
| `mediaSource` | `ref`、`title`、`url` | 錄製打開時，網頁要播放 |
| `closed` | `by`：`program`、`page`、`user`、`task` | 網頁關了 |

[代號](types.md#代號) `ref` 要在處理函式結束前交給 [`indium.create`](subtasks.md#create)。沒有交出去，下載就取消，影片照常播。

```js
indium.engine.onPage(async (event) => {
  if (event.type === 'download') await indium.create({ files: [{ ref: event.ref }] });
});
```

## 範例

{{file examples/locker/plugin.json}}

{{file examples/locker/engine.js}}
