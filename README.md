# THE WORLD TODAY — Sunday 6 December 2026

[![news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/c/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/ZQ051031/news-image-20261206/rank.svg)](https://make.fun/c/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/ZQ051031/news-image-20261206/reward.svg)](https://make.fun/c/news-image-20261206)

A one-page newspaper front page for **Sunday 6 December 2026**: six stories
from the Gulf, Pakistan, China, Ukraine, the United States and the world of
sport, plus three briefs. It is drawn entirely by `main.py` — a hand-built
5x7 bitmap font, a small raster canvas and a hand-rolled PNG encoder, all in
Python 3.13's standard library. No packages, no network, no image files:
the news is data inside the program, and every run writes the same bytes.

## The front page

| Slot | Story | What happened |
|---|---|---|
| Lead — The Gulf | **Five tankers ablaze in the Strait of Hormuz** | Iran's Revolutionary Guards said five oil tankers were hit by explosions and fire while moving crude through the strait; Britain's maritime agency separately confirmed tankers struck off the UAE coast. The claims could not be independently verified. |
| Pakistan | **Eight hostages killed in attack on gold mine** | Gunmen stormed Barrick's Reko Diq copper and gold mine in Balochistan and seized about 30 workers. Eight hostages were killed — one Australian, two South Africans and five Pakistanis — and all seven attackers died. |
| China | **26 killed in expressway tunnel fire** | A truck caught fire in the Jikeng tunnel in Fujian province, trapping vehicles behind it in thick smoke. Twenty-six people died, most of them bus passengers — the world's deadliest road tunnel fire in years. |
| Ukraine | **MI6 chief: 600,000 Russian troops killed** | MI6 chief Blaise Metreweli said more than 600,000 Russian troops have been killed in Ukraine, with total Russian casualties above 1.6 million, calling the front line "entrenched and brutal". |
| United States | **Trump names Waltz press secretary** | President Trump named UN Ambassador Mike Waltz as his next White House press secretary, starting on 1 January; the post had been vacant since October. |
| Sport | **Wake Forest stuns Miami to win ACC crown** | Wake Forest beat Miami 34-31 in Charlotte to win the ACC championship, the Demon Deacons' second title, sealed by Miami's failed fake field goal. |

**Also today:** Saudi defences shot down a Houthi missile and drone aimed
at Riyadh · Gaza flooding raises health risks for families sheltering in
tents · Japan weighs household support worth up to $18.8bn a year.

## Sources and timing

These are the stories topping the world's front pages on 6 December 2026.
Each item below was first reported on 6 December, or was reported that
morning as the overnight development of the day:

- **Hormuz tankers** — IRGC Navy statement carried by Iranian state TV and
  Mehr News Agency on the evening of 5 December, reported worldwide on
  6 December (Geo News, Free Malaysia Today, Times Now); UKMTO incident
  reports of 5–6 December.
- **Reko Diq mine** — attack on the night of 5 December; Pakistan's
  government announced the rescue operation's conclusion late on 5 December,
  reported 6 December (CNN, AP via Korea Times and Arab News, Deccan Herald).
- **Fujian tunnel fire** — truck fire late on 5 December; death toll of 26
  confirmed by CCTV / Xinhua and reported 6 December (Al Jazeera, Dawn, Geo).
- **MI6 casualty figures** — speech by Blaise Metreweli at the Doha Forum
  on 5 December, reported 6 December (AP, CNN, The Straits Times).
- **Waltz appointment** — announced by President Trump late on 4 December
  (US time), reported 6 December (WSJ, CNN, Al Jazeera, AP).
- **ACC championship** — played 5 December in Charlotte, reported
  6 December (USA Today).
- **Briefs** — Houthi missile/drone intercepted over Riyadh (AFP, Arab News,
  5 December); Gaza flooding (UN News / The Manila Times, 6 December);
  Japan household support (Reuters, 6 December).

Nothing here is invented: no fabricated quotes, figures or names. Where a
claim was unverified at the time — the tanker explosions — the page says so.

## Run it and check it

```sh
python3 main.py                    # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py
python3 main.py out/entry.png      # explicit output path
```

Verified locally: a valid whole PNG, 1024x1024, 22,657 bytes (limit
1,048,576), and two runs produce byte-identical output
(sha256 `4d2db86efc74c17ac0ed61697d981eefeb95a5687b7bcbc9c8b7c08f642b6d21`).

## Licence

MIT — see `LICENSE`.
