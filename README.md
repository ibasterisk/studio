# 🎵 iBasterisk Audio Studio

[![Slovenčina](images/sk.png)](README.md) | [![English](images/en.png)](README_EN.md)

[Otvoriť Studio](https://studio.ibasterisk.eu/) · [Rozcestník iBasterisk](https://ibasterisk.eu/)

Spojte viac skladieb do jedného súboru MP3, WAV alebo FLAC. Pred spojením si môžete skladby vypočuť a zmeniť ich poradie.

![🎵 iBasterisk Audio Studio](images/preview.jpg)

*Na snímke je Studio s limitom 750 MiB. Verzia v tomto repozitári podporuje 500 MiB.*

V hlavičke si vyberte **SK** alebo **EN**. Prehliadač si jazyk zapamätá. Pri prepnutí zostanú vybrané skladby, ich poradie a vlastný názov súboru zachované.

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

### Nasadenie s Turnstile

V Cloudflare Turnstile povoľte `studio.ibasterisk.eu`. Pre inú doménu nastavte `TURNSTILE_HOSTNAME` v `.env` a upravte verejný `sitekey` v `studio.html`. Pri novej inštalácii skopírujte `.env.example` do `.env`, nastavte `STUDIO_BIND_IP` a pripravte HTTPS. Existujúci súbor `.env` zachovajte.

Skript si v termináli vypýta **Secret Key** toho istého widgetu, uloží ho do lokálneho `.env`, nasadí kontajner a overí odmietnutie požiadavky bez potvrdenia. Tajný kľúč nezverejňujte.

```bash
sudo install -d -m 700 -o 10001 -g 10001 .audio-work
bash setup-turnstile.sh
```
