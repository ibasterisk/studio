# 🎵 iBasterisk Audio Studio

[![Slovenčina](images/sk.png)](README.md) | [![English](images/en.png)](README_EN.md)

[Open Studio](https://studio.ibasterisk.eu/) · [iBasterisk Hub](https://ibasterisk.eu/)

Combine multiple tracks into one MP3, WAV or FLAC file. Preview and reorder tracks before merging them.

## How to merge tracks

1. Choose 2 to 20 MP3, WAV, FLAC, AAC, OGG or M4A files, up to 99 MiB in total.
2. Check the list and playback order. If Studio rejected a file, the processing status explains why.
3. Select an output format and enter a filename. The result can be up to 30 minutes long.
4. Paste the token supplied by the administrator into **Bezpečnostný token** (security token). Click **Spojiť skladby** (merge tracks). The download starts when processing finishes.

## 🔐 How the security token works

Anyone can open the page. **Merging tracks on the server requires a shared access key.** If you need one, ask the administrator of this installation to share it privately. Anyone who knows the key can run jobs. Studio has no individual accounts or automatic token expiry.

When you click **Spojiť skladby**, the browser uploads the tracks and sends the token in the `X-Audio-Token` HTTP header of the `POST /api/merge` request. Before processing, the server compares it with `AUDIO_API_TOKEN` using `secrets.compare_digest`. Studio keeps the token out of the URL and browser local storage.

| Message | What to do |
| --- | --- |
| Zadajte bezpečnostný token | The field is empty. Paste your token so the browser can send the request. |
| Unauthorized (401) | The server rejected the token. Check that you have the current token for this installation. |
| Audio Studio is busy (409) | The server is processing another job. Try again shortly. |

Enter the token only over HTTPS or on localhost. Keep it out of screenshots, issue reports and Git. On a shared device, clear the field and close the tab when finished.

## 📱 Install with Chrome on Android

Open [Studio](https://studio.ibasterisk.eu/) and tap **Nainštalovať Studio** when the button appears. You can also use **⋮ → Add to Home screen → Install**. The app opens in its own window. Merging tracks still requires a server connection and a token.

## 🛠️ For administrators

### First launch with Docker Compose

**Set `AUDIO_API_TOKEN` before starting the service.** Leaving the template value empty can allow requests without a token header. Preserve your existing `.env` file if you already have one.

1. For a fresh installation, run `install -m 600 .env.example .env`.
2. Run `openssl rand -hex 32` in a private terminal. Paste the generated value after `AUDIO_API_TOKEN=` in `.env`. Save it in a password manager. Only commit the blank `.env.example` template.
3. Prepare the working directory and start the service.

```bash
sudo install -d -m 700 -o 10001 -g 10001 .audio-work
docker compose up -d --build --wait
```

Open [local Studio](http://127.0.0.1:3110). For remote access, configure `STUDIO_BIND_IP` in `.env` and use an HTTPS reverse proxy.

### Rotate the token

If the token leaks or someone should lose access, generate a new value, replace `AUDIO_API_TOKEN` in `.env` and recreate the container once active jobs finish.

```bash
docker compose up -d --force-recreate --wait audio-studio
```

The old token stops working for everyone once the container is replaced. Share the new token privately with authorized users only.
