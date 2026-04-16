"""
generate_video.py
=================
10-Second Motivational Multi-Dimensional Video — "The Summit"
Generated using Seedance 2.0 on Higgsfield via the Higgsfield API.

Usage:
    export HIGGSFIELD_API_KEY="your_api_key_here"
    python generate_video.py

Requirements:
    pip install requests python-dotenv
"""

import os
import time
import json
import requests

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

API_KEY = os.environ.get("HIGGSFIELD_API_KEY", "")
BASE_URL = "https://api.higgsfield.ai/v1"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

# ---------------------------------------------------------------------------
# The Prompt
# ---------------------------------------------------------------------------

MOTIVATIONAL_PROMPT = """
SEEDANCE 2.0 ON HIGGSFIELD PROMPT — MOTIVATIONAL CINEMATIC: "THE SUMMIT" (10 SECONDS)

[OPENING HOOK — 0 to 2 seconds]
Begin in pure silence and complete black. At 0.8s, an explosive burst of warm
golden-amber light erupts from the top-center of frame — the rising sun cresting
a mountain peak. Light floods the entire frame in 0.4s. Silhouette of a lone
climber's fist punches upward into frame at exactly 1.0s, backlit against the
blazing 3200K sky. Lens flare blooms at the frame's upper edge. Volumetric god-ray
shafts pierce downward through atmospheric haze. The first 2 seconds deliver pure
emotional shock: darkness into transcendent light, isolation into triumph.

[ESTABLISHING CONTEXT — 2 to 3.5 seconds]
Camera pulls back and rises simultaneously (crane up combined with dolly backward)
over 1.5 seconds, ascending 20 feet while retreating 10 feet. The lone figure —
a climber in windswept jacket, arms outstretched — occupies the lower-center
frame. Multi-dimensional depth layers emerge: razor-sharp rocky summit ledge in
the extreme foreground (2 feet from lens), climber in the crisp midground (15 feet),
an infinite cascade of snow-capped mountain ranges receding into the background
at 50–200 miles distance. Atmospheric perspective intensifies depth: foreground
rocks tack-sharp, background peaks fade to cool blue-grey haze. Scale becomes
overwhelming as the crane move continues. Three-point golden-hour lighting:
warm 3000K key light rakes across terrain from 15° angle, dramatic shadows across
rock faces, rim light defining the climber's silhouette at 80% intensity.

[PRIMARY ACTION — 3.5 to 6 seconds]
Orchestral strings enter the mix at 3.5s — a single cello note swelling into a
full ensemble. Camera transitions to a low-angle tracking shot, circling 90 degrees
counterclockwise around the climber at a 12-foot radius, camera positioned just
above knee height, tilted up 20°. This orbit reveals the true depth of the scene:
as the camera moves, the foreground rocks shift laterally, the climber rotates,
and the background mountain ranges sweep majestically behind — parallax at every
depth layer. The climber looks outward toward the horizon, arms still raised. Wind
catches the jacket and hair — fabric billows. Shallow depth of field: f/2.0
equivalent, foreground rocks slightly soft, climber razor-sharp, background
beautifully bokeh-blurred peaks. Color grade: teal-orange modern cinema palette.

[ESCALATION — 6 to 8.5 seconds]
Music swells to full orchestral crescendo — percussion enters at 6s. Camera
push-in dolly from 12 feet to 6 feet in 2.5 seconds. Camera tilts upward from
the climber's waist to face to the infinite sky beyond. At the face: extreme
close-up, 85mm equivalent lens, f/1.4 depth of field. Eyes fierce, wet with
emotion, staring at the horizon. The tilt continues past the face to the infinite
sky: vast blue, clouds, endless possibility. Shift from raw face to infinite sky
creates the core emotional revelation.

[CLIMAX AND RESOLUTION — 8.5 to 10 seconds]
Camera locks: static, wide, locked-off. Orchestra holds a sustained high note.
Full scene revealed in one final wide shot: the climber at the summit against
the golden sky, surrounded by the infinite mountain landscape below. Text overlay
fades in at 9.0s — clean serif white: "NEVER. STOP. CLIMBING." — each word
on a 0.2s delay. At 10.0s, orchestral final chord fires as the frame fades to
warm white — not black. White represents the light ahead, not the darkness behind.

[DEPTH & COMPOSITION — Multi-Dimensional Layers]
Layer 1 — Foreground rocks/ice: ultra-sharp, 2–5 ft
Layer 2 — Summit ledge surface: sharp, textured, 8–12 ft
Layer 3 — The Climber (hero): razor-sharp, main focus, 15 ft
Layer 4 — Near mountain faces: moderate detail, 500 ft
Layer 5 — Mid-distance peaks: slightly soft, cool tone, 5 miles
Layer 6 — Far horizon ranges: atmospheric haze, blue, 50+ miles
Layer 7 — Sky / clouds: warm golden glow, infinite

[AUDIO DESIGN]
0–0.8s: Complete silence
0.8s: Explosive atmospheric whoosh as light bursts in
2–3.5s: Ambient wind — cold, open, mountain environment at -4dB
3.5s: Single cello swells to full string ensemble
6s: Full orchestral entry — percussion, brass, strings, crescendo
8.5s: Orchestra holds sustained climax chord
9.0s–10s: Final hit synchronized with text, then soft fade to white
Wind foley throughout — gusts punctuating camera movements

[OUTPUT SPECIFICATION]
Duration: 10 seconds exactly
Aspect ratio: 16:9 widescreen
Resolution: 720p
Color grade: Teal-orange modern cinema with golden-hour warm push
""".strip()


# ---------------------------------------------------------------------------
# API helpers
# ---------------------------------------------------------------------------

def generate_video(prompt: str, duration: int = 10) -> dict:
    """Submit a video generation request to Higgsfield Seedance 2.0."""
    payload = {
        "model": "seedance_2_0",
        "prompt": prompt,
        "duration": duration,
        "aspect_ratio": "16:9",
        "resolution": "720p",
    }
    response = requests.post(
        f"{BASE_URL}/videos/generate",
        headers=HEADERS,
        json=payload,
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def poll_status(job_id: str, interval: int = 5, max_wait: int = 300) -> dict:
    """Poll the generation job until it completes or times out."""
    elapsed = 0
    while elapsed < max_wait:
        response = requests.get(
            f"{BASE_URL}/videos/{job_id}",
            headers=HEADERS,
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()
        status = data.get("status", "unknown")
        print(f"  [{elapsed:>3}s] Status: {status}")
        if status == "completed":
            return data
        if status in ("failed", "error"):
            raise RuntimeError(f"Generation failed: {data.get('error', 'unknown error')}")
        time.sleep(interval)
        elapsed += interval
    raise TimeoutError(f"Job {job_id} did not complete within {max_wait} seconds.")


def download_video(url: str, filename: str = "the_summit_motivational.mp4") -> str:
    """Download the generated video file."""
    print(f"\nDownloading video to ./{filename} ...")
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(filename, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
    size_mb = os.path.getsize(filename) / (1024 * 1024)
    print(f"Saved: {filename}  ({size_mb:.1f} MB)")
    return filename


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    if not API_KEY:
        print(
            "ERROR: HIGGSFIELD_API_KEY environment variable not set.\n"
            "Set it with:  export HIGGSFIELD_API_KEY='your_api_key_here'\n"
            "Get your key at: https://higgsfield.ai\n\n"
            "--- PROMPT PREVIEW ---\n"
        )
        print(MOTIVATIONAL_PROMPT)
        return

    print("=" * 60)
    print("  Seedance 2.0 on Higgsfield — Video Generator")
    print("  Title : 'The Summit' — 10-Second Motivational")
    print("=" * 60)
    print("\nSubmitting generation request ...")

    job = generate_video(MOTIVATIONAL_PROMPT, duration=10)
    job_id = job.get("id") or job.get("job_id")
    print(f"Job submitted. ID: {job_id}\n")
    print("Polling for completion ...")

    result = poll_status(job_id)

    video_url = result.get("output_url") or result.get("video_url")
    if not video_url:
        print("\nGeneration complete. Result:")
        print(json.dumps(result, indent=2))
        return

    local_file = download_video(video_url)
    print(f"\nDone! Video saved to: {local_file}")
    print(
        "\nVideo concept: 'The Summit'\n"
        "A lone climber reaches the top of a mountain at golden hour.\n"
        "Multi-dimensional depth across 7 visual layers. 10 seconds.\n"
        "Message: NEVER. STOP. CLIMBING.\n"
    )


if __name__ == "__main__":
    main()
