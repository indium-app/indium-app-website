---
title: 提問
nav: 提問
description: indium.prompt：問使用者。表單、選檔案、選資料夾、網站、自己的畫面。
---
# 提問

| 你拿到 | 你給 |
|---|---|
| 填好的值 | 表單的欄位 |
| 勾選的檔案 | 檔案的清單 |
| 資料夾 | 要讀還是要寫 |
| 使用者操作完的結果 | 一個網站，或自己的 HTML |

| | |
|---|---|
| 可用 | Task、UI、守護進程（任務的用 [`indium.task(id).prompt`](daemon.md#task)） |
| 權限 | `web()` 要 [`web.navigate`](permissions.md#web) |

## 怎麼接

| | |
|---|---|
| [JS](js.md) | `await indium.prompt.form({ … })` |
| [WASM](wasm.md) | `prompt::form(Some(task), …).await` |
| [Linux](linux.md#格式) | 送 `prompt.form`，答案在 `reply` |

## 函式

{{summary}}

`form()`、`folder()`、`web()`、`page()` 共用的屬性：

| 屬性 | 型別 | 預設 | |
|---|---|---|---|
| `title` | `string` | 插件的名稱 | |
| `message` | `string` | | |
| `id` | `string` | 種類加標題 | 同一個問題的名稱 |

- 使用者取消時回傳 `null`。
- 使用者正在看這個任務時直接顯示，其他時候任務標成「需要處理」。
- 等待不算進時間限制。
- **等待時程式可能被結束。** 下次啟動再問同一個 `id`：答過的馬上拿到答案，還開著的接回同一個。標題會變時請自己給 `id`。
- 不要用它問網站的密碼，那要用[登入](settings.md#accounts)。

## `prompt.form()`

```ts
indium.prompt.form(options: { title?, message?, id?, fields: Field[] }): Promise<object | null>
```

{{call prompt.form}}

顯示表單，回傳每個欄位的值。`fields` 是[欄位](settings.md#field)的清單。

```js
const answer = await indium.prompt.form({
  title: '驗證碼',
  fields: [{ name: 'code', title: '驗證碼', type: 'string', required: true }],
});
```

## `prompt.files()`

```ts
indium.prompt.files(files: { name: string; path?: string; size?: number }[]): Promise<object[] | null>
```

{{call prompt.files}}

讓使用者勾選要下載的檔案，回傳勾選的那些，就是傳進去的物件。[`start.choose`](engine.md#engineonstart) 是 `true` 時用。

- 只有一個檔案時不問，直接回傳。
- 選過的跟著任務存檔，同一份清單再問一次會馬上拿到答案。

```js
const chosen = start.choose ? await indium.prompt.files(files) : files;
```

## `prompt.folder()`

```ts
indium.prompt.folder(options: { title?, message?, id?, write?: boolean, again?: boolean }): Promise<Folder | null>
```

{{call prompt.folder}}

讓使用者選一個資料夾，可以在外接硬碟上。回傳 [`Folder`](files.md#folder)。

| 屬性 | 型別 | 預設 | |
|---|---|---|---|
| `write` | `boolean` | `false` | 要寫入。使用者看得到要的是讀取還是寫入 |
| `again` | `boolean` | `false` | 就算選過也重新問 |

- 選過的會記得：同一個任務（UI 和守護進程自己的是同一個插件）再問同一個 `id`，直接得到上次的資料夾，App 重開後也是。
- 使用者在插件的設定頁看得到給了哪些資料夾，可以收回。
- 不能選 iCloud 雲碟的資料夾。

```js
const folder = await indium.prompt.folder({ title: '備份到', write: true });
await folder.write('log.txt', '完成');
```

## `prompt.web()`

```ts
indium.prompt.web(options: { url: string; title?, message?, id? }, fn: (page: Page) => Promise<any>): Promise<any>
```

{{call prompt.web prompt.closed prompt.end}}

顯示一個網站給使用者操作，回傳 `fn` 的結果。`fn` 結束時網站就關掉。

**錯誤** `NotAllowedError`：網站不在 `web.navigate` 裡。

```js
const passed = await indium.prompt.web({ url: 'https://locker.example/check', title: '人機驗證' }, async (page) => {
  while (!(await page.evaluate(() => document.body.dataset.passed))) await new Promise((next) => setTimeout(next, 500));
  return true;
});
```

## `prompt.page()`

```ts
indium.prompt.page(options: { entry: string; params?: any; title?, message?, id? }): Promise<any>
```

{{call prompt.page}}

顯示插件自己的 HTML，回傳它給的值。

那一頁裡有 `indiumPrompt`：

| | |
|---|---|
| `indiumPrompt.params` | `params` 的內容 |
| `indiumPrompt.done(value)` | 回答 |
| `indiumPrompt.cancel()` | 取消 |
