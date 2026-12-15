# 🎵 iBasterisk Audio Studio

[![Slovenčina](images/sk.png)](README.md) | [![English](images/en.png)](README_EN.md)

[Otvoriť Studio](https://studio.ibasterisk.eu/) · [Rozcestník iBasterisk](https://ibasterisk.eu/)

Spojte viac skladieb do jedného súboru MP3, WAV alebo FLAC. Pred spojením si môžete skladby vypočuť a zmeniť ich poradie.

![🎵 iBasterisk Audio Studio](images/preview.jpg)

*Na snímke je Studio s limitom 750 MiB. Verzia v tomto repozitári podporuje 500 MiB.*

V hlavičke si vyberte **SK** alebo **EN**. Prehliadač si jazyk zapamätá. Pri prepnutí zostanú vybrané skladby, ich poradie a vlastný názov súboru zachované.

## 🐳 Inštalácia na vlastný server

Na Linuxe potrebujete Git, Docker s príkazom `docker compose`, Bash, Python 3, curl a prístup k sudo. Pre vlastnú doménu pripravte DNS, HTTPS cez reverzný proxy server a widget Cloudflare Turnstile.

### 1. Stiahnite Studio

Na čítanie verejného repozitára nepotrebujete token. Nasledujúce príkazy sú pre novú inštaláciu. Pri aktualizácii zachovajte existujúci `.env`.

```bash
git clone https://github.com/ibasterisk/studio.git
cd studio
cp -n .env.example .env
```

### 2. Nastavte vlastnú doménu a Turnstile

- Vo widgete Turnstile povoľte svoj názov hosta, napríklad `studio.example.com`.
- V súbore `.env` nastavte `TURNSTILE_HOSTNAME=studio.example.com` podľa svojej domény, bez `https://` a cesty. Ak proxy beží priamo na tom istom hostiteľovi, ponechajte `STUDIO_BIND_IP=127.0.0.1` a smerujte ho na `http://127.0.0.1:3110`.
- V súbore `studio.html` nahraďte hodnotu pri `sitekey:` verejným **Site Key** svojho widgetu. **Secret Key** zadáte až na skrytú výzvu skriptu. Do HTML ani do Gitu nepatrí.

### 3. Spustite Studio

Prvý príkaz vytvorí pracovný adresár pre používateľa kontajnera. Skript uloží tajný kľúč do `.env`, zostaví a spustí službu a otestuje odmietnutie požiadavky bez overenia.

```bash
sudo install -d -m 700 -o 10001 -g 10001 .audio-work
bash setup-turnstile.sh
```

### 4. Overte spustenie na serveri

```bash
sudo docker compose ps
curl -fsS http://127.0.0.1:3110/health
```

Pri predvolenej adrese očakávajte stav `healthy` a odpoveď `{"status":"healthy"}`. Potom otvorte vlastnú HTTPS adresu a skúste spojiť dve krátke skladby. Tak overíte aj Turnstile a stiahnutie výsledku. Pri problémoch použite `sudo docker compose logs --tail=50 audio-studio`.

## Ako spojiť skladby

1. Vyberte 2 až 50 súborov vo formáte MP3, WAV, FLAC, AAC, OGG alebo M4A. Spolu môžu mať najviac 500 MiB.
2. Skontrolujte zoznam a poradie. Ak Studio niektorý súbor odmietlo, v stave spracovania nájdete dôvod.
3. Vyberte výstupný formát a zadajte názov súboru. Výsledok môže trvať najviac 120 minút.
4. Počkajte na overenie Cloudflare Turnstile nad tlačidlom **Spojiť skladby**. Ak sa zobrazí výzva, potvrďte ju. Kliknutím na tlačidlo spustíte spracovanie a po dokončení sa výsledok stiahne.

## 🔐 Cloudflare Turnstile

Studio je verejné. Turnstile pomáha obmedziť automatizované požiadavky. Server pred spojením skladieb overí odpoveď cez Cloudflare Siteverify vrátane domény a akcie `merge`. Pri chybe overenia sa spracovanie nespustí. Pre prístup iba vybraných ľudí nastavte aj Cloudflare Access.

## 📱 Inštalácia v Chrome na Androide

Otvorte [Studio](https://studio.ibasterisk.eu/) a klepnite na **Nainštalovať Studio**, keď sa tlačidlo zobrazí. Môžete použiť aj ponuku **⋮ → Pridať na plochu → Inštalovať**. Aplikácia sa otvorí v samostatnom okne. Na spájanie skladieb aj po inštalácii potrebujete pripojenie k serveru.

## 🛠️ Pre správcu

Kontajner má limit 2 GiB RAM a spracúva jednu úlohu naraz. Server overí Turnstile ešte pred nahrávaním a vydá jednorazové povolenie na 60 minút. Pre Nginx nastavte v bloku domény `client_max_body_size 501m;` a `proxy_read_timeout 1500s;`. Jeden MiB je rezerva na údaje formulára. Skontrolujte aj limity ďalších proxy serverov. Pri dvojhodinovom WAV môže mať výsledok približne 1,2 GiB.
