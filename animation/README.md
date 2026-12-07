# The film: "Beyond the Model" in two minutes

A 2-minute animation that tells the whole project as one story: space rebuilt from entanglement, the search
for a material that bends like gravity, why it could not last, the rule that real gravity has, and the
honest ending (our best result was already implied by a 2018 paper).

- `out/beyond-the-model_16x9.mp4`: 1920 x 1080, 30 frames per second, for YouTube.
- `out/beyond-the-model_9x16.mp4`: 1080 x 1920, the same film laid out for phones (Shorts, Reels, TikTok).
- `index.html`: the same film as a live web page (open it in a browser; it plays at any window shape and has
  a sound on/off button).

The two files in `out/` are about 53 MB each. `make_video.sh` also writes `*_master.mp4` files of about
113 MB at higher quality; those are the ones to upload to YouTube, but they are too large to store on GitHub.

No voice. Captions carry the story. The sound is a simple synthesised ambient bed (`make_sound.py`); the AI
that wrote it cannot hear it, so treat it as a placeholder. To use your own music, encode without
`out/soundtrack.wav` or mute the track. Scene changes fall on these times (seconds): 7, 29, 43, 69, 80, 103, 111.

## What is real and what is illustration

Every scene carries a small label saying which experiment it shows. In detail:

| Time | Scene | What drives the picture |
|---|---|---|
| 0:00 | Dust | 4,096 points; the flickering threads are real entangled neighbour pairs |
| 0:07 | Space appears | Real. The EXP-001 method re-run on a 64 x 64 sheet (`build_data.py`): shuffled pieces, the blind neighbour graph (all 8,064 links found, none wrong), and the map redrawn from it. The squashed sides are the method's real error (about 2.8 lattice spacings on average). Colour is the true position, used only for display. |
| 0:29 | Weight | Shape of the dent: the measured EXP-002 response. The orange shape is the 1/distance law for comparison. Both are pinned to the same depth at 2.5 steps from the weight, where the experiment's comparison starts; the depth scale is exaggerated. "3x" and "2,000x" are the measured numbers. |
| 0:43 | The search | Real. 3,000 tiles = the 3,000 random materials of EXP-005; yellow = the 75 that were re-checked; none passed. |
| 0:54 | Touching point | The energy surface E = +/- k^n is drawn exactly (in 2 of 3 dimensions). The gauge shows measured exponents for n = 1, 3, 5 (0.02, 0.42, 2.11; gravity needs 2). The marker glides between them; numbers appear only at measured values. |
| 1:09 | Too perfect | 1.37 is the measured long-range exponent with an imperfection of 1 part in 10,000. The fading rings, the screening and the clumping are illustrations of results stated in EXPERIMENTS.md. |
| 1:20 | The wall | Real. The 1,350 tiles are the actual closed surface of EXP-007b, removed in the experiment's order. Every number shown (1.000, 0.296, ... 0.0061 bit) is a measured value; the wall only ever shows hole sizes that were measured. |
| 1:43 | Checking | Park, Min, Hwang & Das Sarma, Phys. Rev. B 98, 064425 (2018). Their formula covers our order-5 result by substitution. |
| 1:51 | Score | 20 pre-registered predictions: 11 held, 6 partly, 3 failed. |

## Rebuild

```
python animation/build_data.py                                   # real data -> animation/data.js  (~20 s)
python animation/make_sound.py                                   # ambient sound bed               (~2 min)
animation/make_video.sh 1920 1080 beyond-the-model_16x9          # record + encode                 (~7 min)
animation/make_video.sh 1080 1920 beyond-the-model_9x16
```

Needs Python (numpy, scipy), Node with Playwright (Chromium), and ffmpeg. The film is a pure function of time
(`window.FILM.renderAt(t)` in `film.js`), so recordings are repeatable frame for frame.

Fonts: Newsreader and JetBrains Mono, both under the SIL Open Font License (see `fonts/`).
