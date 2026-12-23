Learnatica logo opener: 4.0 s, 1920x1080, 30 fps, stereo 48 kHz. Built from `logo.png`.

- `opener.html`: the animation (timings in `T`)
- `python3 render.py video silent.mp4`: renders the picture
- `python3 sound.py sound.wav`: makes the sound (synthesised, no samples)
- `ffmpeg -i silent.mp4 -i sound.wav -c:v copy -c:a aac -b:a 256k -t 4 -movflags +faststart ../learnatica-logo-opener.mp4`

Needs Chrome, ffmpeg, and Python with playwright, numpy, scipy, pillow.
