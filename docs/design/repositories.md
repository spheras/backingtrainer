# Linked repositories: design

**Recommendation.** A repository is a folder of static files at an `https` address: `repository.json`, `index.json` and one folder per piece, almost what we publish today. The app keeps a list of repositories, ours first and always there. Everything from outside goes through one download function, one validator and one SVG filter. Our own list suggests others, all off until switched on. No server, no accounts, no signatures, no code from third parties.

**Already done.** A score could inject code into the app through “Add a piece” (section 6): `score/harmless.ts` and one option in `score/worker.ts` close that door.

"Measured" below means run on 26 December 2026 against this repository or the live hosts. Everything else has a link.

## 1. What others do, and what we take

| System | What it teaches | Taken |
|---|---|---|
| [F-Droid](https://f-droid.org/en/docs/All_our_APIs/) | A small `entry.json` leads to the big index; both signed, because what it delivers is executable | The small file and the big one. Not the signatures: ours is data |
| [Podcasts](https://podcasting2.org/docs/podcast-namespace/tags/guid) | `podcast:guid` is given once and follows the podcast when its address changes | The repository's identity is not its address |
| [OPDS](https://specs.opds.io/opds-1.2) | Partial entries for lists, a complete one per publication | Same split as our `index.json` and `piece.json` |
| [Home Assistant](https://developers.home-assistant.io/docs/apps/repository/) | `repository.yaml` with name and maintainer, a template repository, "add by address" | All three |
| [HACS](https://www.hacs.xyz/docs/faq/custom_repositories/) | A default list, plus custom repositories by address | Same two ways in |
| [Obsidian](https://github.com/obsidianmd/obsidian-releases) | The directory is one JSON file changed by pull request; [malicious plugins are removed](https://docs.obsidian.md/Developer+policies) | Same. We also tell the app, so that installed copies stop |
| Kodi, Anki decks | From memory, not checked: third-party Kodi repositories harmed Kodi's name; Anki decks are copies with no live source | Name the source on every piece; keep a live link, not a copy |

## 2. Published format

```
repository.json          who, where, licence, languages   (< 64 KB, read first)
index.json               one card per piece               (< 3 MB, 2,000 pieces)
text/es.json             titles and comments in other languages (optional, one per language)
<piece-id>/piece.json  score.musicxml  [score2.musicxml]  [backing.mp3]  [guide.mp3]  [sample.mp3]
```

`repository.json`:

```json
{
  "format": "backingtrainer-repository", "schema": 1,
  "id": "k7m2q9xw4t3a",
  "name": "Clarinet Corner", "description": "Studies and duets for clarinet",
  "languages": ["en", "es"], "instruments": ["clarinet"],
  "maintainer": { "name": "Clarinet Corner", "contact": "https://example.org/clarinet/issues" },
  "licence": "CC-BY-SA-4.0",
  "updated": "2026-12-26", "revision": "9f2c41d07a1b", "pieces": 42,
  "moved": null
}
```

One card of `index.json` (`{"schema": 1, "withdrawn": ["old-id"], "works": {...}, "pieces": [...]}`):

```json
{
  "id": "baermann-op63-1", "title": "Study in C", "subtitle": "Op. 63 no. 1", "composer": "Carl Baermann",
  "collection": "Studies", "work": "baermann-op63", "movement": 1,
  "instrument": "clarinet", "key": { "fifths": 0, "mode": "major" }, "range": [52, 81],
  "level": 3, "duration": 74.2, "bpm": 96, "beat": 1, "kids": false,
  "palette": ["#12343b", "#2c7a7b", "#ffb454"], "ambience": "none", "contour": [60, 64, 67],
  "rev": "98ff8713c72vd52f", "files": { "piece.json": 21034, "score.musicxml": 48211, "backing.mp3": 1403322 }
}
```

`piece.json` keeps today's musical fields (`meter`, `bars`, `end`, `map`, `solo`, `second`, `played`, `band`, `fire`) and replaces the free text `rights` and `credits` with:

```json
"licence": { "score": "CC-BY-SA-4.0", "audio": "CC0-1.0" },
"credits": [{ "role": "edition", "name": "A. Player" }, { "role": "recording", "name": "A. Player" }],
"source": { "name": "First edition, 1873", "url": "https://imslp.org/…" }
```

Rules that matter:

- **Schema.** `schema` is one whole number for the whole repository. New optional fields do not change it. A higher number than the app knows means "update the app", never a guess. `minApp` is not needed.
- **Neutral values.** Today's index stores display text (`"Sol mayor"`, `"Flauta"`, `"Tradicional francesa"`). That cannot be the public format. Keys, instruments, parts and licences ([SPDX](https://spdx.org/licenses/)) are codes and the app words them. This fits the change of source language under way.
- **Languages.** Text inside the index is in `languages[0]`. The app picks the user's language, then English, then the first one.
- **Pitch.** Scores and notes are written as they sound. The app already transposes for the player.
- **`rev`** is a hash of all the files of the piece, not of its recipe. **`files`** gives exact sizes: progress is right, and a cut or half-published file is noticed (size differs: not stored, "try later").
- **`guide.mp3`.** The live guide is a flute made from samples between C4 and C7. For a tuba it would be absurd. A repository for another instrument brings its own guide; `engine.load(backing, solo)` already plays one for imported pieces.

### Ids that cannot clash

- The tool draws the repository `id` once: 12 characters of `[a-z2-7]`, 60 bits. It never changes, not even when the address does.
- Piece ids are local: `^[a-z0-9][a-z0-9-]{0,63}$`. Inside the app they become `k7m2q9xw4t3a:baermann-op63-1`.
- **Our pieces keep their bare ids.** `PieceState.key`, sessions, backups, `SCENES` and `friends.ts` stay valid with no migration. `mia-…` imports also stay.
- An `id` is only a claim. If a new address brings an `id` we already have, the app does not add it. It asks: "«X» seems to have moved here. Use the new address?" If our directory pins that `id` to another address, the answer is no.

## 3. Types

```ts
// core/repos.ts
export interface Manifest {
  id: string; name: string; description: string; languages: string[]; instruments: string[]
  maintainer: { name: string; contact: string }; licence: string
  updated: string; revision: string; pieces: number; moved: string | null
}
/** What this device knows of a repository. Stored whole in kv['repositories'] */
export interface Repo {
  id: string; url: string                       // canonical: https, ends in '/'
  manifest: Manifest; via: 'directory' | 'address' | 'link'
  on: boolean; kids: boolean                    // kids: its pieces also show in the children's mode
  added: number; checked: number                // last time it answered well
  trouble?: { since: number; kind: 'offline' | 'missing' | 'cors' | 'broken' | 'newer' | 'blocked' }
  gone?: boolean                                // removed: only name and address stay, for the progress
}
export interface DirectoryEntry {
  id: string; url: string; name: string; description: string
  instruments: string[]; languages: string[]; kids: boolean      // kids: we have looked at every piece
}
export interface Directory { schema: 1; suggested: DirectoryEntry[]; blocked: { id?: string; url?: string; piece?: string; why: 'rights' | 'harm' }[] }

// core/types.ts: PieceCard gains
source?: string                                 // Repo.id; absent = ours
files?: Record<string, number>
work?: string; movement?: number

// core/guard.ts: unknown in, a clean copy out, or an error that names the field
export function manifestOf(x: unknown): Manifest
export function cardsOf(x: unknown, repo: Repo): { cards: PieceCard[]; dropped: number; withdrawn: string[] }
export function infoOf(x: unknown, card: PieceCard): PieceInfo
```

`guard.ts` builds new objects field by field and never spreads what came in. A bad piece is dropped and counted. A bad manifest or index rejects the whole update and the last good copy stays.

## 4. How it is used

**Adding.** Settings → "Repertorios" → "Añadir". It accepts an address or the short form `user/name`, which becomes `https://user.github.io/name/`. The app reads `repository.json` and shows a sheet: name, who answers for it, number of pieces, instruments, licence, address, and "Its author answers for it, not Tutti Academy. That site will see your internet address". Nothing is added without that tap.

**Link and QR.** `https://<our app>/#repo=<encoded address>`. The part after `#` is not sent to any server. The template page of each repository draws this QR, so the phone's camera reads it and the app needs no scanner. The app opens the same sheet, cleans the address bar, and never adds by itself. A link opened from the camera may land in the browser and not in the installed app, which on iOS may have separate storage: the page also shows the short form to type.

**Directory.** `content/directory.json`, published with our app and changed by pull request. Suggested repositories appear in the same section with a switch, all off. A switch turned on is the same action as adding, with the same sheet the first time.

**On, off, remove.** Off hides its pieces and stops all requests to it; downloads stay. Remove deletes its cache at once and keeps the progress.

**Where it shows.**
- On every piece page: "From «Clarinet Corner» · CC BY-SA 4.0 · A. Player · Report a problem". On cards and rows from outside, the repository's name in small print. Ours carry no label.
- `kindOf` returns the repository's name for outside pieces, as it returns "Las mías" for imports. Otherwise fifty foreign collections would flood the home page. Its own collections remain searchable.
- One new facet in `filter.ts`, `source`, only when there is more than one.

**Refreshing.** Our index loads as now and nothing waits for the others. Theirs come from the cache at once, and are refreshed in the background once a day or on request. The manifest goes first; the index only if `revision` changed. Changes are applied when no piece is open: `App.vue` finds the card in `pieces`, so a piece that vanished mid-play would close the stand.

## 5. When things go wrong

| Case | What happens |
|---|---|
| Slow | 10 s for the manifest, 20 s without a byte for files. The library is already on screen |
| Down, or 404 | Last good list stays. Downloaded pieces play. Others say "«X» does not answer". After 30 days Settings suggests removing it |
| No CORS header | The browser cannot tell this from "down". The message says both, and the validator tells the maintainer exactly |
| Invalid index | Rejected whole, last good copy stays, "the list of «X» is broken" with its contact |
| Piece in `withdrawn` | Hidden and its files deleted at the next refresh |
| Piece simply missing | Hidden; files deleted after 30 days, in case it was a mistake |
| `moved` or a redirect to another site | Asks before following. Same `id`, so progress and downloads stay |

**Progress and statistics never depend on a repository.** States and sessions stay in the database under the full id. Minutes, days and stars count the same. `Progress.vue` today drops rows without a card: it should show them in grey with the title every session already stores and the name kept in the `gone` record. Adding the repository again brings everything back. Backups gain an optional `repositories` list (addresses and names); old versions of the app ignore it.

**Storage.** One Cache bucket per repository, `bt-repo-<id>`; ours stays in `bt-content-v1`.
- `tidy()` today deletes every cached file whose folder name is not in the list it receives, reading only the last two parts of the path. With several sources it would delete the downloads of a repository that is off or down, and mix up equal ids. It must work per bucket, with the full list of that repository.
- Browsers give a site plenty ([up to 60 % of the disk in Chromium and Safari, the smaller of 10 % and 10 GiB in Firefox](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria)) but [WebKit evicts a site as a whole](https://webkit.org/blog/14403/updates-to-storage-policy/). A greedy repository could therefore cost the user their progress. So: 300 MB each for what is kept by playing, the least recently played goes first, and "Download all" shows the megabytes and lifts the limit for that repository. The app already asks for persistent storage when a profile is created; ask again when a repository is added.
- When the device is full, outside pieces go before ours.
- The service worker needs no change: it only precaches the app, and pieces go through the Cache API from `content.ts`.

## 6. Security: everything from outside is hostile

**Measured on Verovio 6.5.0 with our options:**
- Text in MusicXML (lyrics, words) comes out escaped. Good.
- `color="url(https://…)"` on a note comes out as `fill="url(https://…)"`: at least a route to try for tracking.
- Verovio guesses the format of the file. **An MEI file disguised as `.musicxml`, or inside an `.mxl`, puts its own SVG in the drawing word for word, including `<image onerror="alert(1)">`.** `Stand.vue` inserts that with `innerHTML`, where such a handler would run. I checked the string Verovio produces, not the run in the app.
- With `inputFrom: 'musicxml'` both disguises yield nothing, and the first page of 74 of our scores (one in four) is drawn exactly the same.
- One regular expression in `worker.ts` takes quadratic time on unclosed `<direction>`: 187 KB took 3.3 s, so 3 MB would take many minutes.

**Five barriers:**
1. **One door.** `fetch(url, { mode: 'cors', credentials: 'omit', referrerPolicy: 'no-referrer' })`, only under the repository's own address. File names are ours, never taken from the index. `sample.mp3` also goes through it, instead of `new Audio(url)`. Redirects are refused, except on the manifest, where a new site is a question to the user.
2. **Limits, counted while reading** (a `Content-Length` can lie): manifest 64 KB, index 3 MB, `piece.json` 1 MB, score 3 MB, sample 1 MB, audio 20 MB and 30 minutes. A small mp3 at a very low bitrate can decode to gigabytes, so its frames are counted before `decodeAudioData`.
3. **Validation** (`guard.ts`): finite numbers in range, `map.q` and `map.t` equally long and rising, colours only `#rrggbb`, `ambience` from the list, text cut to length and stripped of control and direction-changing characters. Text is always shown with `{{ }}`, never as HTML or Markdown.
4. **Score.** `inputFrom: 'musicxml'`; only `.musicxml`, not `.mxl`, from repositories (compressed files hide their size); 20 s in the worker, then `terminate()` and a new one. The SVG is parsed as XML in `score/clean.ts` and copied node by node from an allowlist. Our whole catalogue uses 13 elements (`svg desc defs path style g text tspan ellipse use polygon polyline rect`) and 33 attributes; `href` always begins with `#`. No `on…`, no `url(…)`, and `<style>` only as Verovio writes it.
5. **Content Security Policy** as a `<meta>`, only in the build, as a net under the rest: `default-src 'self'; script-src 'self' 'wasm-unsafe-eval' blob:; style-src 'self' 'unsafe-inline'; font-src 'self' data:; img-src 'self' data: blob:; media-src 'self' blob:; connect-src 'self' https:; object-src 'none'; base-uri 'none'; form-action 'none'`. `blob:` is there because `signalsmith-stretch` loads its worklet that way. Verovio embeds its font as `data:`.

**Links.** Only `https:`; `mailto:` just for the contact. They open with `rel="noopener noreferrer"`, show the real host, and do not exist in the children's mode. `#repo=` links to a private address are refused (typed ones are allowed, for a server at home; [Chrome asks for permission since version 142](https://developer.chrome.com/blog/local-network-access)).

**Tracking.** A repository sees the internet address and what is downloaded. It cannot be avoided without a server, so it is said when adding. No requests to repositories that are off, and none to those not allowed for children while the profile is a child's.

## 7. Responsibility

Not legal advice; somebody who knows should confirm it before the directory opens.

- **Rights.** Spanish law ([LSSI, article 17](https://www.boe.es/buscar/act.php?id=BOE-A-2002-13758#a17)) covers directories of links: no liability without actual knowledge that the content is unlawful or, with it, if the link is diligently removed. The EU Court (GS Media, C-160/15, read [in summary](https://wilmap.stanford.edu/node/29780)) looks at whether the linker knew and whether there was profit. So: link and do not copy, stay non-commercial, act on notices, keep a dated record. Suggesting a repository means looking at it first, so the directory stays short.
- **The maintainer declares** in the pull request that they have the rights of score, edition and recording in their country. A licence per piece is compulsory: the validator fails without it and the app says "licence not declared". We do not certify terms of protection, which change by country.
- **Takedown.** "Report a problem" on each piece shows the maintainer's contact, and ours if the repository is in the directory. We can (a) stop suggesting it; (b) add it, or one piece, to `blocked`. For `rights`, the app switches it off, says why, and leaves files the user already has. For `harm`, it stops using it and deletes the files. This also reaches repositories added by hand, at the next refresh of our content. `blocked` is only for clear cases and its history is public.
- **Children.** A repository's own `kids: true` is ignored unless its switch "Also in the children's mode" is on. That switch starts off, and the directory's `kids` only recommends it. The section is hidden in that mode. It is not a lock: one goes in and out of the children's mode with a button, by decision, and the text must not promise more.

## 8. Hosting: what works

Measured with an `Origin` header; limits from each provider.

| Host | Readable from another site? | Limits |
|---|---|---|
| GitHub Pages (**recommended**) | Yes, `*` | [1 GB per site, 100 GB a month (soft), 10 min per deploy](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits); [files up to 100 MiB](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) |
| GitLab Pages | Yes, `*` on `pages.gitlab.io` | [1 GB per site](https://docs.gitlab.com/user/gitlab_com/) |
| Codeberg Pages | Yes, `*` on `codeberg.page` | Not checked |
| Netlify | **Not by default** (its own site sends none) | Needs a [`_headers`](https://docs.netlify.com/manage/routing/headers/) file: `/*` and `Access-Control-Allow-Origin: *` |
| Cloudflare Pages | Not measured; ship the same `_headers` | [25 MiB per file, 20,000 files](https://developers.cloudflare.com/pages/platform/limits/): some 5,000 pieces |
| `raw.githubusercontent.com` | Yes, `*` | Works, but it is for viewing code, not for serving: warn |
| jsDelivr over GitHub | Yes, `*` | [150 MB per package, 20 MB per file](https://github.com/jsdelivr/jsdelivr): scores without audio |
| GitHub release files | **No** header | Unusable |

- **A custom domain breaks the old address.** A `github.io` site with its own domain answered with a 301 to `http://` and no CORS header. The maintainer must announce the new address; `id` makes that harmless.
- 100 GB a month is some 50,000 pieces of 2 MB, but only about 185 people downloading all our 540 MB. Refreshing daily and by `revision` matters.

## 9. Ours becomes the first repository

Our files hardly move. Our `index.json` gets a `repository.json` next to it with the reserved id `backingtrainer`, and the app treats it as a `Repo` that cannot be removed and whose ids carry no prefix. A small adapter reads the present Spanish index until `build.py` writes the neutral one.

**Splitting when 1 GB is not enough.** 1 GB is per site, so a second repository of ours gives another. Ids must not change, so ours alone may say where pieces live: `"parts": [{ "url": "https://…/bt-content-2/", "ids": ["…"] }]`. For this, `content.ts` separates now two things that today are one: the *address* a file is fetched from and the *key* it is cached under. The key stays as it is today, so moving a piece makes nobody download it again. It does not shrink the history of the present repository.

## 10. The maintainer's tool

- **Template repository** `backingtrainer-repository`: an example piece of our own, `repository.json` to fill in, a page with name, licence, QR and short form, `_headers`, and a GitHub Action that validates and publishes. "Use this template", turn on Pages, done.
- **`tools/bt/repo.py`**, `python -m bt.repo init | build | check [folder or address]`. `init` draws the id. `build` turns score + optional mp3 + a short `piece.toml` into `piece.json`, `index.json`, sizes and `rev`, using `check.load`, `level.py` and `score.py`. `check` runs every limit of section 6, and with an address also CORS, redirects and sizes on the real host.
- `check.py` has to be told what it is judging: today its folder is fixed (`OUT`), it demands `texts/en.txt`, and its range (B3 to D7) is a flute's. Those become arguments. **Errors** are what breaks the app or lacks a licence. Our taste in notation is a **warning** for others: it is their repository.
- One JSON Schema per file, shared by the tool and by the tests of `guard.ts`, so that the two cannot drift apart.
- It must install light: no numpy, no sfizz. The mp3 is only measured, not made.
- **Documentation:** one page in English and Spanish: what it is, ten steps to publish, the format, what is refused and why, rights in plain words, how to ask to be suggested, how to move or close down (`moved`, `withdrawn`).

## 11. Steps

**1. A repository by its address** (smallest useful one)
- 1a, on its own and at once: `inputFrom`, `score/clean.ts`, the worker's time limit. `Import.vue` benefits today.
- 1b: `core/repos.ts`, `core/guard.ts`; `content.ts` with a source per card, address and key apart, and `tidy` and `stored` per bucket; `state.ts` merges the lists; a "Repertorios" section in `Settings.vue` (add, on, off, remove); the source on `Piece.vue`; `kindOf`; hidden in the children's mode; the policy in `vite.config.ts`; texts in `en.ts`.
- Try it with a small real repository of ours on another account or host, made by hand.

**2. Others can make one.** `tools/bt/repo.py`, `check.py` with arguments, JSON Schemas, template, documentation, `work`/`movement` in `works.ts`, `guide.mp3`, names of new instruments in `instruments.ts`.

**3. The directory.** `directory.json`, switches, `blocked`, `#repo=` links and QR, "Report a problem", the children's switch, the `source` facet. Not before section 7 is confirmed.

**4. Comfort.** Limit and megabytes per repository, "Download all" per repository, `moved`, grey rows in `Progress.vue`, repositories in the backup.

**5. Ours in the neutral format, and split.** `build.py`, `publish.py`, `parts`, adapter removed. Only when the 1 GB is near (540 MB today) or the change of language reaches the index.

### Tests
- `tests/guard.test.ts`: each field missing, of another type, huge, `NaN`, `__proto__` as id, `../` as id, `url()` as colour, unordered `map`; a bad piece does not take the others with it.
- `tests/repos.test.ts`: addresses (`user/name`, `http:`, with password, private, `javascript:`), equal piece ids in two repositories, a repeated repository `id`, `tidy` leaves alone a repository that is off or down.
- `tests/clean.test.ts`: the attacks measured above, and our whole catalogue comes out unchanged.
- `app_e2e.py`, scenario `repos`, with a second server on another port: add, play, offline, off, remove and progress still there; without CORS; slow; broken; larger than it says; a disguised MEI score that must not run; a request log that shows no `Referer` and nothing sent when off. `private` must still pass with a repository added.
- `tools/tests/repo_test.py`: `init`, `build` and `check` on the template; one bad example per error.

## 12. Risks

- **Our name on other people's quality.** Source on every piece, a short directory, errors and warnings in the validator. The greatest risk, and no code removes it.
- **Work for one person**: reviews and notices. If that cannot be sustained, stop at step 2: add by address, no directory.
- **A public format is a promise.** Do not announce it until two repositories that are not ours have used it.
- **Large libraries.** `pieces`, `works` and the filters are recomputed whole; 296 pieces today. Measure with 5,000 before step 3.
- **Other instruments** need more than pieces: guide sound, ranges, and an ear measured only with flute. Turn the microphone off for instruments we have not measured.
- **The code is moving** (format and source language). Start step 1b when that has settled; 1a can go now.

## 13. Rejected

- **Signed indexes**: they protect programs; here `https` and validation are enough, and keys get lost.
- **The address as identity**: moving house would lose everybody's progress.
- **Names as identity** (`clarinet-corner`): they clash and invite squatting.
- **A proxy of ours to avoid CORS**: a server, a cost, and we would be serving other people's files.
- **Copying other repositories into ours**: we would answer for them, and 1 GB runs out.
- **A git submodule or a pull request per piece**: everything ends in our repository again.
- **OPDS or RSS as the format**: nothing in them for time maps, levels or keys, and XML to parse.
- **Reading through the GitHub API**: rate limits, one host only.
- **Pictures, themes or effects from repositories**: more to sanitise, for little. Covers are drawn from the music.
- **DOMPurify**: good, but made for HTML; Verovio's 13 elements fit in a short allowlist we can test against the whole catalogue.
- **A scanner in the app**: the phone's camera already reads the code.
- **Hiding duplicates between repositories**: two editions of a piece are two pieces; the source tells them apart.
