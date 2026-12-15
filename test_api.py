import io
import json
import sys
import time
import urllib.request
import urllib.error
import uuid
import wave

from pathlib import Path


URL = "http://127.0.0.1:8000"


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
        "X-Turnstile-Token": "test-proof",
        "Content-Type":
            f"multipart/form-data; boundary={boundary}",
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

    status, body, _ = http("/api/capabilities")
    assert status == 200

    caps = json.loads(body)
    assert caps["max_tracks"] == 50 and caps["max_upload_mib"] == 500
    assert caps["max_duration_seconds"] == 7200
    print("PASS: CAPABILITIES")

    assert http("/api/prepare", b"")[0] == 403
    status, body, _ = http("/api/prepare", b"", {"X-Turnstile-Token": "test-proof"})
    assert status == 200
    tracks = [(f"{i}.wav", tone()) for i in range(50)]
    data, headers = multipart("mp3", tracks)
    del headers["X-Turnstile-Token"]
    headers["X-Upload-Ticket"] = json.loads(body)["ticket"]
    client = app.test_client()
    assert client.get("/api/progress").status_code == 404
    auth = {"X-Upload-Ticket": headers["X-Upload-Ticket"]}
    state = client.get("/api/progress", headers=auth)
    assert state.json == {"phase": "waiting", "seconds": 0}
    assert state.headers["Cache-Control"] == "no-store"
    assert http("/api/merge", data, headers)[0] == 200
    wait_cleanup()
    assert client.get("/api/progress", headers=auth).status_code == 404
    print("PASS: PRIVATE_JOB_PROGRESS_AND_CLEANUP")
    assert http("/api/merge", data, headers)[0] == 403
    data, headers = multipart("mp3", tracks + tracks[:1])
    assert http("/api/merge", data, headers)[0] in (400, 413)
    print("PASS: 50_TRACKS_SINGLE_USE_AND_51_REJECTED")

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


def test_verification():
    import os
    from unittest.mock import patch
    from app import app, PROCESSING_LOCK

    client = app.test_client()
    headers = {"X-Turnstile-Token": "test-proof"}

    def post():
        return client.post("/api/merge", headers=headers, data=b"x")

    with patch.dict(os.environ, TURNSTILE_SECRET_KEY=""):
        assert post().status_code == 503
    with patch("app.urlopen") as verify:
        assert client.post("/api/merge", data=b"x").status_code == 403
        verify.assert_not_called()
        verify.side_effect = TimeoutError()
        assert post().status_code == 503
        verify.side_effect = None
        for changes in ({"success": False}, {"hostname": "wrong.example"},
                        {"action": "wrong"}, {}):
            result = dict(success=True, hostname="studio.ibasterisk.eu", action="merge")
            result.update(changes)
            verify.return_value = io.BytesIO(json.dumps(result).encode())
            with PROCESSING_LOCK:
                assert post().status_code == (403 if changes else 409)
        assert b"response=test-proof" in verify.call_args.kwargs["data"]
    print("PASS: TURNSTILE_AND_CONCURRENT_JOB")


if __name__ == "__main__":
    if "--live" in sys.argv:
        assert http("/health")[0] == 200
        assert http("/api/merge", data=b"x")[0] == 403
        print("PASS: LIVE_HEALTH_AND_MISSING_PROOF")
    else:
        import os
        import threading
        from unittest.mock import patch
        from waitress import create_server
        from app import app

        def siteverify(url, data, timeout):
            assert url == "https://challenges.cloudflare.com/turnstile/v0/siteverify"
            assert data == b"secret=test-secret&response=test-proof"
            return io.BytesIO(b'{"success":true,"hostname":"studio.ibasterisk.eu","action":"merge"}')

        with patch.dict(os.environ, TURNSTILE_SECRET_KEY="test-secret",
                        TURNSTILE_HOSTNAME="studio.ibasterisk.eu"):
            test_verification()
            with patch("app.urlopen", siteverify):
                server = create_server(app, host="127.0.0.1", port=0)
                URL = f"http://127.0.0.1:{server.effective_port}"
                threading.Thread(target=server.run, daemon=True).start()
                try:
                    tests()
                finally:
                    server.close()
