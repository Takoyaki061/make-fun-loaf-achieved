# Loaf Achieved — build notes

Judge criteria (from RULES.txt): on-subject first, then character charm,
comedic timing, visual clarity, warm film-quality craft. Gate: PNG/JPEG,
1024x1024, at most 1 MiB, written by main.py to /output/entry.png.

DeepSeek (ds.py) was called three times for candidate generation/critique
and returned HTTP 403 Forbidden each time, so candidates below were
generated and critique-picked locally against the judge criteria.

## Candidates (image compositions)
1. **Overhead hoist (CHOSEN)** — tiny robot centre-frame, both arms in a V
   hoisting a tilted board; huge lopsided loaf sagging/dripping off the low
   right edge; one wide hopeful eye, one squinting proud eye; flour cap,
   dusted apron, tipped flour sack, warm arched-window kitchen. Face and
   loaf are one focal pair; joke reads at thumbnail size.
2. Counter presentation — robot beside loaf on a counter, gesturing.
   Clearer kitchen, but the "hoist" pride and strain vanish; weaker comedy.
3. Close-up face with loaf entering from top corner. Maximum charm, but the
   loaf (half the brief) is cropped and the slide-off joke is lost.
4. Wide kitchen chaos — robot small amid spilled ingredients, cat, oven
   smoke. Funny clutter, but focal point dissolves; clarity criterion fails.

Critique-pick: #1 wins charm (face large, squint + cheeks + heart badge),
comedy (sag + dough drip + falling crumbs + motion ticks + flour defeat),
and clarity (single centred silhouette against a pale arch).

## Revision after first render
First render had the board/loaf covering the top of the face. Revised in a
separate edit: board and loaf lifted clear of the face, loaf made taller
with a bottom-crust shade arc, steam changed from thick horseshoe arcs to
thin S-curls, arms/hands re-aimed at the raised board.

Stdlib only (no PIL in the grader image): analytic ellipse/polygon/capsule
rasteriser + zlib PNG encoder, deterministic seeded flour speckles.
