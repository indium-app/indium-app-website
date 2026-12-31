---
title: Permissions and firewall
nav: Permissions and firewall
description: The permissions a plug-in needs, and the firewall rules that control its connections. Functions that were not declared cannot be used.
---
# Permissions and firewall

Permissions decide which functions the programs of a plug-in can use. A plug-in must declare the permissions it needs in `plugin.json`. Everything that is not declared is unavailable.

```json
"engine": {
  "permissions": { "network": ["photos.example"], "storage": true }
}
```

`operation`, `engine` and `runtime` each declare their own permissions. `network`, `firewall` and `sockets` are shared by the whole plug-in: the app merges what the sections declare.

Before a plug-in is installed, the user sees all of its permissions. If an update needs more permissions, it is only installed after the user agrees.

## `permissions`

| Permission | Type | Description |
|---|---|---|
| `network` | `string[]` | The hosts to which the plug-in may connect. It applies to the [network](network.md), [subtasks](subtasks.md) and [FFmpeg](media.md). `*.example.com` includes `example.com`, and `*` stands for all hosts |
| `sockets` | `string[]` | Low-level connections: `tcp`, `udp`, and `listen` to accept connections from outside. [`indium.net`](network.md#netconnect) and the sockets of [WASM](wasm.md#connections) and [Linux](linux.md#firewall) all need it |
| `firewall` | [`FirewallRules`](#firewall) | Firewall rules, to specify ports and IP ranges or to block some of the connections |
| `web` | [`WebPermissions`](#web) | Permissions for the browser and web pages |
| `tasks` | `boolean` | Allows [`indium.tasks`](tasks.md) |
| `engines` | `string[]` | The plug-ins to whose task programs a download can be passed, by their id |
| `storage` | `boolean` | Allows [`indium.storage`](storage.md) |
| `cookies` | `'none' \| 'managed' \| 'read'` | How [logins](storage.md#login) can be used. With `managed`, the plug-in can use them but cannot see them. With `read`, it can read them. A plug-in with both `managed` and `sockets` [can read them, too](storage.md#jarread) |

`network` should list the hosts to which the plug-in actually connects. This includes the hosts of files that [`onAdd`](engine.md#engineonadd) returns and of files that subtasks download. Files that the UI passes to other engines with [`tasks.create`](tasks.md#taskscreate) do not have to be listed.

## `web`

`web` contains the permissions for the browser, for pages with a URL and for background pages.

| Field | Type | Description |
|---|---|---|
| `navigate` | `string[]` | The websites that can be opened. `*` stands for all websites |
| `downloads` | `{ page?, user? }` | How [downloads are handled](#downloads). `page` is for downloads that a web page starts, `user` for downloads that the user chooses after a long press on a link |
| `linkMenu` | `(string \| object)[]` | The menu for a long press on a link. `"download"` is "Download Link". A custom item is written as `{ "id": "save", "title": "Save for later" }` and sends the event [`menu`](browser.md#menu) when it is chosen |
| `sniff` | `string[]` | The media to detect: `hls`, `dash`, `video`, `audio`, or `all`. In addition, `mse` is for [recording](browser.md#browserrecord) and `fullscreen` for [videos that enter full screen](browser.md#browserdetect). `all` includes both |
| `openApps` | `'off' \| 'on' \| 'event'` | Whether web pages [can open other apps](#openapps) |
| `script` | `'page'` | Runs scripts in the same environment as the page's own programs. Without it the environments are separate |

### `downloads`

This field decides whether the app or the plug-in's program handles a download on a web page.

| Value | Description |
|---|---|
| `on` | The default. Attachments and content that the browser cannot show open the New Download window. If the user cancels, the web page continues with it |
| `event` | Every response sends the event [`download`](browser.md#download), and the program decides |
| `off` | Nothing is downloaded |

### `openApps`

This field decides whether a link on a web page can leave the browser and open another app.

| Value | Description |
|---|---|
| `off` | The default. Links open in the page, and URLs that belong to other apps (such as `youtube:` and `mailto:`) have no effect |
| `on` | If an app handles the link, it opens, as in Safari |
| `event` | The event [`openApp`](browser.md#openapp) is sent, and the program decides |

## Firewall

Firewall rules have the type `FirewallRules` and control the connections of a plug-in precisely. `network` and `sockets` are short forms of them. If both are declared, the rules of `firewall` are applied first.

```json
"firewall": {
  "names": [
    { "hosts": ["ads.example.com"], "action": "drop" },
    { "hosts": ["*.example.com"], "action": "allow" }
  ],
  "packets": [
    { "transport": "udp", "endpoints": ["0.0.0.0/0:6881-6889", "[::/0]:6881-6889"], "action": "allow" }
  ]
}
```

`names` contains rules for domains:

| `names` | Type | Description |
|---|---|---|
| `hosts` | `string[]` | The domains to which the rule applies |
| `action` | `'allow' \| 'drop'` | Whether to allow or to block |

`packets` contains rules for addresses and ports:

| `packets` | Type | Default | Description |
|---|---|---|---|
| `direction` | `'outbound' \| 'inbound'` | `outbound` | The direction of the connection |
| `transport` | `'tcp' \| 'udp' \| 'any'` | `any` | The transport protocol |
| `endpoints` | `string[]` | | Addresses and ports, for example `192.168.0.0/16`, `0.0.0.0/0:5353`, `[::/0]:5353`, `*:6881-6889`, `*` |
| `action` | `'allow' \| 'drop'` | | Whether to allow or to block |

The app decides about a connection in this order:

1. `names` and `packets` are each read from top to bottom. The first matching rule counts.
2. If either result is `drop`, the connection is blocked.
3. If either result is `allow`, the connection is allowed.
4. If neither has a matching rule, the connection is blocked. The firewall of a task uses its `default` in this case.

With a proxy, the rules are compared with the address of the proxy and the domain of the destination.

### Three levels of rules

The app, the plug-in and the task each have their own rules. A connection is only made if all three levels allow it. The user can change the rules on every level.

The app enforces the rules of a task. Daemons are the exception: there [the program itself must follow them](daemon.md#firewall-of-a-task).
