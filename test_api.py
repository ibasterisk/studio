import io
import json
import os
import subprocess
import sys
import time
import urllib.request
import urllib.error
import uuid
import wave

from pathlib import Path


URL = "http://127.0.0.1:8000"
TOKEN = os.environ["AUDIO_API_TOKEN"]


def tone(seconds=1):
    buffer = io.BytesIO()

    with wave.open(buffer, "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(44100)
        audio.writeframes(
            b"\x00\x00" * 44100 * seconds
        )

    return buffer.getvalue()


def http(path, data=None, headers=None):

    request = urllib.request.Request(
        URL + path,
        data=data,
        headers=headers or {},
    )

    try:
        with urllib.request.urlopen(
            request, timeout=30
        ) as response:
            return (
                response.status,
                response.read(),
                response.headers,
            )

    except urllib.error.HTTPError as exc:
        with exc:
            return exc.code, exc.read(), exc.headers


def multipart(fmt, files):

    boundary = uuid.uuid4().hex
    parts = []

    for key, value in {
        "format": fmt,
        "bitrate": "320",
    }.items():
        parts.append((
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{key}"\r\n'
            f"\r\n{value}\r\n"
        ).encode())

    for filename, content in files:
        parts.append((
            f"--{boundary}\r\n"
            'Content-Disposition: form-data; '
            f'name="files"; filename="{filename}"\r\n'
            "Content-Type: application/octet-stream\r\n"
            "\r\n"
        ).encode())

        parts.extend([content, b"\r\n"])

    parts.append(
        f"--{boundary}--\r\n".encode()
    )

    return b"".join(parts), {
        "Content-Type":
            f"multipart/form-data; boundary={boundary}",
        "X-Audio-Token": TOKEN,
    }


def wait_cleanup():

    for _ in range(50):
        if not list(Path("/work").glob("job-*")):
            return

        time.sleep(0.1)

    raise AssertionError("JOB_CLEANUP_FAILED")


def tests():

    status, body, _ = http("/health")
    assert status == 200
    assert json.loads(body)["status"] == "healthy"

    print("PASS: HTTP_HEALTH")

    status, _, _ = http("/api/capabilities")
    assert status == 200

    print("PASS: CAPABILITIES")

    status, _, _ = http(
        "/api/merge", data=b""
    )
    assert status == 401

    print("PASS: UNAUTHORIZED_BLOCKED")

    data, headers = multipart("mp3", [])
    status, _, _ = http("/api/merge", data, headers)
    assert status == 400

    print("PASS: EMPTY_REQUEST_BLOCKED")

    for fmt in ("mp3", "wav", "flac"):

        data, headers = multipart(
            fmt,
            [
                ("first.wav", tone()),
                ("second.wav", tone()),
            ],
        )

        status, body, response_headers = http(
            "/api/merge", data, headers
        )

        assert status == 200, (status, body[:300])
        assert len(body) > 0
        assert "attachment" in response_headers[
            "Content-Disposition"
        ]

        wait_cleanup()

        print(
            f"PASS: HTTP_MERGE_{fmt.upper()} "
            f"bytes={len(body)}"
        )

    data, headers = multipart(
        "mp3",
        [
            ("first.wav", tone(7)),
            ("second.wav", tone(7)),
        ],
    )

    assert len(data) > 1048576

    status, body, _ = http(
        "/api/merge", data, headers
    )

    assert status == 200, (status, body[:300])

    wait_cleanup()

    print("PASS: UPLOAD_OVER_1_MIB")

    data, headers = multipart(
        "mp3",
        [
            ("invalid.mp3", b"invalid audio"),
            ("valid.wav", tone()),
        ],
    )

    status, _, _ = http("/api/merge", data, headers)
    assert status == 422

    print("PASS: INVALID_AUDIO_BLOCKED")

    wait_cleanup()

    print("PASS: AUTOMATIC_CLEANUP")
    print("PASS: ALL_HTTP_API_TESTS")


if "--live" in sys.argv:
    tests()

else:
    server = subprocess.Popen([
        "waitress-serve",
        "--listen=127.0.0.1:8000",
        "--threads=4",
        "--connection-limit=12",
        "--max-request-body-size=104857600",
        "app:app",
    ])

    try:
        for _ in range(20):
            try:
                status, _, _ = http("/health")

                if status == 200:
                    break

            except OSError:
                time.sleep(0.5)

        else:
            raise RuntimeError("HTTP_SERVER_NOT_READY")

        tests()

        from app import app, PROCESSING_LOCK

        PROCESSING_LOCK.acquire()

        try:
            response = app.test_client().post(
                "/api/merge",
                headers={"X-Audio-Token": TOKEN},
                data={"format": "mp3"},
            )

            assert response.status_code == 409

        finally:
            PROCESSING_LOCK.release()

        print("PASS: CONCURRENT_JOB_BLOCKED")

    finally:
        server.terminate()

        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()
