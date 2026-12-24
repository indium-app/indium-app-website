---
title: indium.texts
nav: `indium.texts`
description: 插件的翻譯，和使用者的語言。
---
# 多語言

| | |
|---|---|
| 可用 | 全部 |
| 宣告 | `plugin.json` 的 `language`、`defaultLanguage`，和 `locales/<語言>.json` |

{{summary}}

## `texts`

```ts
indium.texts: { [text: string]: string }
```

目前語言的句子，原文對譯文。原文的語言是空的。

```js
const t = (text) => indium.texts[text] ?? text;
throw new MessageError(t('找不到這本相簿。'));
```

## `language`

```ts
indium.language: string | null
```

選到的語言。是原文，又沒有寫 `language` 時是 `null`。

## `languages`

```ts
indium.languages: string[]
```

使用者的語言，喜歡的在前。插件自己的畫面用 `navigator.language`。

## 語言檔

語言用 BCP 47 的寫法，不限種類。`plugin.json` 用一種語言寫，其他的各放一個 `locales/<語言>.json`。

```json
{ "name": "範例", "language": "zh-Hant", "defaultLanguage": "en" }
```

`locales/en.json`：

```json
{
  "name": "Example",
  "summary": "Downloads albums from photos.example.",
  "settings": { "quality": { "title": "Quality", "options": { "1080": "1080p (best)" } } },
  "accounts": { "site": "Photos member" },
  "pages": { "main": "Albums" },
  "texts": { "找不到這本相簿。": "This album wasn't found." }
}
```

| 屬性 | |
|---|---|
| `name`、`summary`、`description` | |
| `settings`、`newTask`、`taskOptions`、`taskInfo` | 欄位的 `name` 對 `title`、`description`、`options`（選項的 `value` 對文字） |
| `accounts`、`pages`、`linkMenu` | id 對文字 |
| `browser` | `title`，和 `toolbar`（按鈕的 id 對文字） |
| `texts` | 程式裡的句子 |

沒翻的顯示原文。`defaultLanguage` 一定要有那個語言的檔案，不然不能安裝。

## 選擇順序

1. 使用者的語言，照順序。`zh-TW` 找得到 `zh-Hant`，`pt-PT` 找得到 `pt`。
2. `defaultLanguage`。
3. 英文。
4. 原文。沒寫 `language` 的直接到這裡。
