# Phone layout

Every site the skill writes has a phone layout. Recruiters and players open these links on a phone first, often for a few seconds, so the phone view is designed, not just squeezed. The desktop layout stays as it is: phone rules live only inside `@media (max-width: 720px)` (or the site's own phone breakpoint), and a desktop screenshot before and after must be identical.

There are two phone layouts. **The default is continuous scroll.** The topic pager is an option, used only when the owner asks for it.

## Default: continuous scroll with section chips

The page scrolls top to bottom as usual. What changes on a phone:

- **Sticky section chips.** A row of short links to the page's sections sticks under the header, scrolls sideways when it does not fit, and highlights the section being read. Use the page's existing contents list (`ul.toc` or any element with `data-section-nav`), or put `data-build-section-nav` on `<main>` and the chips are built from the `h2` headings. A heading's `data-short` gives its chip a shorter label (for example `data-short="Interfaces"`).
- **Swipe rows.** Card grids that would become a very long column turn into a sideways row with scroll snap: put `data-swipe` on the grid and style it as a row in the phone block. A "2 / 5" counter follows the swipe.
- **Wide tables** keep their columns and scroll sideways inside `.table-scroll` (or `.tw`), with a fade on the side that still has content.
- **Readable and tappable.** Text no smaller than 12px, every link and control at least 44px tall, no horizontal page scroll at 320, 375, 390 and 430px.
- **Safe areas.** `viewport-fit=cover` in the viewport meta, `env(safe-area-inset-*)` on anything fixed or sticky, and `prefers-reduced-motion` respected.

Copy [`../assets/phone.js`](../assets/phone.js) into the site folder and load it with `<script src="phone.js" defer></script>` on every page. It has no dependencies and does nothing on a page without the hooks above. The CSS stays in the site's own `style.css`, in its own look.

## Option: topic pager (only when the owner asks)

With the pager, a phone shows one topic at a time instead of the whole page. A topic is a `<section id>` that is a direct child of `<main>`. The reader moves between topics by swiping left or right, tapping a chip, or using the Previous / Next cards at the end of each topic. A topic longer than one screen scrolls normally inside its page. The sticky head shows "3 / 10 · Topic" and a reading-progress line. A topic with `h3` subheadings gets a row of links to them. Each topic remembers where the reader left it. Back steps through the topics, and links such as `#roster` open the right topic. On wider screens, or without JavaScript, the page is the normal continuous page.

**Do not use it by default, and do not suggest it unprompted.** It was prototyped on the Cluck Wars Mechanics page in November 2026. The owner tried it on a phone and kept continuous scroll ("not bad, but it was better the other way"). Offer it only when the owner asks for paged topics, swipe between topics, or something similar. Then ask which pages should get it; it suits long reference pages with many separate topics, not a landing page.

To add it to a page:

1. The page needs at least three `<section id>` elements as direct children of `<main>`, and a chip row (`ul.toc` or `[data-section-nav]`) that links to them. A swipe that starts on a sideways-scrolling element (a table, the chip row) or on a form control is ignored, so tables and filters keep working.
2. Copy [`../assets/phone.js`](../assets/phone.js) and [`../assets/topics.js`](../assets/topics.js) into the site folder and load both, `topics.js` after `phone.js`:
   ```html
   <script src="phone.js" defer></script>
   <script src="topics.js" defer></script>
   ```
   While the pager is on, `phone.js` leaves the chips to it.
3. Append [`../assets/topics.css`](../assets/topics.css) to the site's `style.css` and set the `--topic-*` variables in `:root` to the site's own colours (bar background, rule, text, dim, mute, accent, card background).
4. Show the owner the pager before it goes live: either a preview of the page on a phone, or a published copy they can open on their phone. Ship it only on a yes.

Test it at 390 × 844 with touch enabled: only one topic is visible on load; a chip tap opens its topic and updates the hash; a swipe of more than a third of the screen changes topic and a swipe back restores the scroll position; a swipe that starts on a wide table does not change topic; the Next card and the browser's Back button work; a deep link such as `page.html#topic` opens that topic; there are no console errors; and the desktop page is pixel-identical to before.

## Check (both layouts)

Part of every `check`: serve the site folder and look at each page at 320, 375, 390 and 430px and at 1280px. No horizontal overflow, nothing below 12px, every target at least 44px, the chips highlight the right section, and the desktop screenshot unchanged from before the phone work.
