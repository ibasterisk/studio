# iBasterisk Audio Studio

Webová aplikácia na spájanie skladieb do MP3, WAV alebo FLAC.

## Spustenie

1. Skopírujte `.env.example` do `.env` a nastavte náhodný `AUDIO_API_TOKEN` vygenerovaný napríklad cez `openssl rand -hex 32`.
2. Vytvorte pracovný adresár príkazom `sudo install -d -m 700 -o 10001 -g 10001 .audio-work`.
3. Spustite `docker compose up -d --build` a otvorte http://127.0.0.1:3110.

Pre vzdialený prístup nastavte STUDIO_BIND_IP a použite HTTPS reverzný proxy server. Token zadávajte iba cez HTTPS alebo na localhost.

## Inštalácia v Chrome na Androide

Otvorte Studio cez HTTPS. Keď Chrome ponúkne inštaláciu, klepnite na **Nainštalovať Studio** a potvrďte ju. Môžete použiť aj ponuku ⋮ → Pridať na plochu → Inštalovať. Aplikácia sa otvorí v samostatnom okne. Spracovanie zvuku vyžaduje pripojenie k serveru.
