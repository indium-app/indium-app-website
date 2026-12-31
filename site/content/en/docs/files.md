---
title: Files
nav: Files
description: The folder of a task, the own folder of a daemon, and files and folders that the user chose.
---
# Files

Programs can access files in three places:

- **The folder of the task** contains the files that this task downloads. The user sees them after the program has [reported](report.md#files) them.
- **The own folder** only exists for daemons. It is for files that do not belong to a task, and its content is kept after the program ends.
- **[Files](#pickedfile) and [folders](#folder) that the user chose** can only be accessed after the user has chosen them. For folders, the user can also grant write access.

Programs cannot access any other files on the device.

## Integration

| Runtime | Folder of the task | Own folder | Files and folders that the user chose |
|---|---|---|---|
| [JS](js.md) | [`indium.fs`](#indiumfs), in a daemon [`indium.task(id).fs`](daemon.md#task) | `indium.fs` | [`PickedFile`](#pickedfile), [`Folder`](#folder), or mounted with [`fs.mount()`](#fsmount) |
| [WASM](wasm.md#files) | `/task`, in a daemon `/tasks/<task id>` | `/data` | Mounted at `/mnt/<id>` with `files.mount` |
| [Linux](linux.md#files) | `/indium/tasks/<task id>` | `/indium/data` | Mounted with [`mount -t indium`](linux.md#mounting) |

## `indium.fs`

`indium.fs` contains the functions with which JavaScript accesses folders. All of them are synchronous. Paths begin at the folder, and a path that leads out of it throws a `TypeError`. Writing a file creates the folders on the way to it.

[File names](#file-names) are exactly the same in the app and on the disk. A name that the disk does not support throws a `TypeError`. The app does not change names by itself.

{{summary}}

## `fs.readText()`

```ts
indium.fs.readText(path: string): string | null
```

Reads a whole file as text. The result is `null` if the file does not exist.

## `fs.writeText()`

```ts
indium.fs.writeText(path: string, text: string): void
```

Writes text to a file and replaces its content.

## `fs.appendText()`

```ts
indium.fs.appendText(path: string, text: string): void
```

Adds text at the end of a file.

## `fs.readBase64()`

```ts
indium.fs.readBase64(path: string, offset?: number, length?: number): string | null
```

Reads binary content and returns it as base64. Without `offset`, the whole file is read. With `offset`, `length` is required, and up to 16 MB can be read at a time. The result is `null` if the file does not exist.

## `fs.writeBase64()`

```ts
indium.fs.writeBase64(path: string, base64: string): void
```

Writes binary content, given as base64, to a file and replaces its content.

## `fs.appendBase64()`

```ts
indium.fs.appendBase64(path: string, base64: string): void
```

Adds binary content, given as base64, at the end of a file.

## `fs.size()`

```ts
indium.fs.size(path: string): number | null
```

Returns the size of a file in bytes, or `null` if the file does not exist.

## `fs.exists()`

```ts
indium.fs.exists(path: string): boolean
```

Checks whether a file or folder exists.

## `fs.list()`

```ts
indium.fs.list(path?: string): string[]
```

Lists all files, including those in subfolders. With `path`, it only lists the content of that folder.

## `fs.move()`

```ts
indium.fs.move(from: string, to: string): void
```

Moves or renames a file. It replaces a target that already exists.

## `fs.remove()`

```ts
indium.fs.remove(path: string): void
```

Deletes a file or folder. It is not an error if the target does not exist.

## `fs.mount()`

```ts
indium.fs.mount(handle: PickedFile | Folder): Promise<string>
```

{{call files.mount}}

Mounts a [file](#pickedfile) or [folder](#folder) that the user chose, so that the other functions of `indium.fs` can access it. The result is the path, for example `/mnt/f_1a2b3c4d/video.zip`.

- A file can only be read. For a folder, `writable` states whether it can be written. Writing to a read-only folder throws a `NotAllowedError`.
- In a folder of the user, `remove()` only deletes files and empty folders, and `move()` does not replace a folder that has content. Both throw an `InvalidModificationError` in such a case.
- Everything is unmounted when the program ends.

```js
const folder = await indium.prompt.folder({ title: 'Where are the subtitles?' });
const at = await indium.fs.mount(folder);
for (const path of indium.fs.list(at)) indium.log(path, indium.fs.size(path));
```

## `fs.unmount()`

```ts
indium.fs.unmount(handle: PickedFile | Folder): Promise<void>
```

{{call files.unmount}}

Unmounts a file or folder early. The handle itself can still be used.

## `fs.info()`

```ts
indium.fs.info(): {
  type: string
  mode: 'direct'
  caseSensitive: boolean
  normalized: boolean
  names: 'utf8'
  forbidden: string
  reserved: boolean
  maxName: number
  maxFile?: number
  sparse: boolean
  permissions: boolean
}
```

{{call files.info}}

Returns what the disk with the folder supports, for example which file names. The user can keep downloads on an external drive, so the result can differ from task to task.

| Property | Description |
|---|---|
| `type` | The name of the file system, for example `apfs` or `exfat`. Only meant to be shown |
| `mode` | How file names are treated. With `direct`, names are the same in the app and on the disk, and names that the disk does not support are refused |
| `caseSensitive` | Whether upper and lower case differ, so that `A` and `a` are two files |
| `normalized` | Characters with accents can be encoded in two ways. If `true`, both count as the same name |
| `names` | The encoding of names. `utf8` means that they must be UTF-8 |
| `forbidden` | The characters that names cannot contain, besides `/` |
| `reserved` | If `true`, names cannot end with `.` or a space and cannot be device names of Windows such as `CON` and `NUL` |
| `maxName` | The greatest length of a name in UTF-16 code units |
| `maxFile` | The greatest size of a file in bytes. Without this property there is no limit |
| `sparse` | Whether parts of a file that were not written take no space |
| `permissions` | Whether file permissions can be stored |

## `PickedFile`

{{call file.read file.save}}

A file that the user chose. It is a [handle](types.md#handle). The app makes a copy of the file and keeps it until the task has finished or is deleted. The plug-in must declare `file` in its [`parameters`](manifest.md#parameters).

In JavaScript, it is the [`File`](https://developer.mozilla.org/docs/Web/API/File) object of browsers. `slice()`, `stream()` and `text()` are available, and it can be put into `FormData`. The content is only read when it is needed. For large files, use `slice()`, `stream()` or [mounting](#fsmount).

| Property or function | Type | Description |
|---|---|---|
| `kind`, `id` | `string` | The kind and the identifier. `kind` is `file` |
| `name` | `string` | The file name |
| `size` | `number` | The size in bytes |
| `type` | `string \| null` | The MIME type |
| `gone` | `string \| null` | The reason why the file is not available, see [handle](types.md#handle) |
| `read(offset, length)` | `(number, number) => Promise<Uint8Array>` | Reads a part, up to 16 MB at a time. The result is shorter near the end and empty beyond it |
| `save(path)` | `(string) => Promise<void>` | Copies the file into the task's folder. Not available in [`onAdd`](engine.md#engineonadd) |

```js
indium.engine.onAdd(async ({ file }) => {
  const text = await file.text();
  return { name: file.name, files: text.split('\n').filter(Boolean) };
});
```

## `Folder`

{{call folder.info folder.list folder.read folder.write folder.make folder.move folder.remove}}

A folder that the user chose, returned by [`prompt.folder()`](prompt.md#promptfolder). It is the folder itself and not a copy, so changes directly affect the user's files. Paths begin at this folder.

| Property | Type | Description |
|---|---|---|
| `kind`, `id` | `string` | The kind and the identifier. `kind` is `folder` |
| `name` | `string` | A name to show, for example `T7 › Movies` |
| `writable` | `boolean` | Whether the folder can be written |

| Function | Returns | Description |
|---|---|---|
| `info()` | `Promise<object>` | Returns what the disk supports, as [`indium.fs.info()`](#fsinfo) does |
| `list(path?)` | `Promise<{ name, folder, size?, modified? }[]>` | Lists the content of one folder without that of its subfolders. `modified` is the time of the last change in seconds since 1970 |
| `read(path, offset, length)` | `Promise<Uint8Array>` | Reads a part, up to 16 MB at a time. The result is shorter near the end and empty beyond it |
| `write(path, data, { offset? }?)` | `Promise<void>` | Writes content and creates the folders on the way to it. Without `offset`, the whole file is replaced |
| `make(path)` | `Promise<void>` | Creates a folder |
| `move(from, to)` | `Promise<void>` | Moves or renames. A target that is a file is replaced |
| `remove(path)` | `Promise<void>` | Deletes a file or an empty folder |

These functions can throw the following errors:

| Error | Reason |
|---|---|
| `NotFoundError` | The file or folder does not exist |
| `NotAllowedError` | The folder is read-only |
| `InvalidModificationError` | The folder is not empty |
| `TypeError` | The path leads out of the folder, the target is a link, or the disk does not support the name |
| `InvalidStateError` | The drive is not connected, or the user has taken back access |

## File names

Each kind of disk supports different file names:

| Disk | Characters that cannot be used | Other limits |
|---|---|---|
| Internal storage of iPhone and iPad | `:` | Upper and lower case do not differ |
| External drives with exFAT or FAT | `"`, `*`, `:`, `<`, `>`, `?`, `\|`, `\` | Upper and lower case do not differ, and the limits of `reserved` apply. On FAT32, a file can be up to 4 GB |

When a name comes from a web page or from the user, a program should first replace the characters that cannot be used according to `info()`, and then use the changed name for writing and for [reports](report.md#files).
