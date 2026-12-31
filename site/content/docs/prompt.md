---
title: 提問
nav: 提問
description: 由 App 詢問使用者，包括表單、選擇檔案或資料夾、操作網站，以及插件自己的頁面。
---
# 提問

程式需要使用者提供資訊或做決定時，用 `indium.prompt` 提問。App 負責顯示問題，並把答案交給程式。可以提問的內容有五種：填寫表單、勾選要下載的檔案、選擇一個資料夾、在網站上操作，以及插件自己製作的頁面。

| 項目 | 內容 |
|---|---|
| 可用的程式 | Task、UI、守護進程（替任務提問時使用 [`indium.task(id).prompt`](daemon.md#task)） |
| 權限 | 只有 `web()` 需要 [`web.navigate`](permissions.md#web) |

## 串接方式

三種 runtime 都是呼叫函式之後等待答案。

| runtime | 寫法 |
|---|---|
| [JS](js.md) | `await indium.prompt.form({ … })` |
| [WASM](wasm.md) | `prompt::form(Some(task), …).await` |
| [Linux](linux.md#格式) | 送出 `prompt.form`，答案在 `reply` 裡 |

## 函式

{{summary}}

`form()`、`folder()`、`web()` 和 `page()` 都可以使用以下的屬性：

| 屬性 | 型別 | 預設 | 說明 |
|---|---|---|---|
| `title` | `string` | 插件的名稱 | 問題的標題 |
| `message` | `string` | | 問題的說明 |
| `id` | `string` | 種類加上標題 | 問題的識別名稱，用來辨認同一個問題 |

所有的提問都適用以下的規則：

- 使用者取消時，回傳 `null`。
- 使用者正在查看這個任務時，問題會直接顯示。其他時候，任務會標示為「需要處理」。
- 等待回答的時間不計入處理函式的時間限制。
- **等待期間，程式可能會結束。** 程式再次啟動後，以同一個 `id` 提問時，已經回答過的問題會立即得到答案，仍然開著的問題會接回原本的那一個。標題會改變的問題應該自行指定 `id`。
- 不要用提問要求使用者輸入網站的密碼，這種情況應該使用[登入](settings.md#accounts)。

## `prompt.form()`

```ts
indium.prompt.form(options: { title?, message?, id?, fields: Field[] }): Promise<object | null>
```

{{call prompt.form}}

顯示一個表單，並回傳每個欄位的值。`fields` 是[欄位](settings.md#field)的清單，格式和設定相同。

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

讓使用者勾選要下載的檔案，並回傳勾選的項目。回傳的是傳入的原物件。[`start.choose`](engine.md#engineonstart) 是 `true` 時應該呼叫這個函式。

- 只有一個檔案時不會詢問，直接回傳該檔案。
- 選擇的結果會和任務一起保存。以相同的清單再次詢問時，會立即得到答案。

```js
const chosen = start.choose ? await indium.prompt.files(files) : files;
```

## `prompt.folder()`

```ts
indium.prompt.folder(options: { title?, message?, id?, write?: boolean, again?: boolean }): Promise<Folder | null>
```

{{call prompt.folder}}

讓使用者選擇一個資料夾，並回傳 [`Folder`](files.md#folder)。資料夾可以位於外接硬碟。

| 屬性 | 型別 | 預設 | 說明 |
|---|---|---|---|
| `write` | `boolean` | `false` | 是否需要寫入。App 會向使用者說明插件要求的是讀取還是寫入 |
| `again` | `boolean` | `false` | 即使已經選擇過，也重新詢問 |

- App 會記住選擇的結果。同一個任務以同一個 `id` 再次詢問時，會直接得到上次的資料夾，App 重新啟動之後也一樣。由 UI 和守護進程本身提出的問題，以插件為單位記住。
- 使用者可以在插件的設定頁查看已經提供的資料夾，並收回權限。
- 不能選擇 iCloud 雲碟的資料夾。

```js
const folder = await indium.prompt.folder({ title: '備份到', write: true });
await folder.write('log.txt', '完成');
```

## `prompt.web()`

```ts
indium.prompt.web(options: { url: string; title?, message?, id? }, fn: (page: Page) => Promise<any>): Promise<any>
```

{{call prompt.web prompt.closed prompt.end}}

顯示一個網站讓使用者操作，例如完成人機驗證。`fn` 會收到這個網頁，並決定什麼時候結束。`fn` 結束時網站關閉，`fn` 的結果就是這個函式的回傳值。

**錯誤** 網站沒有列在 `web.navigate` 時，丟出 `NotAllowedError`。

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

顯示插件自己的 HTML，並回傳該頁面提供的值。`entry` 是插件裡的檔名，`params` 是傳給頁面的資料。

頁面可以使用 `indiumPrompt` 物件：

| 屬性或函式 | 說明 |
|---|---|
| `indiumPrompt.params` | 傳入的 `params` |
| `indiumPrompt.done(value)` | 回答問題，`value` 是答案 |
| `indiumPrompt.cancel()` | 取消 |
