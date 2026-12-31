---
title: Publishing guide
nav: Publishing guide
description: Building, signing and submitting a plug-in with one command, the three kinds of plug-ins, updates, delisting and signing keys.
---
# Publishing guide

This page describes how to publish a plug-in in this plug-in directory, and how to update and delist it later. `market-tool` carries out the process: it builds the plug-in, signs it with the author's key and opens a pull request (PR) in the repository of the plug-in directory. After a maintainer has reviewed and merged it, the plug-in appears in the plug-in directory.

```sh
market-tool publish ./my-plugin --store indium-app/indium-app-website --list extra --key ~/.ssh/indium-release.pub
```

`extra` is the name of a list. The other list is `se`. [Two lists](#two-lists) explains how they differ.

## Two lists

The official plug-in directory has two lists. Both only accept plug-ins that have public source code and are built by the plug-in directory:

| `--list` | Web page | Content |
|---|---|---|
| `extra` | [Plug-in Store (Extra)](https://indium-app.github.io/en/extra/) | Accepts all plug-ins |
| `se` | [Plug-in List (SE)](https://indium-app.github.io/en/se/) | Plug-ins that are suitable for the App Store. Indium SE only shows this list |

The full id of a plug-in includes the name of the list. If a plug-in moves to the other list, users have to install it again.

Plug-ins whose build needs a lot of resources and plug-ins without public source code cannot be published in the official plug-in directory. They can be published in [plug-in directories run by others](directory.md).

## Preparing the first publication

1. **A public git repository** with `plugin.json` in its root or in a subfolder.
2. **A key only for publishing**, which signs every version of the plug-in:

   ```sh
   ssh-keygen -t ed25519 -f ~/.ssh/indium-release
   ```

   **The private key must be backed up.** The app only accepts updates signed with the same key, and a lost key cannot be replaced. Do not use the key with which you normally sign commits, and do not put the private key into CI.
3. **Tools**: `git`, [`gh`](https://cli.github.com) of GitHub (run `gh auth login` first), `jq` and Swift 6, on macOS or Linux. Plug-ins that need a build also require Docker.
   A script in this repository compiles `market-tool`. The last line of its output is the location of the program:

   ```sh
   scripts/install-market-tool.sh
   ```

## Publishing and updating

To publish a new version, change `version` in `plugin.json`, commit, push, and run the command at the beginning of this page. The command performs these steps:

1. It makes the bundle from the files in the commit and computes its sha256.
2. It creates a commit that contains this hash, signs it with the author's key and tags it `v<version>`. For a plug-in in a subfolder, the tag is `<id>-v<version>`. This commit is not added to the author's branch.
3. It lists the actions that follow and asks whether to continue.
4. It pushes the tag and opens a PR in this repository.

The PR only adds one file, `lists/<list>/plugins/<id>.json`. An update only changes `commit` in it:

```json
{
  "authorKey": "ssh-ed25519 AAAA…",
  "commit": "the 40-digit SHA of the commit for publishing",
  "repo": "https://github.com/you/my-plugin"
}
```

CI makes the bundle again, verifies the signature and posts a report as a comment on the PR.

- The content of a published version cannot be replaced. A mistake requires a new version.
- The user is asked again before these updates: more permissions, a change to a plug-in built by the author, or a change to a plug-in without public source code.
- If a list has `autoApprove`, updates that are signed with the same key and need no more permissions are merged automatically.

## Three kinds of plug-ins

There are three kinds of plug-ins, depending on how they are built. They differ in what the author prepares and in what the user sees:

| Kind | What the author prepares | What the plug-in directory does | What the user sees |
|---|---|---|---|
| The source code is the product (JavaScript) | No additional files | Packs the author's commit and compares the hash | Built from source |
| [Plug-ins that need a build](#plug-ins-that-need-a-build) | `indium-build.json` | Builds in the same container and compares the hash | Built from source |
| [Plug-ins built by the author](#plug-ins-built-by-the-author) | The built files, and `--prebuilt` in the command | Downloads and compares the hash without building | "Source not checked" or "Source not public" |

`accepts` in `market.json` states the kinds that a list accepts. `build` stands for the first two and `prebuilt` for the third. The default is only `build`.

## Plug-ins that need a build

These plug-ins need an `indium-build.json` in their folder that describes the build. The author's computer and the CI of the plug-in directory both follow it, and their results must be exactly the same:

```json
{
  "image": "docker.io/library/node@sha256:<64 digits>",
  "command": "npm ci --ignore-scripts && npm run build",
  "outputDir": "dist"
}
```

| Field | Description |
|---|---|
| `image` | The container image for the build. It must be given with `@sha256:`, and tags are not accepted. `docker buildx imagetools inspect node:22-slim` shows the `Digest` |
| `command` | The build command, run with `sh` in the plug-in's folder |
| `outputDir` | The folder with the finished plug-in, `.` by default. `plugin.json` must be at its top level |
| `include` | Only these paths are included. It is usually needed if `outputDir` is `.`, because `node_modules` would be included otherwise. If the plug-in has translations, `locales` must be listed |
| `clean` | Paths that are deleted before the build, `outputDir` by default. It is required if `outputDir` is `.` |
| `platform` | `linux/amd64` or `linux/arm64`. CI uses amd64, so it is required if the result depends on the platform |

A plug-in that needs no build but should only include some of its files can use `include` alone.

Before opening a PR, check that the build is reproducible. Run this command twice. The `sha256` in the output must be the same:

```sh
market-tool build ./my-plugin --out /tmp/test.tar
```

There are four common reasons for different results: the versions of dependencies are not locked (use `npm ci`), the build downloads something that changes, the result contains random numbers or times, or a Mac has built for arm64.
`SOURCE_DATE_EPOCH`, the time zone and the locale are already fixed. There is no `.git` during the build, so the version must be read from a file.

## Plug-ins built by the author

An author can provide files that are already built, and the plug-in directory publishes them directly:

```sh
market-tool publish ./my-plugin --prebuilt ./out --store indium-app/indium-app-website --list extra --key ~/.ssh/indium-release.pub
```

- `./out` is the folder with the built files, or a file packed with `market-tool pack`. `plugin.json` must be at the top level.
- The file is put into a GitHub release of the author's repository, and the plug-in directory keeps a copy for the app to download.
- After others have built the same file from the public source code, maintainers can mark the plug-in as "Source checked".

Plug-ins without public source code also need `--closed-source`. The repository itself must still be public, and its `README.md` must state the servers to which the plug-in connects, the data it sends, whether an account or a payment is needed, and how to get in touch.
The code can be minified but must not be deliberately obfuscated. **Opening a PR means agreeing that this plug-in directory redistributes the file.**

A plug-in can have any licence. Using the functions of `indium.*` does not require a plug-in to publish its source code. `LICENSE.PLUGINS.md` in the source code of the app has the details.

## What is reviewed

Maintainers check these points:

- The program does what the description of the plug-in says.
- Only necessary permissions are declared. `network` may only contain `*` if the plug-in really has to connect to any website.
- For the work of others, the licence allows redistribution.
- There is no deliberately obfuscated code.
- **Daemons must follow the firewall of each task.** Every connection for a task must apply the rules in the parameter `firewall`, including UDP, domain lookups, redirects and connections made by libraries. If the rules change while a task is running, they must apply immediately. If a rule cannot be understood, the connection must be refused. Connections that do not belong to a task (such as the DHT) should be described in the README.

A PR can only contain one plug-in and must not change `scripts/`, `.github/`, `pages/` or `market.json`.

## Delisting

To delist a plug-in, open a PR that adds `"minimumVersion": "inf"` to the file of the plug-in. `"revocationReason"` can state the reason. To revoke only old versions, set `minimumVersion` to the corrected version.
Do not delete the file. The app could not learn that the plug-in was delisted. Installed plug-ins can still be used, and the app informs the user.

## Lost keys

The key of a published plug-in cannot be replaced. If it is lost, publish the plug-in again with a new key and a new `id`, delist the old one, and state the name of the new plug-in in `revocationReason`. The same applies if the private key was leaked. In that case, delist the plug-in immediately.

## Publishing Gopeed extensions and userscripts of others

Gopeed extensions and userscripts can be published by somebody other than the original author. The files of the author do not have to be changed, and the person who ports them signs them. First, make sure that the licence allows redistribution. Then fork the repository of the author and write a registry file. Compared with an ordinary one, it has the additional field `port`:

```json
{
  "repo": "https://github.com/OWNER/gopeed-extension-xxx",
  "commit": "0000000000000000000000000000000000000000",
  "authorKey": "ssh-ed25519 AAAA…",
  "port": {
    "compat": "gopeed@2",
    "author": "original author",
    "summary": "one line",
    "permissions": { "network": ["api.xxx.com"], "tasks": true },
    "build": { "include": ["manifest.json", "dist"] }
  }
}
```

Next, sign a version in the fork. The command fills in `commit`:

```sh
market-tool release ./gopeed-extension-xxx --entry lists/extra/plugins/xxx.json --key ~/.ssh/indium-release.pub --out ./out
```

Finally, push the tag to the fork, put `out/xxx.json` back into `lists/extra/plugins/` and open a PR.

| Field of `port` | Description |
|---|---|
| `compat` | `gopeed@2` or `userscript@1` |
| `permissions` | The required permissions, which the person who ports it compiles from the code. For a userscript, `@connect` is a guide: `@connect example.com` corresponds to `*.example.com` |
| `name`, `summary`, `author`, `homepage`, `minAppVersion` | Information about the plug-in. The defaults come from the original author |
| `language`, `defaultLanguage`, `locales` | The original language, the default language and translations. If the original language is uncertain, leave it out |
| `build` | The content of `indium-build.json`. A userscript can only use `include` with its `.user.js` file |
| `pins` | The hashes of the files in `@require` and `@resource` of a userscript. URLs that already end in `#sha256=…` do not need one |

This command lists the necessary `pins` in its report:

```sh
market-tool build ./my-script --entry lists/extra/plugins/xxx.json --out /tmp/test.tar --report report.md
```

## Publishing without `publish`

`market-tool release` does the same work as `publish` but does not use the network. The author pushes the tag and opens the PR. This suits plug-ins that are not on GitHub, and built files that are stored elsewhere (with `--prebuilt-url`).

## Common error messages

| Message | What to do |
|---|---|
| `commit your changes first` | The bundle is made from a commit, so commit the changes first |
| `the tag v1.0.0 exists` | This version was already published. Increase `version`. If the last attempt was not completed, run `git tag -d v1.0.0` and try again |
| `this plugin is published with the author key …` | Use the key of the first publication |
| `this list only takes plugins it can build from source` | This list does not accept plug-ins built by the author |
| `The author signed the bundle …, but this one is …` | The plug-in directory built something else than what the author signed, see [Plug-ins that need a build](#plug-ins-that-need-a-build) |
| `a build command needs an "image" pinned by digest` | Give `image` with `@sha256:…` |
