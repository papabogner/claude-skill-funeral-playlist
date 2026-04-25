# funeral-playlist

A Claude Code skill for creating funeral, memorial, and celebration-of-life playlists.

This is one of the hardest playlists anyone has to make. The skill guides you through a short, gentle interview about the person — what they loved, what they wouldn't have wanted, the cultural and emotional shape of the day — then builds a three-section Spotify playlist: **Arrival → Ceremony → After**.

One URL to hand to whoever is running the audio. Or three separate playlists if the venue uses different systems.

## Why this exists

Most funeral playlists are made under impossible circumstances: grief, time pressure, no idea where to start. The defaults available — generic "Sad Songs" auto-mixes, algorithmic recommendations from streaming services — feel exactly wrong. They don't sound like the person who died.

This skill replaces the default with: a conversation. Claude asks who they were. You tell it. It builds music that actually fits.

## How it works

1. Claude conducts a short interview (the person, their music, do-not-play list, religious context, the three moments, must-include tracks)
2. Claude synthesizes your answers into three "vibe" descriptors, one per section
3. The Python script queries Spotify's recommendation engine with those vibes plus your explicit must-includes
4. Output: one or three private Spotify playlists, structured by section

## Install

```bash
git clone https://github.com/papabogner/claude-skill-spotify-playlist ~/.claude/skills/spotify-playlist
git clone https://github.com/papabogner/claude-skill-funeral-playlist ~/.claude/skills/funeral-playlist
bash ~/.claude/skills/spotify-playlist/setup.sh
```

This skill reuses the credentials and OAuth token from the `spotify-playlist` skill — no separate setup. If you don't have it installed, follow the install above.

## Usage

In Claude Code:

> "I need a funeral playlist for my grandmother."

> "Help me put together music for [name]'s memorial service."

> "Trauerfeier playlist — meine Tante."

Claude will ask the questions, listen to the answers, and build the playlist. After generation, you can ask for swaps, additions, or removals — first draft is a starting point, not a final.

## Privacy

Everything stays on your machine and your Spotify account. No data leaves your laptop except direct Spotify API calls.

## License

MIT
