---
title: Translations
nav: Translations
description: Translations of a plug-in. Each language has a file in the locales folder.
---
# Translations

The name and description of a plug-in, its fields and the texts in its programs can be translated. `plugin.json` itself is written in one language. Every other language has a file of its own at `locales/<language>.json`. The app chooses the version to show according to the user's languages.

| Item | Content |
|---|---|
| Available in | All programs |
| Declaration | `language`, `defaultLanguage`, and `locales/<language>.json` |

Languages are written as BCP 47 tags, and any language is possible. `language` is the language of `plugin.json`. `defaultLanguage` is used when none of the user's languages is available.

```json
{ "name": "範例", "language": "zh-Hant", "defaultLanguage": "en" }
```

The matching `locales/en.json`:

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

## Language files

| Property | Description |
|---|---|
| `name`, `summary`, `description` | The name, the summary and the detailed description of the plug-in |
| `settings`, `newTask`, `taskOptions`, `taskInfo` | Translations of fields. The `name` of a field leads to its `title`, `description` and `options`. In `options`, the `value` of an option leads to its text |
| `accounts`, `pages`, `linkMenu` | Texts by id |
| `browser` | The `title` and the `toolbar` of the browser. `toolbar` contains texts by the id of the button |
| `texts` | Sentences that the programs use |

Items without a translation are shown in the original language. The language in `defaultLanguage` must have a file, otherwise the plug-in cannot be installed.

## Order of selection

The app looks for a language in this order and uses the first version that it finds:

1. The user's languages, in their order of preference. `zh-TW` matches `zh-Hant`, and `pt-PT` matches `pt`.
2. `defaultLanguage`.
3. English. This step only applies to plug-ins that declare `language` but not `defaultLanguage`.
4. The original text in `plugin.json`.

## `texts`

```ts
indium.texts: { [text: string]: string }
```

{{call context.texts}}

The sentences in the current language, by their original text. It is empty if the current language is the original one.

```js
const t = (text) => indium.texts[text] ?? text;
throw new MessageError(t('找不到這本相簿。'));
```

## `language`

```ts
indium.language: string | null
```

{{call context.language}}

The language that the app chose. It is `null` if the original text is used and the plug-in does not declare `language`.

## `languages`

```ts
indium.languages: string[]
```

{{call context.languages}}

The user's languages in their order of preference. Pages of the plug-in use `navigator.language` for this.
