# Learnatica video kit

Makes narrated 1080p explainer videos in the Learnatica YouTube channel style. Video 1 (ShopAssist intro) is included as the working example.

- `script.json`: one entry per shot: section, spoken text, picture source, extra pause in seconds
- `shots.js`: the picture for each shot number. `eng.js` has the building blocks (chat window, system diagram, robot host, cards, level cards)
- `page.html`: colours, fonts, logo and backgrounds
- `scripts/`: voice, timing and captions, stills, rendering, speech check

Animations are cued to words: `a="pop ~refund"` appears as the word "refund" is spoken; `a="up .3"` appears 0.3 seconds into the shot.
