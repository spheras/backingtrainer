# To know more about a work

On the page of a work: a page of Wikipedia to read about it, and a search in YouTube to hear others play it, on the instrument of the teacher. `core/further.ts`, `core/further.json`, `ui/Further.vue`.

- **The pages are written down one by one**, never looked for by their title. A work without a page takes the one of the opera, cycle or symphony it comes from, or of its dance, and then of its composer. The Spanish one is that of the same article, and it has to be looked at: the Spanish “Slide (danza)” is not the jig.
- To add some: ask the API of Wikipedia (`prop=extracts|langlinks`, twenty titles at a time) and read the first sentence of each answer. It needs no agents.
- **YouTube is only a search.** Videos go away, and nobody has listened to them for us. A few chosen by a person may come later.
- **A name may be of many works**: “Volkslied, Op. 7 No. 4” with “flute” found other people’s folk songs. Those are asked for by their first words (`searches` in `further.json`), and the concert songs without the instrument, saying that there they are sung.
- Everything opens outside: no player inside, no cookies nor advertisements. Children never see it, and there is a switch in Settings.

- **Their marks** (`assets/further`) are the ones that they give, neither drawn again nor in other colours, on white, and they only go to their sites. That is what the [policy of Wikimedia](https://foundation.wikimedia.org/wiki/Policy:Trademark_policy) and the [guidelines of YouTube](https://developers.google.com/youtube/terms/branding-guidelines) ask for; nothing may suggest that they stand behind the app.

State: built, for the whole catalogue of the app, and for most works of the teachers through their composers (`people`). The search is in English or in the language of the work, never by a title that we translated. Two searches in YouTube, with and without the instrument, gave the same: there is one. Left: a page of their own for the works of the teachers, which needs a field in the format of the libraries, and “listen to two versions and compare them” in the classes.
