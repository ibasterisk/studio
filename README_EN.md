# 🎵 iBasterisk Audio Studio

[![Slovenčina](images/sk.png)](README.md) | [![English](images/en.png)](README_EN.md)

[Open Studio](https://studio.ibasterisk.eu/) · [iBasterisk Hub](https://ibasterisk.eu/)

Combine multiple tracks into one MP3, WAV or FLAC file. Preview and reorder tracks before merging them.

![🎵 iBasterisk Audio Studio](images/preview.jpg)

*The screenshot shows Studio with a 750 MiB limit. The version in this repository supports 500 MiB.*

Select **SK** or **EN** in the header. Your browser remembers the language. Switching languages keeps your tracks, their order and your custom file name.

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

### Deploy with Turnstile

Allow `studio.ibasterisk.eu` in Cloudflare Turnstile. For another domain, set `TURNSTILE_HOSTNAME` in `.env` and update the public `sitekey` in `studio.html`. For a new installation, copy `.env.example` to `.env`, configure `STUDIO_BIND_IP` and set up HTTPS. Preserve any existing `.env` file.

The script privately prompts for the same widget’s **Secret Key**, saves it in the local `.env`, deploys the container and checks that requests without proof are rejected. Keep the secret private.

```bash
sudo install -d -m 700 -o 10001 -g 10001 .audio-work
bash setup-turnstile.sh
```
