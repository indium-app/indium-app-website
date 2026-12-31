---
title: 多語言
nav: 多語言
description: 插件的翻譯。每種語言一個檔案，放在 locales 資料夾。
---
# 多語言

插件的名稱、說明、欄位和程式裡的文字都可以翻譯。`plugin.json` 本身使用一種語言，其他語言各自放在一個檔案裡，路徑是 `locales/<語言>.json`。App 依照使用者的語言選擇要顯示的版本。

| 項目 | 內容 |
|---|---|
| 可用的程式 | 所有程式 |
| 宣告 | `language`、`defaultLanguage`，以及 `locales/<語言>.json` |

語言使用 BCP 47 的標記，種類沒有限制。`language` 是 `plugin.json` 使用的語言，`defaultLanguage` 是找不到使用者語言時的選擇。

```json
{ "name": "範例", "language": "zh-Hant", "defaultLanguage": "en" }
```

對應的 `locales/en.json`：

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

## 語言檔

| 屬性 | 說明 |
|---|---|
| `name`、`summary`、`description` | 插件的名稱、簡介和詳細說明 |
| `settings`、`newTask`、`taskOptions`、`taskInfo` | 欄位的翻譯。以欄位的 `name` 對應到 `title`、`description` 和 `options`，`options` 再以選項的 `value` 對應到文字 |
| `accounts`、`pages`、`linkMenu` | 以 id 對應到文字 |
| `browser` | 瀏覽器的 `title` 和 `toolbar`，`toolbar` 以按鈕的 id 對應到文字 |
| `texts` | 程式裡使用的句子 |

沒有翻譯的項目會顯示原文。`defaultLanguage` 指定的語言必須有對應的檔案，否則插件不能安裝。

## 選擇順序

App 依照以下的順序選擇語言，採用第一個找到的版本：

1. 使用者的語言，依照偏好的順序。`zh-TW` 可以對應到 `zh-Hant`，`pt-PT` 可以對應到 `pt`。
2. `defaultLanguage`。
3. 英文。只有宣告了 `language`、但沒有宣告 `defaultLanguage` 的插件適用這一步。
4. `plugin.json` 的原文。

## `texts`

```ts
indium.texts: { [text: string]: string }
```

{{call context.texts}}

目前語言的句子，以原文對應到譯文。目前語言就是原文時，內容是空的。

```js
const t = (text) => indium.texts[text] ?? text;
throw new MessageError(t('找不到這本相簿。'));
```

## `language`

```ts
indium.language: string | null
```

{{call context.language}}

App 選擇的語言。採用原文而且插件沒有宣告 `language` 時，值是 `null`。

## `languages`

```ts
indium.languages: string[]
```

{{call context.languages}}

使用者的語言，依照偏好的順序排列。插件的頁面使用 `navigator.language` 取得語言。
