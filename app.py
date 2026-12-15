import json
import os
from http.client import HTTPException
from urllib.parse import urlencode
from urllib.request import urlopen
import math
import secrets
import time
import shutil
import subprocess
import tempfile
import threading

from pathlib import Path
from flask import Flask, jsonify, request, send_file
from audio_engine import MAX_TRACKS, merge_audio


app = Flask(__name__)

MAX_AUDIO_MIB = 500
MAX_AUDIO_BYTES = MAX_AUDIO_MIB * 1024 * 1024

app.config.update(
    MAX_CONTENT_LENGTH=MAX_AUDIO_BYTES + 1024 * 1024,
    MAX_FORM_MEMORY_SIZE=256 * 1024,
    MAX_FORM_PARTS=MAX_TRACKS + 3,
)

WORK_DIR = Path("/work")
MAX_DURATION = 7200

PROCESSING_LOCK = threading.Lock()

INPUT_FORMATS = {
    ".mp3": "mp3",
    ".wav": "wav",
    ".flac": "flac",
    ".ogg": "ogg",
    ".aac": "aac",
    ".m4a": "mov",
}

OUTPUT_FORMATS = {"mp3", "wav", "flac"}
BITRATES = {128, 192, 256, 320}


def error(message, status=400):
    return jsonify({"error": message}), status


@app.get("/")
def studio():
    response = send_file(
        Path(__file__).with_name("studio.html"),
        mimetype="text/html",
        max_age=0,
    )
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.get("/api/info")
def index():
    return jsonify({
        "application": "iBasterisk Audio Studio",
        "version": "1.0.0",
        "status": "online",
        "project": "Docker IVAN"
    })


@app.get("/health")
def health():
    return jsonify({"status": "healthy"})


@app.get("/api/capabilities")
def capabilities():
    return jsonify({
        "input_formats": sorted(INPUT_FORMATS),
        "output_formats": sorted(OUTPUT_FORMATS),
        "bitrates": sorted(BITRATES),
        "max_tracks": MAX_TRACKS,
        "max_upload_mib": MAX_AUDIO_MIB,
        "max_duration_seconds": MAX_DURATION,
        "max_concurrent_jobs": 1,
    })


@app.errorhandler(413)
def too_large(exc):
    return error("Upload limit exceeded", 413)


def verify_turnstile():
    secret = os.environ.get("TURNSTILE_SECRET_KEY", "").strip()
    if not secret:
        return error("Overenie nie je nakonfigurované.", 503)

    token = request.headers.get("X-Turnstile-Token", "").strip()
    if not token or len(token) > 2048:
        return error("Dokončite overenie Cloudflare.", 403)

    payload = urlencode({"secret": secret, "response": token}).encode()
    try:
        with urlopen(
            "https://challenges.cloudflare.com/turnstile/v0/siteverify",
            data=payload, timeout=5,
        ) as response:
            result = json.load(response)
    except (OSError, ValueError, HTTPException):
        return error("Cloudflare je dočasne nedostupný. Skúste to znova.", 503)

    if not isinstance(result, dict):
        return error("Neplatná odpoveď Cloudflare.", 503)
    if (
        result.get("success") is not True
        or result.get("hostname") != os.getenv("TURNSTILE_HOSTNAME", "studio.ibasterisk.eu")
        or result.get("action") != "merge"
    ):
        return error("Overenie zlyhalo alebo vypršalo. Skúste to znova.", 403)
    return None


# Waitress runs a single process. Consume each grant only once, after upload.
tickets = {}
ticket_lock = threading.Lock()


@app.post("/api/prepare")
def prepare():
    if request.content_length:
        return error("Unexpected request body", 400)
    if PROCESSING_LOCK.locked():
        return error("Studio práve spracúva inú úlohu. Skúste to o chvíľu.", 409)
    rejection = verify_turnstile()
    if rejection is not None:
        return rejection
    with ticket_lock:
        now = time.monotonic()
        for key in list(tickets):
            if tickets[key] <= now:
                del tickets[key]
        if len(tickets) >= 128:
            return error("Studio je zaneprázdnené. Skúste to neskôr.", 429)
        ticket = secrets.token_urlsafe(32)
        tickets[ticket] = now + 3600
    response = jsonify(ticket=ticket)
    response.headers["Cache-Control"] = "no-store"
    return response


# Waitress serves a single process. Only the holder of a consumed upload
# ticket can inspect that job, and only until its response closes.
active_jobs = {}


def progress_seconds(path):
    if path is None:
        return 0
    try:
        with path.open("rb") as stream:
            stream.seek(max(0, stream.seek(0, 2) - 4096))
            lines = stream.read(4096).split(b"\n")[:-1]
    except OSError:
        return 0
    for line in reversed(lines):
        if line.startswith(b"out_time_us="):
            try:
                return max(0, int(line.split(b"=", 1)[1]) // 1_000_000)
            except ValueError:
                continue
    return 0


@app.get("/api/progress")
def progress():
    ticket = request.headers.get("X-Upload-Ticket")
    with ticket_lock:
        current = active_jobs.get(ticket)
        waiting = tickets.get(ticket, 0) > time.monotonic()
    if current:
        phase, path = current
        response = jsonify(phase=phase, seconds=progress_seconds(path))
    elif waiting:
        response = jsonify(phase="waiting", seconds=0)
    else:
        response = jsonify(error="Unknown job")
        response.status_code = 404
    response.headers["Cache-Control"] = "no-store"
    return response


@app.post("/api/merge")
def merge():

    if request.content_length is None:
        return error("Content-Length required", 411)

    if request.content_length > app.config[
        "MAX_CONTENT_LENGTH"
    ]:
        return error("Upload limit exceeded", 413)

    ticket = request.headers.get("X-Upload-Ticket")
    if ticket is not None:
        with ticket_lock:
            expires = tickets.pop(ticket, 0)
        if expires <= time.monotonic():
            return error("Platnosť nahrávania vypršala. Skúste to znova.", 403)
        rejection = None
    else:
        rejection = verify_turnstile()
    if rejection is not None:
        return rejection

    if not PROCESSING_LOCK.acquire(blocking=False):
        return error("Audio Studio is busy", 409)

    job_dir = None
    transferred = False

    def stage(phase, path=None):
        if ticket:
            with ticket_lock:
                active_jobs[ticket] = (phase, path)

    def cleanup():
        with ticket_lock:
            active_jobs.pop(ticket, None)
        try:
            if job_dir is not None:
                shutil.rmtree(job_dir)
        except OSError:
            app.logger.exception("Job cleanup failed")
        finally:
            PROCESSING_LOCK.release()

    try:
        stage("reading")
        files = request.files.getlist("files")

        if not 2 <= len(files) <= MAX_TRACKS:
            return error(f"Vyberte 2 až {MAX_TRACKS} skladieb.")

        fmt = request.form.get(
            "format", "mp3"
        ).lower()

        if fmt not in OUTPUT_FORMATS:
            return error("Unsupported output format")

        try:
            bitrate = int(
                request.form.get("bitrate", "320")
            )
        except ValueError:
            return error("Invalid bitrate")

        if bitrate not in BITRATES:
            return error("Unsupported bitrate")

        job_dir = Path(tempfile.mkdtemp(
            prefix="job-",
            dir=WORK_DIR,
        ))

        inputs = []
        input_formats = []

        total_bytes = 0
        for i, uploaded in enumerate(files):

            suffix = Path(
                uploaded.filename or ""
            ).suffix.lower()

            if suffix not in INPUT_FORMATS:
                return error("Unsupported input format")

            path = job_dir / f"track-{i:03d}{suffix}"

            uploaded.save(path)

            size = path.stat().st_size
            total_bytes += size
            if total_bytes > MAX_AUDIO_BYTES:
                return error("Skladby spolu presahujú 500 MiB.", 413)
            if size == 0:
                return error("Empty audio file")

            inputs.append(path)
            input_formats.append(INPUT_FORMATS[suffix])

        output = job_dir / f"merged.{fmt}"

        progress_path = job_dir / "ffmpeg.progress"
        stage("encoding", progress_path)
        merge_audio(
            inputs,
            output,
            bitrate=bitrate,
            input_formats=input_formats,
            max_duration=MAX_DURATION + 1,
            progress_path=progress_path,
        )

        stage("checking", progress_path)
        duration = float(subprocess.check_output([
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(output),
        ], text=True, timeout=15).strip())

        if not math.isfinite(duration):
            return error("Invalid output duration", 422)

        if duration > MAX_DURATION + 0.1:
            return error("Výsledok presahuje 120 minút. Vyberte menej skladieb.", 422)

        stage("sending", progress_path)
        response = send_file(
            output,
            as_attachment=True,
            download_name=f"kompilacia.{fmt}",
            conditional=False,
            max_age=0,
        )

        response.direct_passthrough = False
        response.headers["Cache-Control"] = "no-store"
        response.call_on_close(cleanup)

        transferred = True

        return response

    except subprocess.TimeoutExpired:
        return error("Processing timeout", 504)

    except subprocess.CalledProcessError:
        return error("Invalid or damaged audio file", 422)

    except (OSError, RuntimeError, ValueError):
        app.logger.exception("Audio processing failed")
        return error("Audio processing failed", 500)

    finally:
        if not transferred:
            cleanup()
