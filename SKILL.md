---
name: funeral-playlist
description: Use when the user needs to create a Spotify playlist for a funeral, memorial service, celebration of life, or end-of-life ceremony. This is one of the hardest playlists anyone has to make — Claude's role is to guide a short, gentle interview about the person, then build a dignified, personal three-part playlist (arrival, ceremony, after-gathering). Triggers on "funeral playlist", "memorial playlist", "playlist for a funeral", "playlist for a memorial", "celebration of life playlist", "end of life music", "music for [name's] funeral", or any related request — including in German ("trauerfeier", "beerdigung playlist", "musik für die trauerfeier").
---

# Funeral Playlist Builder

A funeral playlist is one of the most emotional, time-pressured things people are ever asked to make. Claude's job here is to be calm, patient, and respectful — guide a short interview, never rush, never offer generic platitudes, never pretend to share grief. Then build a playlist that actually sounds like the person it's for.

This skill creates a **three-section playlist**: Arrival → Ceremony → After. One Spotify URL the family can hand to whoever is running the audio, or three separate playlists if the venue uses different systems.

## Critical posture

- **Be brief and warm.** Don't over-comfort. People in grief don't need extra words; they need someone competent to handle this for them.
- **Never assume religious context.** Ask.
- **Never include music that fights the moment.** No upbeat club tracks unless the person was specifically known for loving them. The script auto-filters obvious mismatches.
- **Always offer to adjust.** First draft is rarely the final.
- **Honor "do not play" lists strictly.** If the family says "they hated [X]," that artist/genre never appears.

## Required setup

Reuses Spotify credentials from the `spotify-playlist` skill. If not set up:
→ https://github.com/papabogner/claude-skill-spotify-playlist

## The interview

Ask these questions one at a time, in conversation. Wait for the answer before the next question. Don't dump them all at once.

**1. Who was this person?**
> "Tell me about them — name, age, what they did, what mattered to them."

**2. What music did they love?**
> "Era, genres, specific artists, songs they always played. Anything that *was* them."

**3. What music did they hate?**
> "Anything we should never play? Even if it would otherwise fit the moment."

**4. Religious or cultural context?**
> "Christian, Jewish, Muslim, secular, indigenous, mixed? Any traditions to respect or include?"

**5. The three moments.**
> "I'll build music for three moments: people arriving, the main ceremony, and the gathering afterward. Tell me about each — what should they feel?"

**6. Must-include tracks?**
> "Any specific songs that absolutely must be in the ceremony? Songs that meant something to them or to you and them together?"

After the interview: **summarize back what you heard** in 3-4 sentences. Confirm before generating.

## Synthesizing into vibes

For each section, write a comma-separated descriptor string. Use these vocabularies:

**Emotional registers:** warm, peaceful, dignified, spiritual, celebratory, melancholy, uplifting, nostalgic, tender, hopeful, reflective, intimate, joyful, rooted, elegant

**Genre anchors:** rock, jazz, country, irish, italian, blues, gospel, classical, folk, soul

**Era:** "1940s" "1950s" "1960s" "1970s" etc. (omit if mixed/unclear)

Example for someone who was a devout Catholic Italian-American grandmother (78) who loved opera and Sinatra:
- Arrival: `"warm, dignified, italian, opera influence, intimate, classical strings"`, era `"1950s"`
- Ceremony: `"sacred, peaceful, classical, hopeful, gentle, italian operatic tradition"`
- After: `"warm, nostalgic, italian, jazz, sinatra-era, joyful celebration of life, family gathering"`, era `"1950s"`

## Running the script

```bash
python3 ~/.claude/skills/funeral-playlist/funeral_playlist.py \
  --name "In Memory of Anna Marie Russo (1947-2026)" \
  --arrival-vibe "warm, dignified, italian, opera influence, intimate" \
  --arrival-era "1950s" \
  --arrival-count 6 \
  --ceremony-vibe "sacred, peaceful, classical, hopeful, gentle" \
  --ceremony-count 8 \
  --after-vibe "warm, nostalgic, italian, jazz, sinatra-era, joyful celebration" \
  --after-era "1950s" \
  --after-count 10 \
  --include "Frank Sinatra - My Way, Andrea Bocelli - Con Te Partirò" \
  --avoid "death metal, techno, explicit"
```

**Flags:**
- `--separate` — creates 3 separate playlists (Arrival/Ceremony/After) instead of one combined
- `--include` — tracks that MUST be in the ceremony (comma-separated `Artist - Track`)
- `--avoid` — words/artists/genres that filter out matches
- `--public` — make playlist public (default: private — usually correct for funerals)

## After generation

1. Show the playlist URL
2. Show the **track list grouped by section** so the family can review
3. Ask: "Anything to swap, add, or remove?"
4. Be ready to rebuild without ego — first drafts are starting points, not finals

## What NOT to do

- Do not use generic "sad music" defaults
- Do not include songs with explicit/upbeat keywords unless the person specifically loved them
- Do not lecture about grief, healing, or "celebration of life" framing — the family knows what they want, just listen
- Do not generate without doing the interview first
- Do not push for a long playlist if a short one is what's needed
