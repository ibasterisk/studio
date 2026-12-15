# 🎵 iBasterisk Audio Studio

[![Slovenčina](images/sk.png)](README.md) | [![English](images/en.png)](README_EN.md)

[Open Studio](https://studio.ibasterisk.eu/) · [iBasterisk Hub](https://ibasterisk.eu/)

Combine multiple tracks into one MP3, WAV or FLAC file. Preview and reorder tracks before merging them.

## How to merge tracks

1. Choose 2 to 20 MP3, WAV, FLAC, AAC, OGG or M4A files, up to 99 MiB in total.
2. Check the list and playback order. If Studio rejected a file, the processing status explains why.
3. Select an output format and enter a filename. The result can be up to 30 minutes long.
4. Click **Spojiť skladby** (merge tracks). The download starts when processing finishes.

## 🔐 Service access

Studio has no built-in authentication. Anyone who can reach `POST /api/merge` can run audio jobs. For private use, protect the whole hostname including the API with [Cloudflare Access](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/) or another access control service. Restrict direct access to the origin and port 3110 as well.

## 📱 Install with Chrome on Android

Open [Studio](https://studio.ibasterisk.eu/) and tap **Nainštalovať Studio** when the button appears. You can also use **⋮ → Add to Home screen → Install**. The app opens in its own window. Merging tracks still requires a server connection and.

## 🛠️ For administrators

### First launch with Docker Compose

Optionally copy `.env.example` to `.env` to configure the bind address. Preserve any existing `.env` file. Prepare the working directory and start the service.

```bash
sudo install -d -m 700 -o 10001 -g 10001 .audio-work
docker compose up -d --build --wait
```

Open [local Studio](http://127.0.0.1:3110). For remote access, configure `STUDIO_BIND_IP` in `.env` and use an HTTPS reverse proxy.
