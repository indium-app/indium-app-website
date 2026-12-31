---
title: Running a plug-in directory
description: A copy of one repository provides submissions, reviews, signing, publishing and web pages.
---
# Running a plug-in directory

A plug-in directory is where the app gets plug-ins from. Anyone can create one by copying the repository of the template. It includes receiving PRs, review reports, signing, publishing, and web pages for users. The official plug-in directory uses the same programs and the same format.

- The [publishing guide](publish.md) describes how to publish a plug-in.
- This page describes how to run a plug-in directory.
- `docs/market.md` in the source code of Indium documents the format of the lists, the trust model and the checks that the app performs.

## How it works

1. An author opens a PR with `market-tool publish`. The PR only adds one file, `lists/<list>/plugins/<id>.json`, with the location of the repository, the signed commit and the public key of the author.
2. The job `review` makes the plug-in's bundle in the same way, verifies the author's signature and posts a report as a comment on the PR.
3. A maintainer reviews and merges the PR.
4. The job `publish` puts the new bundle into a release of this repository, updates and signs `<list>.json`, and deploys to GitHub Pages.

Published versions are not made again. When a list is signed again each week, the existing files are used. If the content of a version has changed, publishing is refused.

```
market.json                    settings: URLs, version of market-tool, every list
lists/<list>/plugins/<id>.json  one file per plug-in
pages/                         web pages for users
scripts/                       scripts for CI
.github/workflows/review.yml          PR: makes the bundle and the review report, without any permissions
.github/workflows/review-comment.yml  posts the report on the PR; merges automatically if the list has autoApprove
.github/workflows/publish.yml         main: signs and publishes
```

## Setup

Creating the keys requires a computer with Swift 6, running macOS or Linux.

1. Create a new public repository from the [template](https://github.com/HuJK/indium-download-manager/tree/main/market-template).
2. Create a signing key:

   ```sh
   git clone https://github.com/HuJK/indium-download-manager
   cd indium-download-manager/Packages/DMKit
   swift run market-tool keygen
   ```

   The command prints `private`, `public` and `fingerprint`. The private key must not be put into any repository. A secret on GitHub cannot be read again, so a separate backup is needed.
3. Make these settings on GitHub:
   - In Settings → Pages, set Source to **GitHub Actions**.
   - In Settings → Environments → `github-pages`, add a secret for each list. Its content is the private key of that list, and its name is `signingKeySecret` in `market.json`.
     Only keep `main` under Deployment branches.
   - Protect the branch `main` so that only maintainers can merge.
4. Change `market.json` as described in the next section.
5. Delete `lists/index/plugins/example.json`. This example points to a repository that does not exist.
6. Push to `main`. The web page is then at `https://OWNER.github.io/REPO/` and the list at `https://OWNER.github.io/REPO/index.json`.
7. Give the **URL of the web page** to users. In the full edition of the app, they can paste it in "Settings > Sources > +", or tap "Add as Update Source" on the web page. The app shows the fingerprint of the public key. The fingerprint should also be published in another way, so that users can compare it.

## market.json

| Field | Description |
|---|---|
| `homepage` | The home page of the plug-in directory, shown at the bottom of the web page |
| `siteURL` | The URL where the lists are published. CI downloads the current lists from there and compares them, so that no plug-in disappears and no published version is replaced |
| `bundleURLs` | The URLs for downloading bundles. The app tries them in order. `{list}`, `{id}`, `{version}` and `{sha256}` are replaced by the actual values. The default is a release of this repository |
| `serialOffset` | Adjusts the serial number of the lists, see [serial](#serial) |
| `tool.repo`, `tool.commit` | The repository of `market-tool` and the pinned commit. CI always compiles it from source |
| `signingEnvironment` | Optional. The environment with the private keys, `github-pages` by default |
| `pagesRepo` | Optional, in the form `owner/repo`. For web pages in another repository, see [Web pages in another repository](#web-pages-in-another-repository) |
| `lists` | All lists, one item for each |

Each list has these fields:

| Field | Description |
|---|---|
| `name` | The name of the list, in lowercase letters and digits. Its folder is `lists/<name>/`, and it is published as `<name>.json` |
| `id`, `title`, `description` | The identifier, title and description of the plug-in directory. Each list needs a different `id`, which must not change after publication |
| `publicKey` | The public key of the list |
| `signingKeySecret` | The name of the secret with the private key. The job of a list can only access its own key |
| `accepts` | The kinds of plug-ins that are accepted. `"build"` stands for plug-ins that the directory makes from source, `"prebuilt"` for plug-ins that the author builds. The default is only `build` |
| `prebuiltNeedsSource` | If `true`, plug-ins built by the author must have public source code as well |
| `autoApprove` | If `true`, updates that the same author signed and that need no more permissions are merged automatically. By default, a person reviews them |
| `maxBundleMiB` | The greatest size of a bundle in MiB. The default is 64 and the maximum is 256, which is also the limit of the app |
| `expiresDays` | The number of days for which a list is valid, 30 by default. Lists are signed again every week, so it must be greater than 7 |
| `previousPublicKey` | The old public key. Only needed for the first publication after the key was replaced |

To add a list, add an item to `lists` and create the folder `lists/<name>/plugins/`.

**If CI cannot handle the builds**, add `"prebuilt"` to `accepts`. CI then only downloads and checks files and does not build. The disadvantage is that nobody confirms that a file matches the source code.

**A limit of `autoApprove`**: if the branch `main` requires an approval, automatic merging fails.

## Review guide

When somebody contributes for the first time, a maintainer must click "Approve and run" on the PR before CI runs.

The report states the level of the review:

- **Light review**: no additional permissions, and only the runtime `js`. It is enough to check the changes of the source code. The main points are connections to new hosts and obfuscated code.
- **Full review**: new plug-ins, additional permissions, another repository, runtimes other than `js`, use of sockets, daemons, and all files built by the author.

A review has these steps:

1. Open the comparison linked in the report and check the changes of the source code. Dependencies and lock files are code as well and need to be checked, too.
2. Compare the permissions. All hosts to which the program actually connects must be listed, and the list must not be too broad, for example `*`.
3. Check whether the build command in `indium-build.json` is reasonable.
4. Check whether the licence allows redistribution.
5. For plug-ins built by the author, **merging means trusting the author**. The report lists the files in the bundle and, for updates, the differences from the previous content.
6. For plug-ins without public source code, check whether the README states the servers to which the plug-in connects and the data it sends. Deliberately obfuscated code is not accepted.
7. For daemons, check whether they **follow the firewall of each task**, as described in the next section.

### Daemons and the firewall of a task

A daemon serves all tasks with one program. The app only knows that a plug-in is connecting and cannot tell to which task a connection belongs. The app therefore passes the rules of a task to the program as the parameter `firewall`, and the program applies them itself. The app can only block connections for the whole app and for the whole plug-in. **On the level of a task, the plug-in must follow the rules, and only the review can confirm that it does.** A plug-in that does not follow them cannot be published.

The review checks these points:

- `parameters` contains `firewall`, and the program actually uses the rules it receives.
- **Every** connection for a task applies the rules of that task. This includes TCP, UDP, domain lookups, addresses after a redirect, and connections made by libraries or external programs.
- If the rules change while a task is running (`update`), the new rules apply immediately.
- If the program cannot understand or apply a rule, it refuses the connection. It must not treat this as permission.
- The README describes shared connections that do not belong to a task (such as the DHT), with their purpose and destination.

Every update of a daemon needs a full review. `autoApprove` cannot be used for it. If a published plug-in turns out not to follow the rules, delist it or revoke that version as described in the next section.

This requirement applies from the version of Indium that supports the parameter `firewall`.

If a PR changes `scripts/`, `.github/`, `pages/` or `market.json`, the report was made by the programs of the PR itself. It **cannot be trusted**, and every line must be checked.

**Marking a plug-in as "Source checked"**: for a plug-in that is built by its author and has public source code, a maintainer, or somebody whom the maintainer trusts, can build it from source. If the `sha256` is the same, this can be added to the file of the plug-in:

```json
"verified": { "sha256": "…64 digits…", "by": "who checked it" }
```

It only applies to that file. A new version has to be checked again.

## Delisting and revoking

A published plug-in **stays in the list forever**, and its registry file must not be deleted. Both delisting a plug-in and revoking old versions are done by changing `minimumVersion` in the registry file:

- **Delist**: set `"minimumVersion": "inf"`. All versions are revoked. The item stays in the list but can no longer be downloaded.
- **State the reason**: set `"revocationReason": "Contains a malicious script"`. This field is optional and can have up to 300 characters. The app shows it in its notice.
- **Restore after a correction**: the author submits a new version in a PR (a change of `commit`), and `minimumVersion` is set to the corrected version, for example `"1.2.1"`. Older versions count as revoked.

```json
{
  "authorKey": "ssh-ed25519 AAAA…",
  "commit": "the commit of the corrected version",
  "minimumVersion": "1.2.1",
  "repo": "https://github.com/OWNER/bad-plugin",
  "revocationReason": "1.2.0 writes login data into its log file"
}
```

The app stores each list that it downloads until the next download replaces it. A plug-in below `minimumVersion` can no longer be installed from the plug-in directory or from a file.
Installed plug-ins can still be used. The app informs the user that the plug-in was delisted or that this version was revoked, and shows the reason. The user decides whether to remove it.
The app downloads the lists again when "Manage Plug-ins" is opened, and once every few hours when "Plug-ins" is opened.

A registry file must not be deleted because the item would then be missing from the list, and the app could not learn that the plug-in was revoked. `publish` downloads the current lists from the website (`siteURL` in `market.json`) for a comparison
and refuses to publish if an item is missing. The review report also marks a deletion as a failure.

## Other settings

### Web pages in another repository

If the plug-in directory is part of a larger website, or its URL should be the root domain of an organization, the web pages can be in another repository. With `pagesRepo` in `market.json`, `publish` does not deploy to its own Pages
but pushes the whole website to the branch `main` of that repository, whose Pages must be deployed from `main`.

- This needs a deploy key of that repository with write access. The private key belongs in the environment used for signing, under the name `SITE_DEPLOY_KEY`.
- For customized web pages, add `site/build.py`, which receives the output folder. Without this file, the content of `pages/` is used.

### Mirrors

Bundles are verified with the signed list, so they can be stored anywhere, for example in a place from which users in mainland China can download. Put the same files there and add the URL to `bundleURLs`.

### serial

`serial` is the serial number of a list. It is the run number of the workflow plus `serialOffset` in `market.json`. The app refuses a list whose serial number is lower than before. If the publish workflow is deleted and created again, the run number starts from 1. The same happens after moving to a new repository. In both cases, `serialOffset` must be set to a number greater than the serial number published last.

### Replacing a key

Each list has a key of its own. If a key was leaked, replace it as follows: delete the secret immediately, create a new key, and update `publicKey` of that list in `market.json` and the secret
(with the old public key in `previousPublicKey` for the first publication). Then publish again and ask users to remove the old plug-in directory and to add it again with the new public key. The serial number of the new list must still be greater than that of the old one. In the same repository, the run number continues to increase, so usually nothing has to be done. After moving to a new repository, `serialOffset` must be set.

## Summary of the security design

- Every version must have a signature of the author, always with the same key. The app checks it as well, so even an attacker who controls the plug-in directory cannot replace installed plug-ins.
- The build commands of plug-ins are untrusted code. They run in a container, and that job has no secrets and only read access. `review.yml` must not be changed to use `pull_request_target`.
- CI only downloads files built by authors, compares them and lists their content. It does not run them.
- Jobs with a signing key do not run code of plug-ins. Every job compiles `market-tool` from the pinned commit.
- The job for automatic merging only reads a PR as data, and the bundle in the report must be exactly the one that the author signed.
- Only one `publish` runs at a time, so an older serial number does not replace a newer one.
- Lists expire and are signed again every week.
- For production use, it is recommended to pin the actions in the workflows to commit SHAs as well.
