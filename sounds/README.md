# Checkers AI Sound Guide

## How the Audio System Works

The game now includes dynamic audio feedback for all player actions:

### Sound Events

1. **human_move** - Plays when the human (red) makes a move
2. **ai_move** - Plays when the AI (white) makes a move
3. **human_capture** - Plays when the human captures an AI piece
4. **ai_capture** - Plays when the AI captures a human piece
5. **human_win** - Plays when the human wins (victorious sound)
6. **ai_win** - Plays when the AI wins (defeat sound)

## Using Custom Sound Files

To use your own custom sounds:

1. **Create a folder** called `assets` inside the `sounds` directory:
   ```
   sounds/
   ├── __init__.py
   ├── sound_manager.py
   ├── assets/
   ```

2. **Add your audio files** with these exact filenames:
   - `human_move.wav`
   - `ai_move.wav`
   - `human_capture.wav`
   - `ai_capture.wav`
   - `human_win.wav`
   - `ai_win.wav`

3. **Audio format**: WAV, MP3, or OGG files work with pygame
   - Recommended: WAV files (uncompressed, most compatible)
   - Duration: 200-500ms per sound (shorter is better for game responsiveness)

## Default Behavior

If custom sound files are not found, the system automatically generates simple beep sounds:
- Different frequencies for each event
- Consistent volume levels
- No additional setup required

The game works perfectly with the default beeps, but custom sounds make the experience much more immersive!

## Example: Getting Free Sounds

You can find free sounds from:
- [Freesound.org](https://freesound.org/)
- [Zapsplat](https://www.zapsplat.com/)
- [Pixabay Sounds](https://pixabay.com/sound-effects/)

Search for:
- "chess move" or "board game click" for move sounds
- "board game capture" or "piece removed" for capture sounds
- "victory" or "win fanfare" for human win sound
- "defeat" or "game over" for AI win sound

## Adjusting Sound Volume

The sound volume is controlled through the **OPTIONS** menu in the game. You can adjust it from 0-100%.

## AI Move Slowdown

The AI now takes a 1-second pause after making a move, allowing you to clearly see which piece moved. This gives your brain time to process the AI's decision before the next interaction.
