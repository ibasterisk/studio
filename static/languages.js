"use strict";

let language = "sk";
try {
    if (localStorage.getItem("studio.language") === "en") language = "en";
} catch {}

function localize(sk, en) {
    return language === "en" ? en : sk;
}

// Keep the original API response intact, including errors received in English.
const phrases = [
    ["Pripravené na spracovanie.", "Ready to merge."],
    ["Prehliadač nemusí podporovať prehrávanie tohto formátu.", "Your browser may not support playback of this format."],
    ["Overenie sa nepodarilo. Skontrolujte pripojenie a skúste to znova.", "Verification failed. Check your connection and try again."],
    ["Čakám na overenie Cloudflare…", "Waiting for Cloudflare verification…"],
    ["Prehrať skladbu", "Play track"],
    ["Posunúť nahor", "Move up"],
    ["Posunúť nadol", "Move down"],
    ["Odstrániť skladbu", "Remove track"],
    ["Vyberte aspoň dve skladby.", "Select at least two tracks."],
    ["Zoznam upravený. Spájanie spustíte tlačidlom Spojiť skladby.", "List updated. Select Merge tracks to start."],
    ["nepodporovaná prípona", "unsupported file extension"],
    ["prázdny súbor (0 B)", "empty file (0 B)"],
    ["už je vybraných 50 skladieb", "50 tracks already selected"],
    ["Skladby pripravené na spracovanie.", "Tracks ready to merge."],
    ["Zoznam skladieb bol vymazaný.", "Track list cleared."],
    ["Overujem prístup pred nahrávaním…", "Checking access before upload…"],
    ["Overenie zlyhalo. Skúste to znova.", "Verification failed. Try again."],
    ["Overenie sa nepodarilo. Nahrávanie sa nespustilo.", "Verification failed. Upload did not start."],
    ["Nahrávam zvukové súbory...", "Uploading audio files…"],
    ["Skladby odoslané. Čakám na výsledok zo servera…", "Tracks uploaded. Waiting for the server to finish…"],
    ["Chyba spojenia so serverom.", "Could not connect to the server."],
    ["Časový limit vypršal.", "The request timed out."],
    ["Požiadavka bola prerušená.", "Request cancelled."],
    ["Nahrávanie sa nespustilo. Skúste to znova.", "Upload did not start. Try again."],
    ["Overenie nie je nakonfigurované.", "Verification is not configured."],
    ["Dokončite overenie Cloudflare.", "Complete Cloudflare verification."],
    ["Cloudflare je dočasne nedostupný. Skúste to znova.", "Cloudflare is temporarily unavailable. Try again."],
    ["Neplatná odpoveď Cloudflare.", "Invalid response from Cloudflare."],
    ["Overenie zlyhalo alebo vypršalo. Skúste to znova.", "Verification failed or expired. Try again."],
    ["Studio práve spracúva inú úlohu. Skúste to o chvíľu.", "Studio is processing another job. Try again shortly."],
    ["Studio je zaneprázdnené. Skúste to neskôr.", "Studio is busy. Try again later."],
    ["Platnosť nahrávania vypršala. Skúste to znova.", "Upload permission expired. Try again."],
    ["Vyberte 2 až 50 skladieb.", "Select 2 to 50 tracks."],
    ["Skladby spolu presahujú 500 MiB.", "The tracks exceed 500 MiB in total."],
    ["Výsledok presahuje 120 minút. Vyberte menej skladieb.", "The output exceeds 120 minutes. Select fewer tracks."],
    ["Prekročený limit nahrávania.", "Upload limit exceeded"],
    ["Neočakávaný obsah požiadavky.", "Unexpected request body"],
    ["Chýba veľkosť požiadavky.", "Content-Length required"],
    ["Studio je zaneprázdnené.", "Audio Studio is busy"],
    ["Nepodporovaný výstupný formát.", "Unsupported output format"],
    ["Neplatný dátový tok.", "Invalid bitrate"],
    ["Nepodporovaný dátový tok.", "Unsupported bitrate"],
    ["Nepodporovaný vstupný formát.", "Unsupported input format"],
    ["Prázdny zvukový súbor.", "Empty audio file"],
    ["Neplatná dĺžka výstupu.", "Invalid output duration"],
    ["Čas na spracovanie vypršal.", "Processing timeout"],
    ["Neplatný alebo poškodený zvukový súbor.", "Invalid or damaged audio file"],
    ["Spracovanie zvuku zlyhalo.", "Audio processing failed"]
];

function translate(text) {
    const pair = phrases.find(entry => entry.includes(text));
    return pair ? localize(...pair) : text;
}
