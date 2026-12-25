<div align="center">

<img src="assets/icon.svg" alt="Logo SearchIT" width="160" height="160">

# SearchIT

**Mencari Informasi Menggunakan AI**

<p>
<a href="README.md"><img src="https://img.shields.io/badge/Bahasa_Indonesia-ce1126?style=for-the-badge" alt="Bahasa Indonesia (halaman ini)"></a>
<a href="README.en.md"><img src="https://img.shields.io/badge/English-6b7280?style=for-the-badge" alt="Read in English"></a>
</p>

<p>
<a href="#lisensi-dan-kredit"><img src="https://img.shields.io/badge/license-MIT_%2B_CC_BY_4.0-blue" alt="Lisensi MIT dan CC BY 4.0"></a>
<img src="https://img.shields.io/badge/Claude_Code-plugin-D97757" alt="Plugin Claude Code">
<img src="https://img.shields.io/badge/Agent_Skills-10-333333" alt="10 skill">
<img src="https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white" alt="Python 3.12 ke atas">
</p>

[Fitur](#fitur) · [Cara Kerja](#cara-kerja) · [Mulai Cepat](#mulai-cepat) · [Contoh Pemakaian](#contoh-pemakaian) · [Dokumentasi](#dokumentasi)

</div>

SearchIT adalah plugin open-source untuk Claude Code yang berisi 10 skill untuk riset dan recon. Anda cukup menulis topik atau nama perusahaan dengan bahasa biasa, lalu agent AI mencari pembahasan dari sekitar 30 hari terakhir di Reddit, X, YouTube, TikTok, Hacker News, GitHub, Polymarket, dan sumber lain, kemudian merangkumnya lengkap dengan link. Untuk domain milik Anda sendiri atau yang sudah berizin, skill recon membantu memetakan aset yang terlihat dari internet dan menilai risikonya.

> [!WARNING]
> **Recon hanya untuk target yang berizin.** Gunakan skill recon hanya pada domain dan sistem milik Anda, atau yang pemiliknya sudah memberi izin tertulis. Menguji sistem tanpa izin melanggar hukum. Baca [batasan pemakaiannya](docs/recon/README.md#authorization) sebelum memakai.

<div align="center">
<img src="assets/banner.png" alt="SearchIT: riset topik, jejak publik perusahaan, dan recon berizin" width="90%">
</div>

## Fitur

| | Fitur | Yang Anda dapatkan |
|---|---|---|
| 🔎 | **Riset topik** | [`searchit-research`](skills/searchit-research/SKILL.md) mencari di banyak sumber sekaligus, menyatukan pembahasan yang sama, lalu menulis rangkuman dengan link ke sumber aslinya. |
| 📊 | **Peringkat hasil** | Skor tiap hasil terutama ditentukan oleh relevansinya dengan topik, ditambah engagement dan kebaruan. Jumlah upvote, like, view, atau komentar ikut ditampilkan. |
| 🆚 | **Perbandingan dan tren** | Tulis `A vs B` untuk mendapat tabel perbandingan, atau tanyakan apa yang sedang ramai di suatu bidang untuk mendapat daftar topiknya. |
| 🏢 | **Riset perusahaan** | Selain pembahasan publik, skill riset membaca halaman karier perusahaan itu dan pengajuan paten terbarunya di AS, tanpa API key. |
| 👣 | **Passive Footprint** | Saat Anda mengecek vendor atau menanyakan keamanan sebuah perusahaan, riset bisa menambahkan [bagian ini](skills/searchit-research/references/company-footprint.md): apakah domain emailnya bisa dipalsukan (dari MX, SPF, dan DMARC) dan hostname apa saja yang tercatat di log certificate transparency. Datanya hanya diambil dari DNS resolver publik dan crt.sh, bukan dari sistem perusahaan itu. |
| 🧭 | **Metode dan bahan recon** | [`osint-methodology`](skills/osint-methodology/README.md) mengatur tahapan, prioritas, dan penilaian temuan. [`offensive-osint`](skills/offensive-osint/README.md) berisi wordlist, dork, pola regex untuk secret, dan contoh command. |
| 🗺️ | **Attack surface organisasi** | [`org-attack-surface`](skills/org-attack-surface/README.md) menelusuri dari badan hukum ke anak perusahaan, domain, dan blok IP miliknya, lengkap dengan tingkat keyakinan kepemilikannya. |
| ✉️ | **Keamanan email domain** | [`email-domain-security`](skills/email-domain-security/README.md) menyimpulkan apakah sebuah domain bisa dipalsukan sebagai pengirim email dan memeriksa risiko pada rantai `include` SPF, cukup dari record DNS. |
| ☁️ | **Cloud dan SaaS** | [`cloud-saas-exposure`](skills/cloud-saas-exposure/README.md) mencari bucket S3, GCS, dan Azure yang terbuka, risiko dependency confusion di npm dan PyPI, serta layanan Kubernetes dan CI yang terekspos. |
| 🪪 | **Identity provider** | [`identity-provider-recon`](skills/identity-provider-recon/README.md) mengenali tenant dan federasi Microsoft Entra, Okta, ADFS, dan Google Workspace. Skill ini bisa memeriksa apakah sebuah akun ada, dan pemeriksaan itu tercatat di log target. Password asli tidak pernah ditebak atau dikirim. |
| 💰 | **Skor risiko** | [`exposure-risk-quantification`](skills/exposure-risk-quantification/README.md) mengubah temuan menjadi skor 0–100, nilai A–F, perkiraan kerugian dalam dolar, dan ringkasan satu halaman untuk manajemen. |
| 🔁 | **Pemantauan berkala** | [`continuous-exposure-monitoring`](skills/continuous-exposure-monitoring/README.md) berisi cara menjadwalkan scan ulang, membandingkan hasilnya, dan mengirim notifikasi saat temuan baru melewati batas severity yang Anda tentukan. |
| 🤖 | **Autopilot** | [`osint-autopilot`](skills/osint-autopilot/README.md) menjalankan recon dari awal sampai workbook Excel. Prosesnya mencakup scan port dan pencarian path di target, jadi jalankan hanya pada target yang berizin. Skill ini berhenti sebelum eksploitasi aktif dan sebelum menyentuh domain di luar ruang lingkup. |

<details>
<summary><b>Sumber riset dan yang dibutuhkan</b></summary>

| Sumber | Yang dibutuhkan | Biaya |
|---|---|---|
| Reddit, Hacker News, Polymarket, GitHub, web | Tidak ada | Gratis |
| Halaman karier dan paten AS (topik perusahaan), StockTwits (topik saham dan kripto) | Tidak ada | Gratis |
| YouTube dan podcast | `yt-dlp` | Gratis |
| arXiv, Techmeme, Digg, News RSS, Yahoo Finance | CLI yang dipasang saat setup pertama | Gratis |
| X | Cookie browser yang sudah login ke X (di Windows dan Linux hanya Firefox), atau `X_BEARER_TOKEN`, `XAI_API_KEY`, atau `XQUIK_API_KEY` | Gratis lewat cookie, berbayar lewat API key |
| TikTok dan Instagram | `SCRAPECREATORS_API_KEY`. Tanpa key memakai `yt-dlp` dengan hasil lebih sedikit | 10.000 panggilan pertama gratis, lalu berbayar |
| Threads, Pinterest, LinkedIn, Meta Ads, Telegram | `SCRAPECREATORS_API_KEY`, lalu diaktifkan | 10.000 panggilan pertama gratis, lalu berbayar |
| Bluesky dan Truth Social | App password Bluesky atau `TRUTHSOCIAL_TOKEN` | Gratis |
| Amazon | `TREG_API_KEY` atau CLI Bright Data | Berbayar |
| Perplexity | `PERPLEXITY_API_KEY` atau `OPENROUTER_API_KEY`, lalu diaktifkan | Berbayar |
| dev.to, V2EX, Juejin, Bilibili, Douyin, Weibo, Zhihu, DripStack, Trendshift | Diaktifkan lewat `INCLUDE_SOURCES` | Gratis |

Beberapa sumber punya pilihan lain. Daftar lengkap beserta pengaturannya ada di [CONFIGURATION.md](CONFIGURATION.md#source-requirements).

</details>

## Cara Kerja

```mermaid
flowchart LR
    U([Anda]) --> A[Agent AI]
    A --> R[Skill riset]
    A --> C[Skill recon]
    R --> S[(Sumber publik)]
    R --> F[Passive Footprint]
    C --> T[Target yang berizin]
    S --> L[Rangkuman dan laporan]
    F --> L
    T --> L
```

1. **Tulis permintaan.** Sebutkan topik, perusahaan, atau domain yang ingin Anda ketahui.
2. **Agent memilih skill.** Pertanyaan tentang topik memakai skill riset, sedangkan pemeriksaan domain memakai skill recon. Kalau izin untuk target recon belum jelas, agent menanyakannya lebih dulu.
3. **Kumpulkan dan urutkan.** Pencarian berjalan paralel di semua sumber yang aktif, lalu hasilnya diberi skor. Sumber yang gagal diakses dicatat, tidak dianggap kosong.
4. **Rangkum.** Agent menulis hasilnya dengan link ke tiap sumber, dan Anda bisa bertanya lebih lanjut dari data yang sama.

<a name="install"></a>

## Mulai Cepat

**Kebutuhan:** Claude Code atau host [Agent Skills](https://agentskills.io) lain, dan Python 3.12 ke atas untuk skill riset. Node.js 22.20 ke atas diperlukan untuk Pilihan 2, pencarian X lewat cookie browser, dan CLI sumber tambahan yang dipasang saat setup. `osint-autopilot` memerlukan tool tambahan seperti `subfinder`, `ffuf`, dan `nmap` ([daftar lengkap](skills/osint-autopilot/README.md#usage)).

### Pilihan 1: Plugin Claude Code (disarankan)

Jalankan di dalam Claude Code:

```text
/plugin marketplace add Raditya-P/SearchIT
/plugin install searchit@searchit
```

### Pilihan 2: Codex, Cursor, Copilot, Gemini CLI, dan host lain

```bash
npx skills add Raditya-P/SearchIT -g
```

Opsi `-g` memasang skill untuk semua proyek Anda. Untuk memasang skill riset saja, tambahkan `--skill searchit-research`.

### Pilihan 3: Manual

```bash
git clone https://github.com/Raditya-P/SearchIT.git
mkdir -p ~/.claude/skills
cp -r SearchIT/skills/* ~/.claude/skills/
```

> [!NOTE]
> Pakai satu cara saja di setiap komputer. Kalau plugin dan salinan manual sama-sama terpasang, skill yang sama muncul dua kali.

### Pemakaian pertama

Saat pertama kali dijalankan, skill riset menawarkan setup otomatis atau manual, dan Anda juga bisa melewatinya. Kalau dilewati, riset tetap berjalan dengan sumber yang tidak memerlukan key. Secara default, laporan disimpan di `~/Documents/SearchIT-Research` (bisa diubah lewat `SEARCHIT_RESEARCH_MEMORY_DIR`), dan API key di `~/.config/searchit-research/.env`.

> [!IMPORTANT]
> Topik riset Anda dikirim ke setiap sumber yang aktif, dan beberapa sumber memakai API key berbayar. Cookie browser hanya dibaca setelah Anda menyetujuinya, dan nilainya tidak disimpan. Jika ada API key Gemini, OpenAI, xAI, atau OpenRouter di komputer Anda, topik dan cuplikan hasil juga dikirim ke salah satu provider itu untuk pemeringkatan. Rinciannya ada di [SECURITY.md](SECURITY.md#what-the-skill-touches).

## Contoh Pemakaian

| Kebutuhan | Contoh prompt |
|---|---|
| Riset topik | `/searchit-research pengalaman orang memakai passkey` |
| Perbandingan | `/searchit-research Proxmox vs XCP-ng untuk homelab` |
| Topik yang sedang ramai | `/searchit-research apa yang sedang ramai di AI agent?` |
| Cek vendor | `/searchit-research cek vendor example.com: apa kata pelanggannya bulan ini, dan apakah domain emailnya bisa dipalsukan?` |
| Domain sendiri | `Domain example.com milik kami. Petakan subdomainnya dan periksa SPF serta DMARC-nya.` |
| Laporan untuk manajemen | `Ubah temuan recon ini menjadi skor risiko dan ringkasan satu halaman untuk direksi.` |

Di Claude Code, nama lengkap command dari plugin adalah `/searchit:searchit-research`. Bentuk singkat di atas bisa dipakai selama tidak ada skill lain dengan nama yang sama. Skill recon dipanggil otomatis dari isi permintaan Anda.

<details>
<summary><b>Contoh output engine riset</b></summary>

Potongan yang dipersingkat dari run pada 25 Desember 2026 dengan topik `passkeys`, tanpa API key dan tanpa cookie, hanya dengan login `gh` untuk GitHub. Agent memakai data seperti ini untuk menulis rangkuman. Pada run ini Reddit, Polymarket, dan pencarian web tidak bisa diakses dari jaringan yang dipakai, dan engine mencatatnya.

```text
🌐 searchit-research · passkeys · Nov 25 to Dec 25, 2026 · v5.1.2

1. Ask HN: Is anyone else sick of the relentless push for passkeys?
   2026-12-05 | Hacker News | [11pts, 5cmt] | score:37
   https://news.ycombinator.com/item?id=50775547
4. Passkey blues
   2026-11-27 | Hacker News | [82pts, 106cmt] | score:32
   https://ssg.dev/passkey-blues/

- GitHub: 12 items
- Web: 0 items (unreachable)
- Hacker News: 6 items
- Polymarket: 0 items (unreachable)
- Reddit: 0 items (unreachable)
```

</details>

## Dokumentasi

Dokumentasi teknis ditulis dalam English. Panduan riset juga tersedia dalam Bahasa Indonesia.

- [**Panduan riset**](docs/research/README.md) ([Bahasa Indonesia](docs/research/README.id.md)): sumber, instalasi di berbagai host, dan penanganan data.
- [**Panduan recon**](docs/recon/README.md): daftar kemampuan tiap skill dan alur kerja dari target sampai laporan.

<details>
<summary><b>Dokumen per topik</b></summary>

| Topik | Dokumen |
|---|---|
| Konfigurasi | [CONFIGURATION.md](CONFIGURATION.md) |
| Keamanan dan privasi | [SECURITY.md](SECURITY.md) |
| Recon | [usage.md](docs/recon/usage.md), [architecture.md](docs/recon/architecture.md), [examples/](docs/recon/examples/) |
| Passive Footprint | [company-footprint.md](skills/searchit-research/references/company-footprint.md) |
| Riwayat perubahan | [CHANGELOG.md](CHANGELOG.md) |

</details>

## Pengembangan

Perlu Python 3.12 ke atas dan [uv](https://docs.astral.sh/uv/).

```bash
uv sync --group dev
uv run pytest
```

## Kontribusi

Laporan bug, pertanyaan, dan pull request diterima lewat [GitHub Issues](https://github.com/Raditya-P/SearchIT/issues). Sebelum mengirim perubahan, baca [CONTRIBUTING.md](CONTRIBUTING.md). Untuk celah keamanan, ikuti [SECURITY.md](SECURITY.md#report-a-vulnerability) dan jangan membuka issue publik.

## Lisensi dan Kredit

SearchIT dikelola oleh [Raditya Pratama](https://github.com/Raditya-P). Proyek ini menggabungkan dan memodifikasi dua proyek open-source karya orang lain:

| Bagian | Proyek asal | Pembuat | Lisensi asal |
|---|---|---|---|
| Riset | [last30days-skill](https://github.com/mvanhorn/last30days-skill) | [Matt Van Horn](https://github.com/mvanhorn) | MIT |
| Recon | [Claude-OSINT](https://github.com/elementalsouls/Claude-OSINT) | [Sachin Sharma](https://github.com/elementalsouls) | MIT untuk kode, CC BY 4.0 untuk isi tertulis |

Perubahan di SearchIT meliputi penggantian nama, penyuntingan, penggabungan kedua proyek menjadi satu plugin, dan penambahan Passive Footprint. SearchIT tidak berafiliasi dengan kedua proyek asal dan tidak mewakili pembuatnya.

SearchIT berlisensi [MIT](LICENSE), kecuali isi tertulis skill recon yang berlisensi [CC BY 4.0](LICENSE-CONTENT). Skill riset juga menyertakan `bird-search` karya Peter Steinberger (MIT) untuk pencarian X. Atribusi lengkap ada di [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
