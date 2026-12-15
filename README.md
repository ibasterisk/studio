# 🎵 iBasterisk Audio Studio

[![Slovenčina](images/sk.png)](README.md) | [![English](images/en.png)](README_EN.md)

[Otvoriť Studio](https://studio.ibasterisk.eu/) · [Rozcestník iBasterisk](https://ibasterisk.eu/)

Spojte viac skladieb do jedného súboru MP3, WAV alebo FLAC. Pred spojením si môžete skladby vypočuť a zmeniť ich poradie.

## Ako spojiť skladby

1. Vyberte 2 až 20 súborov vo formáte MP3, WAV, FLAC, AAC, OGG alebo M4A. Spolu môžu mať najviac 99 MiB.
2. Skontrolujte zoznam a poradie. Ak Studio niektorý súbor odmietlo, v stave spracovania nájdete dôvod.
3. Vyberte výstupný formát a zadajte názov súboru. Výsledok môže trvať najviac 30 minút.
4. Kliknite na **Spojiť skladby**. Po dokončení sa spustí sťahovanie.

## 🔐 Prístup k službe

Studio nemá vlastné prihlasovanie. Každý, kto má prístup k `POST /api/merge`, môže spustiť spracovanie zvuku. Ak má byť služba súkromná, chráňte celú doménu vrátane API cez [Cloudflare Access](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/) alebo inú službu na riadenie prístupu. Obmedzte aj priamy prístup k serveru a portu 3110.

## 📱 Inštalácia v Chrome na Androide

Otvorte [Studio](https://studio.ibasterisk.eu/) a klepnite na **Nainštalovať Studio**, keď sa tlačidlo zobrazí. Môžete použiť aj ponuku **⋮ → Pridať na plochu → Inštalovať**. Aplikácia sa otvorí v samostatnom okne. Na spájanie skladieb aj po inštalácii potrebujete pripojenie k serveru.

## 🛠️ Pre správcu

### Prvé spustenie cez Docker Compose

Voliteľne skopírujte `.env.example` do `.env` a nastavte adresu servera. Existujúci súbor `.env` zachovajte. Pripravte pracovný adresár a spustite službu.

```bash
sudo install -d -m 700 -o 10001 -g 10001 .audio-work
docker compose up -d --build --wait
```

Otvorte [lokálne Studio](http://127.0.0.1:3110). Pre vzdialený prístup nastavte `STUDIO_BIND_IP` v súbore `.env` a použite reverzný proxy server s HTTPS.
