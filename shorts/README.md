# AI in Life video templates

This folder holds the templates for the AI in Life videos (creator credit: Crab4u): animated text over original background music, in the same style as the HumaniseA videos.

- **Weekly Shorts:** vertical, 1080×1920. See `example.json`.
- **Monthly roundup:** horizontal, 1920×1080, with chapters and a thumbnail. Set `"format": "landscape"`, and see `example_monthly.json`.

Each video is described in a JSON file. The scene types are listed at the top of `engine.py` (Shorts) and `landscape.py` (monthly).

```
pip install cairocffi
python3 engine.py spec.json preview previews/      # one still per scene, plus contact.png
python3 engine.py spec.json render out.mp4         # full video with music; prints chapter times
python3 engine.py spec.json thumbnail thumb.png    # monthly only: 1280x720 thumbnail
```

To start a YouTube chapter at a scene, add `"chapter": "Name"` to it. You'll need ffmpeg and the Inter and Inter Display fonts.
