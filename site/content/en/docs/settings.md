---
title: Settings and login
nav: Settings and login
description: Fields that the user fills in, and websites that need a login.
---
# Settings and login

A plug-in can declare fields that the user fills in and websites that need a login. The app creates the forms and the sign-in window from the declaration, so the plug-in needs no pages for them.

```json
"settings": [
  { "name": "quality", "title": "Quality", "type": "select", "value": "1080",
    "options": [ { "label": "1080p", "value": "1080" }, { "label": "720p", "value": "720" } ] },
  { "name": "token", "title": "API key", "type": "secret", "required": true }
]
```

A program reads the values with [`indium.settings`](storage.md#settings).

## Placement

All fields have the same format. Where a field is declared decides where it is shown and how the program reads it. `newTask` belongs to [`engine`](manifest.md#engine) or [`runtime`](manifest.md#runtime), the others to the top level of `plugin.json`.

| Placement | Where it is shown | How the program reads it |
|---|---|---|
| `settings` | The plug-in's settings page | [`indium.settings`](storage.md#settings) |
| `newTask` | The New Download window, when the user has chosen this plug-in | `options` of [`onAdd`](engine.md#engineonadd), and [`descriptor.options`](types.md#taskdescriptor) |
| `taskOptions` | The details page of a task, behind the settings button beside the progress | `descriptor.options`, and [`onUpdate`](engine.md#engineonupdate). The program can change how the fields look with [`fields`](report.md#fields) |
| `taskInfo` | The details page of a task, for reading only | The program fills it in with `info` of [`progress`](report.md#progress) |

`options` does not always contain the default value of a field, for example when the user lets the app choose the engine. A program should therefore handle missing values itself, as in `options.quality ?? '1080'`.

## `Field`

A `Field` declares one field.

| Property | Type | Description |
|---|---|---|
| `name` | `string` | The name of the field in the program |
| `title` | `string` | The name that the user sees |
| `type` | `string` | The [kind](#kinds) of the field |
| `description` | `string?` | An explanation of the field |
| `value` | `any?` | The default value |
| `options` | `{ label, value }[]?` | The options of a menu |
| `required` | `boolean?` | Whether the field must be filled in. If a required field of `settings` is empty, the plug-in is marked "Setup Needed" |
| `advanced` | `boolean?` | Whether the field is folded away under "Show Details" |
| `account` | `string?` | For fields of the kind `account`: the id of the [account](#accounts) |
| `icon` | `string?` | The icon, given as the name of an SF Symbol |
| `min`, `max`, `step` | `number?` | The range and the step of a `number`. `step: 1` only accepts whole numbers |
| `format` | `'bytes' \| 'rate' \| 'ratio'?` | How a number in `taskInfo` is shown: as a size, as an amount per second, or with two decimals |
| `always` | `boolean?` | Keeps fields of `taskOptions` and `taskInfo` visible after the task has finished. A field of the kind `action` can then also be pressed while the task is paused or has failed |

### Kinds

| `type` | Description |
|---|---|
| `string`, `number`, `boolean` | Text, a number, a switch |
| `select` | A menu |
| `secret` | A password field. In `settings`, its value is stored in the system's keychain |
| `account` | Shows the state of a login and lets the user sign in |
| `action` | A button in `taskOptions`. When it is pressed, the program receives `action` through [`onUpdate`](engine.md#engineonupdate) |
| `link` | Text in `taskInfo` that can be copied and shared |

## `accounts`

`accounts` lists the websites that need a login. The user signs in in a window of the app. After that, the connections of the program can [use this login](storage.md#login), but the program does not see the password.

| Property | Type | Description |
|---|---|---|
| `id` | `string` | The identifier of the account |
| `type` | `'web'` | Required, always `web` |
| `title` | `string?` | The name that the user sees |
| `start` | `string` | The URL of the sign-in page |
| `doneWhenCookie` | `string?` | The cookie that shows that the login is complete. When it appears, the window closes by itself. A cookie of another host is written as `api.photos.example:session`. Without this property, the user taps "Done" |

This example declares an account and adds a field for it to the settings page:

```json
"accounts": [
  { "id": "site", "type": "web", "title": "Album member", "start": "https://photos.example/login", "doneWhenCookie": "session" }
],
"settings": [
  { "name": "login", "title": "Account", "type": "account", "account": "site" }
]
```
