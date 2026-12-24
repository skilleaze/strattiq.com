# Daily voiced motion-graphics explainer (approved style, 23 Dec 2026)

Voice: Muneez's cloned voice, free (Chatterbox). Picture: animated motion graphics only, no sliding photos.
Brand: INK #0F1416, TEAL #2EC4B6, LIGHT #F2F5F5, Archivo + Orbitron, square corners, grid background, STRATTIQ logo top left, "AI BRIEF" top right.

## Pipeline
1. Script: 10 to 13 short conversational lines, about 40 s, spoken TO a Dubai business owner ("If you run a business in Dubai..."):
   hook, then each news item = what happened + what it means for your business, then "At STRATTIQ, we help Dubai businesses put AI to work.",
   then "Comment <KEYWORD>, and I will send you the full breakdown, for free." No dashes in on-screen text.
2. Voice: `python voice.py script.json ref.wav out/` in the chatterbox venv, then `python3 voice.py --words out/` (faster-whisper).
   Check the transcript against the script; re-generate a line with another seed if a word is wrong.
3. Plan: motion.json = {"starts":[scene start per scene, from starts.json minus 0.15], "words": words.json, "scenes":[...]}.
4. Render: `ONLY=2,8,15 python3 motion.py motion.json voice.wav out/` for stills, check them, then full render without ONLY.

## Scene types in motion.py (B registry)
hook (big number + kinetic words + skyline line drawing), code (typing window + growing bars on spoken words),
equal (two cards + equals pop + line chart), tokens (docs fly into ring + counter), cost (doc scan + price counter + check chips),
phone (chat mockup + cards on words), clock (24/7 dial + message chips + question), network (logo hub + nodes + pulses),
comment (keyword typed into comment box + PDF DM),
cursorhook (desktop windows + cursor clicking the hook), inbox (emails get DONE chips + price counter), desktop (cursor moves leads Mail to CRM, sheet fills),
timer (stopwatch + before/after bars), checklist (tasks tick off), alert (agents drift from task box + PAUSED stamp), shields (rules, limits, review cards).

## Variety rule: every day must look different
- Pick scenes that fit the day's news; do not reuse the same sequence as any of the last 3 days (log.json "scene_types").
- At least 2 scene types each day that were not used the day before.
- Add at least ONE new scene type to motion.py every day (examples: bar race, world/Dubai map with pins, timeline, before/after split,
  terminal, browser page building itself, stacked cards shuffle, pie/donut, kinetic quote, leaderboard, app grid, invoice/receipt,
  email inbox, calendar week, stock-style ticker, 3D-ish rotating cube of logos drawn in CSS, progress checklist).
  Push the new builder back into kit/motion.py so the library grows.
- Vary the opening hook style and the accent motion (wipe direction, zoom punch, slide) day to day.
