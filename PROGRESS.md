# PROGRESS — news-image-20261203 (region grid)

## Build log

- 2026-12-04 ~10:50 WIB — Kit diunduh + diekstrak
  (`kit-news-image-20261203.tar.gz`, gzip valid); RULES.txt +
  competition.yaml dibaca penuh. Bounty: rangkum berita dunia Kamis
  3 Des 2026 dalam 1 gambar 1024x1024, <= 1 MiB; juri AI pairwise
  (z-ai/glm-5.3-flash); hadiah $100 (1st $20 ... 50th $1.20);
  tutup 5 Des 07:00 WIB.
- 2026-12-04 ~10:55 WIB — Resep edisi 29 Nov v3 dibaca (main.py +
  README + PROGRESS.md) sebagai referensi desain saja; main.py edisi
  ini ditulis FRESH di sesi ini (font sebagai baris bit integer,
  struktur Canvas/PNG berbeda, data peta dalam format span ringkas).
- 2026-12-04 ~10:55-11:15 WIB — Riset berita 3 Des 2026: Just Security
  Early Edition 3 Des, newsbyagents 3 Des, 10things 3 Des + pencarian
  verifikasi (Nepal 3.915 dikonfirmasi AP/Reuters tanggal 3 Des;
  Buffett dipastikan meninggal 2 Des — DITOLAK).
- 2026-12-04 ~11:20 WIB — `main.py` ditulis fresh (pure stdlib: font
  bitmap 5x7 sendiri, primitif gambar sendiri, encoder PNG sendiri,
  peta dunia bertitik). 41 berita, 10 region, lead serangan drone ke
  mal Kyiv. Skill ditulis di
  `~/workspace/makefun/skills/news-image-20261203-skill.md`.
- Visual round 1: poster utuh bagus; titik peta 3x3 terlalu samar.
- Visual round 2: titik peta 4x4 — benua lebih terbaca, semua 41
  cerita di dalam kotak, pin 1-10 terbaca; downscale 300 px: masthead,
  judul lead, header region + judul cerita tetap terbaca.

## Stories — 41 total (1 lead feature + 10 regions x 4)

LEAD: Russian drone hits Kyiv shopping mall, at least 4 dead on third
day of strikes — daytime drone hit the Oasis mall in Obolon; 30+
hurt; German embassy front damaged the day before (BBC/AP).

1. MIDDLE EAST (4): Tanker hits mine in Hormuz, burns; Houthi debris
   hits Riyadh tower, 4 hurt; Houthi strike kills Syria navy chief;
   Gaza force: 500 troops within 60 days.
2. UKRAINE & E. EUROPE (4): Germany summons Russia envoy; Ukraine
   hits Taneco refinery; Russia hits two cargo ships in Black Sea;
   EU to curb Russian visas.
3. WESTERN EUROPE (4): Denmark joins France nuclear pact; Nobel Peace
   chief removed; France charges Assad aide over sarin; UK to ban
   ransom payments.
4. AFRICA (4): UAE quits Sudan peace group; UN warns of famine in
   three states; 1,700 flee DR Congo fighting; fire hurts 7 US
   deportees in Bangui.
5. SOUTH ASIA (4): Nepal: 3,915 flood missing declared dead; India
   backs 850-seat parliament; French woman killed by elephant; ADB
   lends Bangladesh $350M for schools.
6. EAST ASIA (4): Kim ends three-day China visit; China flies patrols
   near Japan; Japan rejects China sea claims; China unveils stealth
   fighter.
7. SE ASIA & OCEANIA (4): 38 dead in Papua unrest; PNG rejects
   Bougainville statehood; M5.3 quake shakes Queensland coast;
   Malaysia clears ex-PM Muhyiddin.
8. NORTH AMERICA (4): Huang grilled in Senate over China; Trump signs
   energy permitting law; US jobless claims lowest since 1969;
   world's biggest wildlife bridge opens.
9. LATIN AMERICA (4): Gonzalez returns to Caracas; Brazil enacts
   security overhaul; Haiti force retakes power plant; Baja floods
   force evacuations.
10. GLOBAL: MARKETS, TECH & SPORT (4): November first month past 2C;
    El Nino strongest since 1950; Google launches Gemini 4 Live;
    Bad Bunny tops Spotify Wrapped again.

## Date-check audit

- 41/41 stories happened or were first reported Thu 3 Dec 2026.
- 8 candidates REJECTED on date grounds: Warren Buffett died 2 Dec
  (announced Tue evening — the tempting lead, rejected); Epstein
  Files bill passed Senate 2 Dec; Supreme Court gun arguments 2 Dec;
  Senegal boat toll reported 2 Dec; Zelenskyy air-defence appeal
  2 Dec; UBL Treasury cut-off 2 Dec; Myanmar wedding strike reported
  4 Dec; Asha de Vos honour 2 Dec.
- Death toll discipline: Kyiv mall "at least 4" (Klitschko via BBC,
  morning figure) — later reports said 5; "at least 4" stays true.
- Sources: AP, Reuters, BBC, The Guardian, Al Jazeera, AFP, CNBC,
  CNN, WMO, Copernicus.

## Test results

- Determinism 2x: PASS — 2 renders in fresh dirs, identical sha256
  `68eebc9d2e5d380fb21c2ad4785158479373317f358f796fad6164901543ff6e`
- Clean-room 1x: PASS — main.py copied alone to an empty dir, same
  sha256 `68eebc9d2e5d380fb21c2ad4785158479373317f358f796fad6164901543ff6e`
- Visual 2 rounds: PASS — round 1 found map dots too faint (3x3 ->
  4x4, darker continents); round 2 full poster + 300 px downscale:
  all 41 stories inside their boxes, no overflow, map + 10 pins
  legible, footer audit complete, titles legible at 300 px.
- Gate 1x: PASS — 43,861 bytes (<= 1,048,576), 1024x1024, valid PNG
  magic, all 3 chunks CRC-valid, IDAT decompresses to the exact
  expected size (3,146,752 bytes).

## Files

- `main.py` — pure-stdlib renderer (5x7 bitmap font, PNG encoder).
- `entry.png` — rendered poster (reference copy; `main.py` redraws it).
- `README.md`, `PROGRESS.md`, `LICENSE`, `.gitignore`,
  `.makefun/owner.json`.

## Status

- BUILD + TES LOKAL SELESAI. TIDAK di-push, TIDAK di-submit (sesuai
  tugas). Siap untuk Loop EVAL + submit oleh parent agent.
