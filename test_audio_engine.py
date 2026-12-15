import json
import math
import struct
import subprocess
import tempfile
import wave

from pathlib import Path
from audio_engine import merge_audio


def create_tone(path, frequency, duration, rate):
    with wave.open(str(path), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(rate)

        audio.writeframes(b"".join(
            struct.pack(
                "<h",
                int(
                    10000 * math.sin(
                        2 * math.pi * frequency * i / rate
                    )
                )
            )
            for i in range(int(rate * duration))
        ))


with tempfile.TemporaryDirectory() as tmp:

    root = Path(tmp)

    first = root / "track1.wav"
    second = root / "track2.wav"
    second_flac = root / "track2.flac"

    create_tone(first, 440, 1, 44100)
    create_tone(second, 880, 2, 48000)

    subprocess.run([
        "ffmpeg",
        "-loglevel", "error",
        "-nostdin",
        "-i", str(second),
        "-c:a", "flac",
        str(second_flac),
    ], check=True, timeout=30)

    for fmt in ("mp3", "wav", "flac"):

        output = root / f"merged.{fmt}"

        merge_audio(
            [first, second_flac],
            output,
        )

        probe = subprocess.check_output([
            "ffprobe",
            "-v", "error",
            "-show_streams",
            "-show_format",
            "-of", "json",
            str(output),
        ], text=True, timeout=15)

        data = json.loads(probe)
        stream = data["streams"][0]

        duration = float(
            data["format"]["duration"]
        )

        assert abs(duration - 3.0) < 0.15
        assert stream["sample_rate"] == "44100"
        assert stream["channels"] == 2

        expected_codec = {
            "mp3": "mp3",
            "wav": "pcm_s16le",
            "flac": "flac",
        }

        assert (
            stream["codec_name"] == expected_codec[fmt]
        )

        print(
            f"PASS: MERGE_{fmt.upper()} "
            f"duration={duration:.3f}s "
            f"size={output.stat().st_size} bytes"
        )

    with wave.open(str(root / "merged.wav"), "rb") as audio:

        audio.setpos(11025)
        frames = audio.readframes(22050)
        samples = struct.unpack(
            f"<{len(frames) // 2}h", frames
        )[::2]

        first_crossings = sum(
            a <= 0 < b
            for a, b in zip(samples, samples[1:])
        )

        audio.setpos(55125)
        frames = audio.readframes(22050)
        samples = struct.unpack(
            f"<{len(frames) // 2}h", frames
        )[::2]

        second_crossings = sum(
            a <= 0 < b
            for a, b in zip(samples, samples[1:])
        )

        assert 210 <= first_crossings <= 230
        assert 430 <= second_crossings <= 450

        print("PASS: TRACK_ORDER")

print("PASS: ALL_AUDIO_TESTS")
