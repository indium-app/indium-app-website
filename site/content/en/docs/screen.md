---
title: Screen
nav: Screen
description: The plug-in's own pages, its browser, and background pages that the user does not see.
---
# Screen

This chapter describes how a plug-in shows content and how it operates web pages. A plug-in can use three kinds:

- **Pages** are HTML files in the plug-in. They show the plug-in's own interface.
- The **browser** is provided by the app, with an address bar and tabs. The user visits websites with it. The plug-in learns of navigation, downloads and media that were found, and it can add buttons and [page scripts](scripts.md).
- **Background pages** are not shown to the user. A program uses them to load web pages, read their content and press their buttons.

The app shows the content and passes the user's actions and the events of the browser to the plug-in's program.

## Integration

| Runtime | Receiving calls from the app | Calling the app |
|---|---|---|
| [JS](js.md) | Register [`indium.operation.onRequest()`](ui.md#operationonrequest), [`indium.on()`](ui.md#on) and [`indium.engine.onPage()`](engine.md#engineonpage), and answer with the return value | Use [`indium.browser`](browser.md) and [`indium.web`](web.md) |
| [WASM](wasm.md) | Export `daemon.request`, `daemon.browser` and `engine.page`, and answer with the return value | Use the imported `browser.*`, `tab.*`, `web.*` and `page.*` |
| [Linux](linux.md#format) | Receive a `call` of the same name and answer with `reply` | Send a `call` of the same name |

Pages are declared in [`pages`](manifest.md#operation) in the same way for all runtimes. In Linux, the program can also provide the content of the pages, see [`runtime.ui`](manifest.md#runtime).

## Functions

| Chapter | Content |
|---|---|
| [UI](ui.md) | Functions that the app calls |
| [Browser](browser.md) | Tabs, the toolbar, downloads and media that were found |
| [Background pages](web.md) | Opening and operating pages that the user does not see |
