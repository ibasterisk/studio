from pathlib import Path
import subprocess


MAX_TRACKS = 50

SUPPORTED_FORMATS = {
    "mp3": ["-c:a", "libmp3lame"],
    "wav": ["-c:a", "pcm_s16le"],
    "flac": ["-c:a", "flac"],
}

SUPPORTED_BITRATES = {128, 192, 256, 320}


def merge_audio(inputs, output, bitrate=320,
                input_formats=None, max_duration=None, progress_path=None):

    inputs = [Path(p).resolve() for p in inputs]
    output = Path(output).resolve()

    if not 2 <= len(inputs) <= MAX_TRACKS:
        raise ValueError(f"Select between 2 and {MAX_TRACKS} tracks")

    for path in inputs:
        if not path.is_file():
            raise FileNotFoundError(path)

    if output.exists():
        raise FileExistsError(output)

    fmt = output.suffix.lower().lstrip(".")

    if fmt not in SUPPORTED_FORMATS:
        raise ValueError("Unsupported output format")

    if bitrate not in SUPPORTED_BITRATES:
        raise ValueError("Unsupported bitrate")

    command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel", "error",
        "-nostdin",
        "-n",
        "-filter_complex_threads", "1",
    ]

    if progress_path is not None:
        command.extend(["-nostats", "-progress", str(progress_path)])

    for index, path in enumerate(inputs):
        if input_formats is not None:
            command.extend(["-f", input_formats[index]])
        command.extend([
            "-protocol_whitelist", "file",
            "-threads", "1",
            "-i", str(path),
        ])

    filters = []

    for i in range(len(inputs)):
        filters.append(
            f"[{i}:a:0]"
            "aresample=44100,"
            "aformat=sample_fmts=fltp:"
            "channel_layouts=stereo,"
            f"asetpts=PTS-STARTPTS[a{i}]"
        )

    tracks = "".join(
        f"[a{i}]" for i in range(len(inputs))
    )

    filters.append(
        f"{tracks}concat=n={len(inputs)}:"
        "v=0:a=1[out]"
    )

    command.extend([
        "-filter_complex", ";".join(filters),
        "-map", "[out]",
        "-map_metadata", "-1",
        "-ar", "44100",
        "-ac", "2",
        "-threads", "1",
    ])

    command.extend(SUPPORTED_FORMATS[fmt])

    if fmt == "mp3":
        command.extend(["-b:a", f"{bitrate}k"])

    if max_duration is not None:
        command.extend(["-t", str(max_duration)])

    command.append(str(output))

    subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
        timeout=1200,
    )

    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError("Output file was not created")

    return output
