# UI spec: team size and the Disruption Index, read at two citation windows

## Audience and job

A reader who knows citation metrics, most likely the paper's authors or their students. In under a minute they should see the question, what the paper reported, what our paired-cohort test found, and that the test cannot resolve an effect the size the paper reports. The one job on the page: pick a measured setting, read its evidence, compare it with a second setting, and save the comparison as a file a checker can verify.

## Research object and visual direction

The object is a citation window: a span of years after a paper appears during which later papers are counted as citers. The Disruption Index sorts those citers into three kinds (cite only the focal paper, cite it and its references, cite only its references), and the paper's claim is about how the team-size slope moves as that window gets longer. The page is built like a library index card filed against a time ruler: a warm card surface, ruled hairlines, and one ruler that marks the 1-year and 7-year windows. Character: patient, exact, a little archival. No gradients, no glows, no badges.

## Type pairing

Marion headings at weight 400 (fallback Georgia), Seravek text (fallback Avenir Next, then system sans), Menlo for figures with tabular numbers. Sentence case everywhere, no tracked uppercase labels, no italics for emphasis.

## Palette and contrast

Light: paper #f4f2ec, card #fbfaf6, ink #23261f, muted ink #545a50, hairline #c9c6bb, accent #2d9a4a (marks only, 3.2:1 on paper), accent text #1d6a33 (5.9:1 on paper). Dark: paper #191c1a, card #222623, ink #e9e7df, muted ink #b4b8ad, hairline #4a4f47, accent #2d9a4a (4.8:1 on paper, 4.3:1 on card), accent text #7fcf92. Neutral ink marks the paper's reference value and the control; the accent marks only our observed interval and the selected case. Every pair is declared in palette.json and checked by `prt contrast`.

## Spacing

4px base: 4, 8, 12, 16, 24, 32, 48. Card padding 24, gaps between sections 48, inside groups 8 to 12.

## Layout archetype

Index-card split. First screen: the question and the paper's reported pattern on the left card, our paired-cohort finding with its denominator, the control and one saved example on the right card, with one action (open the case comparer). Below: the application, then the one chart, then disclosures for the paper's method, our reproduction, the extension, methods and limits, evidence, sources and licenses. Under 60rem wide the cards stack into one column.

## Signature visualisation

The window ruler: one horizontal scale for the change in the team-size slope (7-year minus 1-year), with the equivalence margin drawn as a pale band, our 95% interval as the accent bar, the permuted-team-size control as a neutral bar (mean plus or minus one SD), and the paper's reported change as a neutral tick. This is the one measured chart. It sits in a named scroll region so it never widens the page.

## Control states

Case buttons: 44px tall, hairline border at rest, accent left rule and `aria-pressed="true"` when selected, 3px focus ring in ink. Compare select: native `<select>`. Export button: solid ink on paper. Loading: status line with `aria-busy="true"`. Error: plain sentence and a Retry button.

## Motion

One optional, user-started walk through the six cases (one step per 1.2 s, six steps, then it stops). Pause and reset buttons. Pauses when the tab is hidden. Under reduced motion the Play button is hidden and the last step is shown at once. No other animation.

## Copy tone

Plain and specific, numbers with their denominators, each claim under a heading that names its own setting. The paired-cohort result is never placed under the paper's heading, and the cross-cohort baseline sits under its own heading. Every number on the page comes from claims.json. No model-generated or scraped text is shown (no titles, abstracts or author names), so nothing needed redaction.

## References used

1. The SNAP cit-HepTh dataset page: the plain table look of a dataset record informed the label and value lists in each case card.
2. The paper's Fig. 1 (arXiv 2502.00219v2): its coefficient-per-window layout informed showing the change as a signed value on one horizontal axis around zero.
3. Library catalogue cards: the warm card surface, ruled hairlines and the single filing rule informed the surface and the selected-case left rule.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): informed dropping uppercase labels, glows and multi-shade accents; one accent used for one meaning.
5. Forest-plot conventions from meta-analysis figures: informed drawing intervals as bars with a zero line and a shaded equivalence band.
