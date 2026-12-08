# Unslop review

Signs list: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (references/signs.md). Screens looked at as images: desktop-home and tablet-text-200 from the passing run, phone-text-250 from the run before it (3 of 3 allowed).

## Audit, by group

- Surfaces and color: no gradients, glows, blobs or glass. One accent (#2d9a4a) used for two things only, our interval and the selected setting. The control and the paper's tick are neutral ink. No sign found.
- Type: headings at weight 400, sentence case, no tracked uppercase labels, figures in Menlo with tabular numbers, no italic emphasis. No sign found.
- Icons: none used. No sign found.
- Spacing: 4px steps throughout. Found one problem: the left card on desktop is shorter than the right card and leaves empty space at its foot. Left as is, because stretching the copy to fill it would add words with no content.
- Copy: no greetings, exclamation marks or hype words. Numbers carry their denominators. No sign found.
- Components: one chart, one series in the accent, neutral grid. Equal cards appear only in the compare view, where equal width is the point. No sign found.
- Landing and hero: the first screen is a question and two cards, one primary action as a text link. No badge, no stacked buttons. No sign found.
- Motion: one user-started, finite walk-through; no hover scaling (a 0.98 press scale only). No sign found.
- Template look: the palette is tinted toward a warm card stock, and the type is Marion and Seravek, not Inter on grey. No sign found.

## Fixed after looking at the screenshots

- The window ruler drew at a fixed 720px and filled only half of its desktop card. It now scales to the card width (up to 64rem) and keeps a 720px minimum inside its scroll region.
- Automatic hyphenation split words such as "positive" and "below" at line ends in the cards and footer. Paragraphs, list items and values now use manual hyphenation.
- Earlier in the same stage, the first QA run found body text squeezed into narrow columns at 250% text on a phone, because page and card padding was set in rem and grew with the text. Padding is now 16px on phones and 24px from 48rem up.

## Left open

- Chart labels are set in px inside the SVG, so they do not grow with enlarged text; at 200% they read small next to the body. The same values are written out in the paragraph under the chart, which does grow.
- At 200% text on a tablet the compare select cuts off the end of long setting names. The full name shows in the card below it.
