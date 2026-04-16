#!/usr/bin/env python3
"""
Gemini Flash TTS Smoke Test
===========================
Tests the Gemini API text-to-speech endpoint (NOT Google Cloud TTS).

WHY GOOGLE CLOUD TTS FAILS:
  - Google Cloud TTS uses a different base URL:  https://texttospeech.googleapis.com
  - It requires a GCP project with billing enabled and service account credentials
  - SDK: google-cloud-texttospeech

GEMINI FLASH TTS (FREE TIER):
  - Base URL: https://generativelanguage.googleapis.com
  - Uses a simple API key from https://aistudio.google.com/apikey
  - Models: gemini-2.5-flash-preview-tts  (stable)
             gemini-3.1-flash-tts-preview   (newest, April 2026)

USAGE:
  export GEMINI_API_KEY="your_key_here"
  python3 tts_smoke_test.py
"""

import base64
import json
import os
import sys
import wave

import requests

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com"
SMOKE_TEXT = "Hello! Gemini Flash TTS is working correctly."


def save_wav(filename: str, pcm_data: bytes, channels: int = 1,
             sample_rate: int = 24000, sample_width: int = 2) -> None:
    """Save raw PCM bytes as a WAV file."""
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(sample_width)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_data)


def run_smoke_test(api_key: str, model: str = "gemini-2.5-flash-preview-tts",
                   output_file: str = "smoke_test_output.wav") -> bool:
    """
    Run a single TTS REST call and save the result.
    Returns True on success, False on failure.
    """
    print(f"\n--- Smoke Test ---")
    print(f"  Model   : {model}")
    print(f"  Base URL: {GEMINI_BASE_URL}")
    print(f"  Output  : {output_file}")
    print(f"  Text    : '{SMOKE_TEXT}'")

    url = f"{GEMINI_BASE_URL}/v1beta/models/{model}:generateContent"

    payload = {
        "contents": [
            {
                "parts": [{"text": f"Say cheerfully: {SMOKE_TEXT}"}],
                "role": "user",
            }
        ],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": "Kore"}
                }
            },
        },
    }

    try:
        resp = requests.post(
            url,
            params={"key": api_key},
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=60,
        )
    except requests.exceptions.RequestException as e:
        print(f"\n  FAIL: Network error: {e}")
        return False

    if resp.status_code != 200:
        print(f"\n  FAIL: HTTP {resp.status_code}")
        try:
            err = resp.json()
            print(f"        {json.dumps(err, indent=2)}")
        except Exception:
            print(f"        {resp.text[:500]}")
        return False

    try:
        body = resp.json()
        b64_audio = (
            body["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
        )
        audio_data = base64.b64decode(b64_audio)
    except (KeyError, IndexError, ValueError) as e:
        print(f"\n  FAIL: Could not extract audio from response: {e}")
        print(f"        Response keys: {list(body.keys()) if 'body' in dir() else 'N/A'}")
        return False

    if not audio_data:
        print("\n  FAIL: Audio data is empty.")
        return False

    save_wav(output_file, audio_data)
    size_kb = len(audio_data) / 1024
    print(f"\n  PASS: Audio saved — {size_kb:.1f} KB written to '{output_file}'")
    return True


def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY environment variable is not set.")
        print("Get a free key at: https://aistudio.google.com/apikey")
        print("Then run:  export GEMINI_API_KEY='your_key_here'")
        sys.exit(1)

    print("=" * 60)
    print("Gemini Flash TTS — Smoke Test")
    print("=" * 60)

    # Try the stable model first, then the newest one
    models_to_try = [
        ("gemini-2.5-flash-preview-tts", "smoke_test_2_5.wav"),
        ("gemini-3.1-flash-tts-preview",  "smoke_test_3_1.wav"),
    ]

    results = {}
    for model, outfile in models_to_try:
        results[model] = run_smoke_test(api_key, model=model, output_file=outfile)

    print("\n" + "=" * 60)
    print("Results:")
    all_passed = True
    for model, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  [{status}] {model}")
        if not passed:
            all_passed = False

    print("=" * 60)

    if all_passed:
        print("\nAll tests passed. Gemini Flash TTS is working correctly.")
    else:
        print("\nSome tests failed. Check error messages above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
