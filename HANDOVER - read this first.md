# Free Fire Keys: hand-over notes for the new phone

**Aim panning is locked (16 December 2026).** It lives alone in `keymapper/aimpanning.py`. Never change it for another problem. After any change to the app run `python "analysis scripts/check_aimpanning.py"`; it must say "aim panning ok". The numbers in that file are newer than the ones below.

**Update, 16 December 2026, new phone (2408 px wide):** button positions fit. About 350 degrees per screen width in normal movement. The first 58 px of each look finger are swallowed (`DEAD_ZONE` is now 0.021). Still open: the first big step after a restart loses 35-45%, and about 60% is lost while Fire is held. Debug play tries two start styles for each; compare them by the name in square brackets in `log.txt`.

## What is saved here
- `keymapper/` - the app as it was at the end of testing, including the layout (`layouts/free-fire.json`) and the settings.
- `Test logs/` - every recorded play session: `log.txt` (presses, camera finger, mouse), `movement.csv` (each touch and mouse step with its exact time), `video.srt` (keys as subtitles). The videos were deleted on request.
- `analysis scripts/` - the scripts that measured everything (camera turn from the minimap, replay of real movement through the app, hold/tap timing).
- `Phone Screen.bat`, `Free Fire Keys.bat` - the launchers. `Problem list.md` - every problem and what changed.

## Measured on the OnePlus Nord 6 (2772 x 1272, 60 Hz game)
- The game swallows the first ~50 px of every new camera touch (38-60 px measured). The app adds 40 back.
- Clean turn: about 175-235 degrees per full screen width of finger travel, and it drops about 15-25% for very fast finger moves.
- While a finger is held on the right side (Fire), the game's own aim assist holds the crosshair on an enemy in about half the moments. That is the game, not the app.
- Phone heat reached severe (38 C) in long sessions. Heat causes lag the app cannot fix.

## For the new phone - do these in order
1. Copy the whole folder back, or run from here. Check `Phone Screen.bat` still points at the right scrcpy.
2. Turn the phone sideways, open Free Fire Training, run the app (F1 = play).
3. Re-measure the dead zone: `analysis scripts/` has `m8.py` (touch-length test) and `m5.py` (camera response). Set `Mapper.DEAD_ZONE` in `keymapper/touch.py` to the new number.
4. Re-check the look area: `AIM_AREA` in `keymapper/touch.py` must stay right of the game's joystick (x 0.52 on the 2772-wide screen, which is about 1440 px).
5. Check the buttons still line up: press F8 and compare the picture with the game.

## Untested ideas for the new phone (in order of value)
1. ~~A real mouse through scrcpy (UHID)~~ Tested on 16 December 2026 on the new phone (vivo I2404): the camera does not move. Dropped.
2. **Higher in-game sensitivity + lower app speed.** Each lift costs about 50 px. Doubling the game's sensitivity halves the finger travel needed for a turn, so fewer lifts; the app's Camera X/Y then go down by the same factor.
3. **Overlapping relay (hand-over).** A second look finger lands while the first is still moving. Not built: the first test was not clearly better, so it needs measuring with `m8.py` first.
