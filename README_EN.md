# 🎵 iBasterisk Audio Studio

[![Slovenčina](images/sk.png)](README.md) | [![English](images/en.png)](README_EN.md)

[Open Studio](https://studio.ibasterisk.eu/) · [iBasterisk Hub](https://ibasterisk.eu/)

Combine multiple tracks into one MP3, WAV or FLAC file. Preview and reorder tracks before merging them.

![🎵 iBasterisk Audio Studio](images/preview.jpg)

*The screenshot shows Studio with a 750 MiB limit. The version in this repository supports 500 MiB.*

Select **SK** or **EN** in the header. Your browser remembers the language. Switching languages keeps your tracks, their order and your custom file name.

## 🐳 Install on your own server

On Linux, you need Git, Docker with `docker compose`, Bash, Python 3, curl and sudo access. Prepare DNS, an HTTPS reverse proxy and a Cloudflare Turnstile widget for your domain.

### 1. Download Studio

Cloning this public repository requires no token. These commands are for a fresh installation. Keep your existing `.env` when upgrading.

```bash
git clone https://github.com/ibasterisk/studio.git
cd studio
cp -n .env.example .env
```

### 2. Configure your domain and Turnstile

- Allow your hostname, for example `studio.example.com`, in the Turnstile widget.
- In `.env`, set `TURNSTILE_HOSTNAME=studio.example.com` using your own hostname without `https://` or a path. If your proxy runs directly on the same host, keep `STUDIO_BIND_IP=127.0.0.1` and forward requests to `http://127.0.0.1:3110`.
- In `studio.html`, replace the value of `sitekey:` with your widget’s public **Site Key**. Enter the matching **Secret Key** only at the script’s hidden prompt. Keep it out of HTML and Git.

### 3. Start Studio

The first command creates the container user’s working directory. The script saves the secret in `.env`, builds and starts the service and tests rejection of an unverified request.

```bash
sudo install -d -m 700 -o 10001 -g 10001 .audio-work
bash setup-turnstile.sh
```

### 4. Verify startup on the server

```bash
sudo docker compose ps
curl -fsS http://127.0.0.1:3110/health
```

With the default bind address, expect `healthy` and a response of `{"status":"healthy"}`. Then open your HTTPS site and merge two short tracks to verify Turnstile and the download. To troubleshoot, run `sudo docker compose logs --tail=50 audio-studio`.

## How to merge tracks

1. Choose 2 to 50 MP3, WAV, FLAC, AAC, OGG or M4A files, up to 500 MiB in total.
2. Check the list and playback order. If Studio rejected a file, the processing status explains why.
3. Select an output format and enter a filename. The result can be up to 120 minutes long.
4. Wait for Cloudflare Turnstile above **Spojiť skladby** (merge tracks). Complete the challenge if prompted. Click the button to merge your tracks and download the result.

## 🔐 Cloudflare Turnstile

Studio is public. Turnstile helps limit automated requests. Before merging, the server verifies the response with Cloudflare Siteverify, including the hostname and the `merge` action. Processing stops if verification fails. To restrict access to specific people, add Cloudflare Access.

## 📱 Install with Chrome on Android

Open [Studio](https://studio.ibasterisk.eu/) and tap **Nainštalovať Studio** when the button appears. You can also use **⋮ → Add to Home screen → Install**. The app opens in its own window. Merging tracks still requires a server connection and.

## 🛠️ For administrators

The container is limited to 2 GiB RAM and processes one job at a time. The server verifies Turnstile before upload and issues a single-use grant valid for 60 minutes. Set `client_max_body_size 501m;` and `proxy_read_timeout 1500s;` in the Nginx server block. One MiB is reserved for form data. Check any upstream proxy limits too. A two-hour WAV download can reach about 1.2 GiB.
