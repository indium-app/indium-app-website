---
title: indium.prompt
nav: `indium.prompt`
description: 問使用者問題：表單、選檔案、選資料夾、網站、插件自己的畫面。
---
# `indium.prompt`

| | |
|---|---|
| 可用 | Task、UI、守護進程（任務的用 [`indium.task(id).prompt`](daemon.md#task)） |
| 權限 | `web()` 要 [`web.navigate`](permissions.md#web) |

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
- 不要用它問網站的密碼，那要用[登入](accounts.md)。

## `form()`

```ts
indium.prompt.form(options: { title?, message?, id?, fields: Field[] }): Promise<object | null>
```

顯示表單，回傳每個欄位的值。`fields` 是[欄位](settings.md#field)的清單。

```js
const answer = await indium.prompt.form({
  title: '驗證碼',
  fields: [{ name: 'code', title: '驗證碼', type: 'string', required: true }],
});
```

## `files()`

```ts
indium.prompt.files(files: { name: string; path?: string; size?: number }[]): Promise<object[] | null>
```

讓使用者勾選要下載的檔案，回傳勾選的那些，就是傳進去的物件。[`start.choose`](engine.md#onstart) 是 `true` 時用。

- 只有一個檔案時不問，直接回傳。
- 選過的跟著任務存檔，同一份清單再問一次會馬上拿到答案。

```js
const chosen = start.choose ? await indium.prompt.files(files) : files;
```

## `folder()`

```ts
indium.prompt.folder(options: { title?, message?, id?, write?: boolean, again?: boolean }): Promise<Folder | null>
```

讓使用者選一個資料夾，可以在外接硬碟上。回傳 [`Folder`](handle.md#folder)。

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

## `web()`

```ts
indium.prompt.web(options: { url: string; title?, message?, id? }, fn: (page: Page) => Promise<any>): Promise<any>
```

顯示一個網站給使用者操作，回傳 `fn` 的結果。`fn` 結束時網站就關掉。

**錯誤** `NotAllowedError`：網站不在 `web.navigate` 裡。

```js
const passed = await indium.prompt.web({ url: 'https://locker.example/check', title: '人機驗證' }, async (page) => {
  while (!(await page.evaluate(() => document.body.dataset.passed))) await new Promise((next) => setTimeout(next, 500));
  return true;
});
```

## `page()`

```ts
indium.prompt.page(options: { entry: string; params?: any; title?, message?, id? }): Promise<any>
```

顯示插件自己的 HTML，回傳它給的值。

那一頁裡有 `indiumPrompt`：

| | |
|---|---|
| `indiumPrompt.params` | `params` 的內容 |
| `indiumPrompt.done(value)` | 回答 |
| `indiumPrompt.cancel()` | 取消 |
