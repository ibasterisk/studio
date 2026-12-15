# 🎵 iBasterisk Audio Studio

[![Slovenčina](images/sk.png)](README.md) | [![English](images/en.png)](README_EN.md)

[Otvoriť Studio](https://studio.ibasterisk.eu/) · [Rozcestník iBasterisk](https://ibasterisk.eu/)

Spojte viac skladieb do jedného súboru MP3, WAV alebo FLAC. Pred spojením si môžete skladby vypočuť a zmeniť ich poradie.

## Ako spojiť skladby

1. Vyberte 2 až 20 súborov vo formáte MP3, WAV, FLAC, AAC, OGG alebo M4A. Spolu môžu mať najviac 99 MiB.
2. Skontrolujte zoznam a poradie. Ak Studio niektorý súbor odmietlo, v stave spracovania nájdete dôvod.
3. Vyberte výstupný formát a zadajte názov súboru. Výsledok môže trvať najviac 30 minút.
4. Do poľa **Bezpečnostný token** vložte token od správcu tejto inštalácie. Kliknite na **Spojiť skladby**. Po dokončení sa spustí sťahovanie.

## 🔐 Ako funguje bezpečnostný token

Stránku môže otvoriť každý. **Na spájanie skladieb na serveri potrebujete spoločný prístupový kľúč.** Ak ho nemáte, požiadajte správcu o súkromné odovzdanie. Každý, kto kľúč pozná, môže spúšťať spracovanie. Studio nemá osobné účty ani automatické vypršanie tokenu.

Pri kliknutí na **Spojiť skladby** prehliadač odošle skladby na server a token vloží do HTTP hlavičky `X-Audio-Token` požiadavky `POST /api/merge`. Server ho pred spracovaním porovná s hodnotou `AUDIO_API_TOKEN` pomocou `secrets.compare_digest`. Studio token nepridáva do URL ani ho neukladá do lokálneho úložiska prehliadača.

| Hlásenie | Ako postupovať |
| --- | --- |
| Zadajte bezpečnostný token | Pole je prázdne. Vložte token, aby prehliadač mohol odoslať požiadavku. |
| Unauthorized (401) | Server token odmietol. Skontrolujte, či máte aktuálny token pre túto inštaláciu. |
| Audio Studio is busy (409) | Server práve spracúva inú úlohu. Skúste to o chvíľu. |

Token zadávajte iba cez HTTPS alebo na localhost. Nezverejňujte ho v snímkach obrazovky, hláseniach chýb ani v Gite. Na zdieľanom zariadení po práci vymažte pole a zatvorte kartu.

## 📱 Inštalácia v Chrome na Androide

Otvorte [Studio](https://studio.ibasterisk.eu/) a klepnite na **Nainštalovať Studio**, keď sa tlačidlo zobrazí. Môžete použiť aj ponuku **⋮ → Pridať na plochu → Inštalovať**. Aplikácia sa otvorí v samostatnom okne. Na spájanie skladieb aj po inštalácii potrebujete pripojenie k serveru a token.

## 🛠️ Pre správcu

### Prvé spustenie cez Docker Compose

**Pred spustením vyplňte `AUDIO_API_TOKEN`.** Prázdna hodnota v šablóne môže umožniť spracovanie aj bez hlavičky s tokenom. Ak už máte súbor `.env`, zachovajte ho.

1. Pri novej inštalácii vytvorte súbor príkazom `install -m 600 .env.example .env`.
2. V súkromnom termináli spustite `openssl rand -hex 32`. Vygenerovanú hodnotu vložte za `AUDIO_API_TOKEN=` v súbore `.env`. Uložte ju do správcu hesiel. Do Gitu patrí iba prázdna šablóna `.env.example`.
3. Pripravte pracovný adresár a spustite službu.

```bash
sudo install -d -m 700 -o 10001 -g 10001 .audio-work
docker compose up -d --build --wait
```

Otvorte [lokálne Studio](http://127.0.0.1:3110). Pre vzdialený prístup nastavte `STUDIO_BIND_IP` v súbore `.env` a použite reverzný proxy server s HTTPS.

### Výmena tokenu

Ak token unikol alebo chcete odobrať prístup, vygenerujte novú hodnotu, nahraďte `AUDIO_API_TOKEN` v `.env` a po dokončení rozpracovaných úloh vytvorte kontajner znova.

```bash
docker compose up -d --force-recreate --wait audio-studio
```

Po výmene starý token prestane fungovať všetkým používateľom. Nový token odovzdajte súkromne iba tým, ktorí majú mať prístup.
