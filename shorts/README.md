# Weekly Shorts template

This folder holds the template for the Crab4u weekly AI Shorts: vertical 1080×1920 videos with animated text and original background music, in the same style as the HumaniseA videos.

Each video is described in a JSON file. The scene types (hook, point, compare, steps, stat, cta, end) are listed at the top of `engine.py`, and `example.json` shows them all in use.

```
pip install cairocffi
python3 engine.py example.json preview previews/   # one still per scene, plus contact.png
python3 engine.py example.json render out.mp4      # full video with music
```

You'll need ffmpeg and the Inter and Inter Display fonts.
