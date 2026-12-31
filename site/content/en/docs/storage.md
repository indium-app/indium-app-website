---
title: Data
nav: Data
description: The user's settings, data that the plug-in stores, and logins on websites. All programs of a plug-in share the same data.
---
# Data

The app keeps three kinds of data for each plug-in. The UI, every task and the daemon of a plug-in see the same data, so it is also the way in which programs share content.

- **Settings** are the values that the user filled in on the [settings page of the plug-in](settings.md). Programs can read them but not change them.
- **Storage** is text that the programs store themselves. It is kept when the plug-in is updated.
- **Logins** are the cookies that result from signing in to a website in the [sign-in window](settings.md#accounts). Programs can use them for connections but cannot always see their content.

Progress that only concerns one task does not belong here. Use [`indium.save()`](report.md#save) for it.

## Integration

| Runtime | Settings | Storage | Login |
|---|---|---|---|
| [JS](js.md) | [`indium.settings`](#settings) | [`indium.storage`](#storageget) | [`credentials: 'jar'`](#login) of `fetch`, and [`indium.jar`](#jarhas) |
| [WASM](wasm.md) | `context.settings` | `storage.*` | `credentials` of `http.fetch`, and `jar.*` |
| [Linux](linux.md) | [`/indium/settings/<name>`](linux.md#settings) or `context.settings` | `storage.*`, or files in [`/indium/data`](linux.md#files) | The same as WASM |

## Functions

{{summary}}

## `settings`

```ts
indium.settings: { [name: string]: any }
```

{{call context.settings}}

The settings that the user filled in, by the `name` of the field.

```js
const quality = indium.settings.quality;
```

When the user saves new settings, running programs receive the event [`settings`](ui.md#settings). In Linux, settings are also available as [files](linux.md#settings).

## Storage

`indium.storage` stores text under names. It needs the permission [`storage`](permissions.md). All functions are synchronous. Data of other types must be converted to text first, for example to JSON. The content is kept when the plug-in is updated.

## `storage.get()`

```ts
indium.storage.get(key: string): string | null
```

{{call storage.get}}

Reads a value. The result is `null` if the name does not exist.

## `storage.set()`

```ts
indium.storage.set(key: string, value: string): void
```

{{call storage.set}}

Stores a value and replaces an older value of the same name.

**Errors** After one of these errors, the new value was not stored, and the old one still exists:

| Error | Reason |
|---|---|
| `QuotaExceededError` | There is not enough space |
| `InvalidStateError` | Writing is not possible at the moment, for example because the device was not unlocked after a restart |

## `storage.remove()`

```ts
indium.storage.remove(key: string): void
```

{{call storage.remove}}

Deletes a value. The possible errors are those of `set()`.

## `storage.keys()`

```ts
indium.storage.keys(): string[]
```

{{call storage.keys}}

Returns all names that are stored.

This example stores a list as JSON:

```js
const links = JSON.parse(indium.storage.get('links') ?? '[]');
indium.storage.set('links', JSON.stringify([...links, url]));
```

## Login

After the user has signed in to a website in the app's sign-in window, programs can use this login for their connections. This needs the permission [`cookies`](permissions.md). Programs do not see the user's password. Whether they can see the content of the cookies depends on the [declared permissions](#jarread).

A login can be used in these places:

| Place | Form |
|---|---|
| [`fetch`](network.md) | `credentials: 'jar'` |
| [`RequestSpec`](types.md#requestspec) | `cookies: 'jar'` |
| [`indium.ffmpeg`](media.md) | `credentials: 'jar'` |

## `needsLogin()`

```ts
indium.needsLogin(account?: string, message?: string): Needs
```

States that a login is needed to resolve a link. It is returned or thrown by [`onAdd`](engine.md#engineonadd). The app opens the sign-in window and calls `onAdd` again after the user has signed in. Without `account`, the first account is used.

If a login expires while a task runs, the task program uses [`indium.state({ needsLogin: true })`](report.md#state). For files that built-in engines download with `cookies: 'jar'`, status 401 and 403 are handled automatically. The same applies to [subtasks](subtasks.md#expired-login).

## `needsSettings()`

```ts
indium.needsSettings(message?: string): Needs
```

States that settings must be filled in first. It is returned or thrown by [`onAdd`](engine.md#engineonadd). The app opens the settings page of the plug-in.

## `jar.has()`

```ts
indium.jar.has(host: string, name: string): Promise<boolean>
```

{{call jar.has}}

Checks whether a cookie of a host exists. This usually serves to find out whether the user has signed in.

```js
if (!(await indium.jar.has('photos.example', 'session'))) return indium.needsLogin('site', 'Only members can see this album');
```

## `jar.read()`

```ts
indium.jar.read(url: string): Promise<{ name, value, domain, path, secure, httpOnly, expires }[]>
```

{{call jar.read}}

Reads the cookies that are sent with a connection to a URL. `expires` is the time of expiry in seconds. It is `null` for cookies that end when the browser is closed.

The declared permissions decide whether reading is possible:

| Declared permissions | Result |
|---|---|
| Only `cookies: "managed"` | The login can be used, but the cookies cannot be seen |
| Only `sockets` | There is no login to use |
| `cookies: "managed"` and `sockets` | The cookies can be read. The app cannot control what a program with its own connections sends, so the installation tells the user that the plug-in can "Read logins" |
| `cookies: "read"` | The cookies can be read |

It does not matter in which section `sockets` is declared. A program can only read cookies of [websites that its section declares](permissions.md). Reading those of other websites throws a `NotAllowedError`.

## `jar.clear()`

```ts
indium.jar.clear(): Promise<void>
```

{{call jar.clear}}

Deletes all cookies of the plug-in, which signs the user out.

## `jar.save()`

```ts
indium.jar.save(name: string): Promise<void>
```

{{call jar.save}}

Saves the current login under a name, so that the plug-in can switch between several accounts.

## `jar.load()`

```ts
indium.jar.load(name: string): Promise<void>
```

{{call jar.load}}

Switches to a login that was saved before.

## `jar.remove()`

```ts
indium.jar.remove(name: string): Promise<void>
```

{{call jar.remove}}

Deletes a login that was saved before.

## `jar.list()`

```ts
indium.jar.list(): Promise<string[]>
```

{{call jar.list}}

Returns the names of all saved logins.
