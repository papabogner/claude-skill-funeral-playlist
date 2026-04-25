#!/usr/bin/env python3
"""
Funeral Playlist Builder.

NOT called directly. Claude conducts an interview, synthesizes the answers
into vibe descriptors per section, then calls this script.

Usage:
    funeral_playlist.py \\
        --name "In Memory of [Name]" \\
        --arrival-vibe "..." [--arrival-era "..."] \\
        --ceremony-vibe "..." [--ceremony-era "..."] \\
        --after-vibe "..." [--after-era "..."] \\
        [--separate]   # creates 3 separate playlists instead of one combined
        [--avoid "..."] # comma-separated list of artists/genres to NEVER include
        [--include "..."] # comma-separated list of specific tracks to include (Artist - Track)

Reuses Spotify credentials from ~/.config/spotify-skill/credentials.json
(set up via the spotify-playlist skill).
"""
import argparse, json, sys, re
from pathlib import Path

# Reuse the spotify-playlist credentials and client
SPOTIFY_SKILL_PATH = Path.home() / ".claude" / "skills" / "spotify-playlist"
sys.path.insert(0, str(SPOTIFY_SKILL_PATH))

try:
    from playlist import get_client
except ImportError:
    sys.exit(
        f"Cannot import playlist module from {SPOTIFY_SKILL_PATH}\n"
        "The spotify-playlist skill must be installed first.\n"
        "https://github.com/papabogner/claude-skill-spotify-playlist"
    )

GENRE_MAP = {
    "warm": ["soul", "gospel", "folk"],
    "peaceful": ["ambient", "classical", "acoustic"],
    "dignified": ["classical", "gospel", "world-music"],
    "spiritual": ["gospel", "sacred", "new-age"],
    "celebratory": ["jazz", "soul", "world-music"],
    "melancholy": ["folk", "indie", "singer-songwriter"],
    "uplifting": ["gospel", "soul", "folk"],
    "nostalgic": ["oldies", "soul", "folk", "classic-rock"],
    "tender": ["acoustic", "folk", "singer-songwriter"],
    "hopeful": ["folk", "gospel", "indie"],
    "reflective": ["ambient", "classical", "post-rock"],
    "intimate": ["acoustic", "folk", "singer-songwriter"],
    "joyful": ["soul", "gospel", "world-music"],
    "rooted": ["folk", "country", "world-music"],
    "elegant": ["classical", "jazz", "opera"],
    "rock": ["classic-rock", "rock"],
    "jazz": ["jazz"],
    "country": ["country", "folk"],
    "irish": ["celtic", "folk"],
    "italian": ["opera", "classical"],
    "blues": ["blues", "soul"],
    "love": ["soul", "romance", "singer-songwriter"],
    "home": ["folk", "country"],
    "ocean": ["ambient", "world-music"],
    "morning": ["folk", "acoustic"],
    "evening": ["jazz", "ambient"],
    "garden": ["folk", "classical"],
}

# Tracks/artists to ABSOLUTELY avoid in funeral context unless explicitly requested
DEFAULT_AVOID_KEYWORDS = ["sexy", "drunk", "twerk", "club banger", "explicit", "wap", "fuck"]


def vibe_to_genres(vibe: str, max_genres: int = 5):
    matched = []
    vlow = vibe.lower()
    for kw, genres in GENRE_MAP.items():
        if kw in vlow:
            matched.extend(genres)
    matched = list(dict.fromkeys(matched))[:max_genres]
    return matched if matched else ["folk", "soul", "classical"]


def era_to_year(era: str):
    if not era:
        return None
    decade_map = {
        "40": 1940, "50": 1950, "60": 1960, "70": 1970,
        "80": 1980, "90": 1990, "00": 2000, "10": 2010, "20": 2020,
    }
    for k, y in decade_map.items():
        if k in era:
            return y
    return None


def fetch_section_tracks(sp, vibe: str, era: str, target_count: int = 8, avoid_terms=None):
    avoid_terms = (avoid_terms or []) + DEFAULT_AVOID_KEYWORDS
    genres = vibe_to_genres(vibe)
    params = {"seed_genres": genres[:5], "limit": target_count * 3}
    year = era_to_year(era)
    if year:
        params["target_release_year_start"] = year

    try:
        recs = sp.recommendations(**params)
        results = []
        for t in recs.get("tracks", []):
            label_low = f"{t['artists'][0]['name']} {t['name']}".lower()
            if any(av in label_low for av in avoid_terms if av):
                continue
            results.append((t["id"], f"{t['artists'][0]['name']} - {t['name']}"))
            if len(results) >= target_count:
                break
        return results
    except Exception as e:
        print(f"Recommendations failed for vibe '{vibe}': {e}", file=sys.stderr)
        # Fallback to search
        results = []
        for g in genres[:3]:
            res = sp.search(q=f"{g} {era or ''}".strip(), type="track", limit=10)
            for t in res.get("tracks", {}).get("items", []):
                label_low = f"{t['artists'][0]['name']} {t['name']}".lower()
                if any(av in label_low for av in avoid_terms if av):
                    continue
                results.append((t["id"], f"{t['artists'][0]['name']} - {t['name']}"))
                if len(results) >= target_count:
                    return results
        return results


def resolve_explicit_tracks(sp, include_str):
    """Parse 'Artist - Track, Artist - Track' and return track IDs."""
    if not include_str:
        return []
    out = []
    for entry in [e.strip() for e in include_str.split(",") if e.strip()]:
        if " - " in entry:
            artist, track = entry.split(" - ", 1)
            res = sp.search(q=f'artist:"{artist.strip()}" track:"{track.strip()}"',
                            type="track", limit=1)
        else:
            res = sp.search(q=entry, type="track", limit=1)
        items = res.get("tracks", {}).get("items", [])
        if items:
            t = items[0]
            out.append((t["id"], f"{t['artists'][0]['name']} - {t['name']}"))
            print(f"  ✓ requested: {t['artists'][0]['name']} - {t['name']}", file=sys.stderr)
        else:
            print(f"  ✗ requested NOT FOUND: {entry}", file=sys.stderr)
    return out


def create_playlist(sp, user_id, name, description, public, track_ids):
    pl = sp._post("me/playlists", payload={
        "name": name, "public": public, "description": description,
    })
    if track_ids:
        for i in range(0, len(track_ids), 100):
            sp.playlist_add_items(pl["id"], track_ids[i:i + 100])
    return pl


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--name", required=True, help='e.g. "In Memory of Anna"')
    p.add_argument("--arrival-vibe", required=True)
    p.add_argument("--arrival-era", default="")
    p.add_argument("--arrival-count", type=int, default=6)
    p.add_argument("--ceremony-vibe", required=True)
    p.add_argument("--ceremony-era", default="")
    p.add_argument("--ceremony-count", type=int, default=8)
    p.add_argument("--after-vibe", required=True)
    p.add_argument("--after-era", default="")
    p.add_argument("--after-count", type=int, default=10)
    p.add_argument("--separate", action="store_true",
                   help="Create 3 separate playlists instead of one combined")
    p.add_argument("--avoid", default="",
                   help="Comma-separated artists/genres/words to never include")
    p.add_argument("--include", default="",
                   help="Comma-separated 'Artist - Track' entries that MUST be included (in ceremony section)")
    p.add_argument("--public", action="store_true")
    args = p.parse_args()

    avoid_terms = [a.strip().lower() for a in args.avoid.split(",") if a.strip()]
    sp = get_client()
    me = sp.me()
    print(f"Authenticated as {me['display_name']}\n", file=sys.stderr)

    print("→ Arrival section", file=sys.stderr)
    arrival = fetch_section_tracks(sp, args.arrival_vibe, args.arrival_era,
                                   args.arrival_count, avoid_terms)
    for _, label in arrival:
        print(f"  ✓ {label}", file=sys.stderr)

    print("\n→ Ceremony section", file=sys.stderr)
    explicit = resolve_explicit_tracks(sp, args.include)
    ceremony = explicit + fetch_section_tracks(
        sp, args.ceremony_vibe, args.ceremony_era,
        args.ceremony_count - len(explicit), avoid_terms,
    )
    for _, label in ceremony[len(explicit):]:
        print(f"  ✓ {label}", file=sys.stderr)

    print("\n→ After section", file=sys.stderr)
    after = fetch_section_tracks(sp, args.after_vibe, args.after_era,
                                 args.after_count, avoid_terms)
    for _, label in after:
        print(f"  ✓ {label}", file=sys.stderr)

    output = {"name": args.name, "playlists": []}

    if args.separate:
        for section_name, tracks, vibe in [
            ("Arrival", arrival, args.arrival_vibe),
            ("Ceremony", ceremony, args.ceremony_vibe),
            ("After", after, args.after_vibe),
        ]:
            pl = create_playlist(
                sp, me["id"],
                f"{args.name} — {section_name}",
                f"{section_name}: {vibe[:200]}",
                args.public,
                [tid for tid, _ in tracks],
            )
            output["playlists"].append({
                "section": section_name, "url": pl["external_urls"]["spotify"],
                "tracks": [label for _, label in tracks],
            })
    else:
        all_tracks = arrival + ceremony + after
        pl = create_playlist(
            sp, me["id"], args.name,
            f"Three sections: Arrival → Ceremony → After. {args.arrival_vibe[:80]}",
            args.public,
            [tid for tid, _ in all_tracks],
        )
        output["playlists"].append({
            "section": "Combined", "url": pl["external_urls"]["spotify"],
            "structure": {
                "arrival": [label for _, label in arrival],
                "ceremony": [label for _, label in ceremony],
                "after": [label for _, label in after],
            },
        })

    print()
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
