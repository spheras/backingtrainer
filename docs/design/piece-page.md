# The page of a piece

**Why.** Each feature left its line on this page, and one had to go down three screens to find out how long a work was. What is known at a glance goes first, what one comes to do goes next, and what is read calmly waits in its own part.

**What there is, from top to bottom**

1. The cover, with *back*, *print* and *favourite*.
2. Title and composer, and under them **what the work is like** (`ui/Facts.vue`): an icon and one or two words each, always in this order and only those that it has: level, length, speed, key, played round and round, who plays with it, adaptation, versions. Touching one opens one sentence that says it whole. The golden one leads to another page. A new thing to say about a work is a line there, and not another paragraph in the page. What the card already knows appears at once, so that nothing moves when the rest is read.
3. *Play*, alone in its row; *just listen* and *a sample*, smaller, under it.
4. **Warnings**, always in sight, never inside a tab: the instrument does not reach it, it has notes that have not been taught, the reading it asks for.
5. Three parts: **Practise** (the class, the bars that are repeated most, rhythm and notes, for a mark, games), **The work** (the text about it, where to read and hear more, what it asks for, rights and library) and **How you are doing** (mark, speed, time).

The mode for children has none of this: its stars and its three big buttons. A work in several movements has its own page (`screens/Work.vue`).

**Tests**: `versions` goes through every icon and the three parts on a phone; `rounds`, `further`, `paper`, `offline` and `libraries` look for what is theirs.
