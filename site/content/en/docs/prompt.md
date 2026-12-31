---
title: Prompts
nav: Prompts
description: The app asks the user on behalf of a plug-in, with forms, a choice of files or a folder, a website, or a page of the plug-in.
---
# Prompts

When a program needs information or a decision from the user, it asks with `indium.prompt`. The app shows the question and passes the answer to the program. There are five kinds: filling in a form, selecting files to download, choosing a folder, doing something on a website, and a page that the plug-in provides.

| Item | Content |
|---|---|
| Available in | Task, UI, daemon (with [`indium.task(id).prompt`](daemon.md#task) on behalf of a task) |
| Permission | Only `web()` needs [`web.navigate`](permissions.md#web) |

## Integration

In every runtime, the program calls a function and waits for the answer.

| Runtime | Form |
|---|---|
| [JS](js.md) | `await indium.prompt.form({ … })` |
| [WASM](wasm.md) | `prompt::form(Some(task), …).await` |
| [Linux](linux.md#format) | Send `prompt.form`. The answer is in the `reply` |

## Functions

{{summary}}

`form()`, `folder()`, `web()` and `page()` all accept these properties:

| Property | Type | Default | Description |
|---|---|---|---|
| `title` | `string` | the name of the plug-in | The title of the question |
| `message` | `string` | | An explanation of the question |
| `id` | `string` | the kind and the title | An identifier by which the same question is recognized |

These rules apply to all prompts:

- If the user cancels, the result is `null`.
- If the user is looking at the task, the question appears directly. Otherwise the task is marked "Needs You".
- The time spent waiting for an answer does not count toward the time limit of a handler.
- **The program may end while it is waiting.** When it has started again and asks with the same `id`, a question that was answered returns the answer immediately, and a question that is still open is continued. A question whose title changes should be given an `id`.
- Prompts must not be used to ask for the password of a website. Use a [login](settings.md#accounts) for that.

## `prompt.form()`

```ts
indium.prompt.form(options: { title?, message?, id?, fields: Field[] }): Promise<object | null>
```

{{call prompt.form}}

Shows a form and returns the value of each field. `fields` is a list of [fields](settings.md#field) in the same format as in the settings.

```js
const answer = await indium.prompt.form({
  title: 'Verification code',
  fields: [{ name: 'code', title: 'Verification code', type: 'string', required: true }],
});
```

## `prompt.files()`

```ts
indium.prompt.files(files: { name: string; path?: string; size?: number }[]): Promise<object[] | null>
```

{{call prompt.files}}

Lets the user select the files to download and returns the selected ones. These are the same objects that were passed in. The function should be called when [`start.choose`](engine.md#engineonstart) is `true`.

- If there is only one file, the user is not asked, and that file is returned.
- The selection is saved with the task. Asking again with the same list returns the answer immediately.

```js
const chosen = start.choose ? await indium.prompt.files(files) : files;
```

## `prompt.folder()`

```ts
indium.prompt.folder(options: { title?, message?, id?, write?: boolean, again?: boolean }): Promise<Folder | null>
```

{{call prompt.folder}}

Lets the user choose a folder and returns it as a [`Folder`](files.md#folder). The folder can be on an external drive.

| Property | Type | Default | Description |
|---|---|---|---|
| `write` | `boolean` | `false` | Whether the program needs to write. The app tells the user whether the plug-in asks for reading or for writing |
| `again` | `boolean` | `false` | Asks again even if a folder was chosen before |

- The app remembers the choice. If the same task asks again with the same `id`, it receives the folder chosen before, even after the app was restarted. Questions by the UI or by the daemon itself are remembered for the plug-in.
- On the plug-in's settings page, the user can see which folders were given and take back access.
- Folders in iCloud Drive cannot be chosen.

```js
const folder = await indium.prompt.folder({ title: 'Back up to', write: true });
await folder.write('log.txt', 'Done');
```

## `prompt.web()`

```ts
indium.prompt.web(options: { url: string; title?, message?, id? }, fn: (page: Page) => Promise<any>): Promise<any>
```

{{call prompt.web prompt.closed prompt.end}}

Shows a website on which the user does something, for example solves a captcha. `fn` receives the page and decides when it is over. The website closes when `fn` ends, and the result of `fn` is the return value of this function.

**Errors** If the website is not listed in `web.navigate`, a `NotAllowedError` is thrown.

```js
const passed = await indium.prompt.web({ url: 'https://locker.example/check', title: 'Are you human?' }, async (page) => {
  while (!(await page.evaluate(() => document.body.dataset.passed))) await new Promise((next) => setTimeout(next, 500));
  return true;
});
```

## `prompt.page()`

```ts
indium.prompt.page(options: { entry: string; params?: any; title?, message?, id? }): Promise<any>
```

{{call prompt.page}}

Shows an HTML page of the plug-in and returns the value that the page provides. `entry` is a file name in the plug-in, and `params` is data for the page.

The page can use the object `indiumPrompt`:

| Property or function | Description |
|---|---|
| `indiumPrompt.params` | The `params` that were passed in |
| `indiumPrompt.done(value)` | Answers the question with `value` |
| `indiumPrompt.cancel()` | Cancels |
