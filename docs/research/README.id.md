# /searchit-research

[English](README.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md) | [العربية](README.ar.md) | [فارسی](README.fa.md) | [Türkçe](README.tr.md) | [Tiếng Việt](README.vi.md) | [Русский](README.ru.md) | [Українська](README.uk.md) | Bahasa Indonesia | [한국어](README.ko.md)

<p align="center">
  <img src="assets/banner.png" width="720" alt="searchit-research - mesin pencari sosial agentik yang mencari dari orang, bukan dari editor" />
</p>

<p align="center">
  <a href="https://github.com/Raditya-P/SearchIT/stargazers">
    <img src="https://img.shields.io/github/stars/Raditya-P/SearchIT?style=for-the-badge&logo=github&label=STARS&color=ce1126" alt="GitHub Stars" />
  </a>
  <br/>
  <a href="https://github.com/Raditya-P/SearchIT/actions/workflows/validate.yml">
    <img src="https://github.com/Raditya-P/SearchIT/actions/workflows/validate.yml/badge.svg" alt="Status Validate" />
  </a>
</p>

**Mesin pencari sosial agentik — dinilai berdasarkan upvote, like, view, dan uang sungguhan, bukan oleh editor.**

README ini mengikuti pipeline v5 saat ini. Spesifikasi runtime skill ada di [skills/searchit-research/SKILL.md](../../skills/searchit-research/SKILL.md), yang menjadi sumber kebenaran untuk perilaku perintah dan setup terbaru. Plugin SearchIT juga memasang sembilan skill recon, dijelaskan di [docs/recon/README.md](../recon/README.md).

**Claude Code (direkomendasikan — update otomatis lewat marketplace):**
```
/plugin marketplace add Raditya-P/SearchIT
/plugin install searchit
```

**Codex, Cursor, Copilot, Gemini CLI, atau salah satu dari 50+ host [Agent Skills](https://agentskills.io):**
```
npx skills add Raditya-P/SearchIT -g --skill searchit-research
```
(`-g` menginstal secara global untuk user Anda, tersedia di semua proyek. Hapus flag ini untuk instalasi per proyek.)

Opsi instalasi lainnya (claude.ai web, OpenClaw, manual) ada di bagian [Instalasi](#instalasi) di bawah.

Tanpa konfigurasi. Reddit, HN, Polymarket, dan GitHub langsung berfungsi, begitu juga pengajuan paten dan halaman karier jika topik Anda adalah sebuah perusahaan. Jalankan sekali dan setup wizard akan membuka X, YouTube, TikTok, arXiv, Techmeme, dan lainnya dalam 30 detik.

---

Upvote Reddit. Like X. Transkrip YouTube. Engagement TikTok. Peluang Polymarket yang didukung uang sungguhan dan informasi orang dalam. Itu jutaan orang yang memberi suara dengan perhatian dan dompet mereka setiap hari. /searchit-research mencari semuanya secara paralel, menilainya berdasarkan apa yang benar-benar direspons orang, lalu seorang AI agent judge menyintesisnya menjadi satu ringkasan.

Google mengumpulkan editor. /searchit-research mencari orang.

Anda tidak bisa mendapatkan pencarian ini di tempat lain karena tidak ada satu AI pun yang punya akses ke semuanya. Google Search tidak menyentuh komentar Reddit atau post X. ChatGPT punya kesepakatan dengan Reddit tetapi tidak bisa mencari di X atau TikTok. Gemini punya YouTube tetapi tidak punya Reddit. Claude tidak punya satu pun secara bawaan. Setiap platform adalah taman bertembok dengan API, token, dan autentikasinya sendiri. Tetapi Anda bisa membawa key dan sesi browser Anda sendiri, dan tiba-tiba sebuah AI agent bisa mencari di semuanya sekaligus, membandingkan skornya satu sama lain, dan memberi tahu Anda apa yang benar-benar penting.

Itulah kuncinya. Bukan satu mesin pencari yang lebih baik. Selusin platform yang terpisah, dijembatani oleh sebuah agent.

```
/searchit-research Peter Steinberger
```

Besok Anda ada rapat. Anda mencari namanya di Google. Yang Anda dapat hanyalah LinkedIn-nya dari 2023. /searchit-research memberi tahu apa yang benar-benar ia kerjakan bulan ini: bergabung dengan OpenAI untuk mengerjakan Codex, melawan larangan Anthropic terhadap agent pihak ketiga, merilis 23 PR dengan merge rate 85%, membangun "LobsterOS" untuk kontrol agent lintas perangkat, dan r/ClaudeCode mencapai 569 upvote dalam perdebatan apakah ia seorang pahlawan atau "menyebalkan." Tersebar di post X, thread Reddit, transkrip YouTube, dan commit GitHub. Tidak ada satu pun yang muncul di Google.

## Mengapa proyek ini ada

Data training model selalu tertinggal dari apa yang sudah dibahas orang di Reddit dan X. Skill ini membaca diskusi 30 hari terakhir, sehingga Anda masuk ke sales call, rapat, perjalanan, atau proyek baru dengan informasi terkini.

Skill ini adalah versi modifikasi dari [last30days](https://github.com/mvanhorn/last30days-skill), yang dibuat oleh Matt Van Horn.

## Sumber, dinilai oleh orang-orang

| Sumber | Apa yang disampaikan orang-orang |
|--------|--------------------------|
| **Reddit** | Pendapat tanpa filter. Komentar teratas dengan jumlah upvote sungguhan, gratis, tanpa API key. Opini nyata yang dikubur Google. Dengan izin Anda, ia juga bisa mencari sebagai akun Reddit Anda yang sedang login untuk mendapatkan lebih banyak thread dan skor live. |
| **X / Twitter** | Hot take, thread dari pakar, reaksi atas berita terbaru. Yang pertama tahu, yang pertama berdebat. |
| **YouTube** | Pembahasan mendalam 45 menit. Transkrip lengkap dicari untuk menemukan 5 kalimat yang layak dikutip dan benar-benar penting. |
| **TikTok** | Kreator yang menjangkau 3,6 juta orang dengan pendapat yang tidak akan pernah Anda temukan di Google. |
| **Instagram Reels** | Perspektif influencer lengkap dengan transkrip ucapan. Sinyal budaya visual. |
| **Hacker News** | Konsensus developer. 825 poin, 899 komentar. Tempat orang-orang teknis benar-benar berdebat. |
| **Polymarket** | Bukan opini. Peluang. Didukung uang sungguhan. Keyakinan 96% untuk penjualan album. 4% untuk sebuah akuisisi. Laporan menaruh peluang sebuah market dalam satu baris di bawah berita yang terkait, beserta seberapa besar pergerakannya. |
| **GitHub** | Untuk orang: kecepatan PR, repo teratas berdasarkan star, release notes. Untuk topik: issue dan diskusi. |
| **Digg** | Kluster berita dari setiap topik Digg (AI, teknologi, dunia dan bisnis, olahraga, sains, gaming, hiburan), diurutkan berdasarkan Digg Score, dengan kutipan inline dari X yang jelas sumbernya (tanpa perlu autentikasi X). Aktif otomatis jika `digg-pp-cli` ada di PATH. `digg-pp-cli` versi lama masih berfungsi, tetapi hanya untuk AI dan teknologi serta tanpa skor. |
| **arXiv** | Paper di balik hype. Riset baru dalam rentang waktu tersebut, gratis, tanpa API key. Aktif otomatis jika `arxiv-pp-cli` ada di PATH (setup pertama kali akan menginstalnya). |
| **Techmeme** | Lapisan editorial berita teknologi, dibatasi pada 30 hari Anda. Gratis, tanpa API key. Aktif otomatis jika `techmeme-pp-cli` ada di PATH (setup pertama kali akan menginstalnya). |
| **Yahoo Finance** | Cara pasar membaca sebuah perusahaan. Pergerakan harga saham selama 30 hari Anda, berdampingan dengan S&P 500 untuk saham yang tercatat di AS. Gratis, tanpa API key. Muncul jika topik Anda adalah perusahaan tercatat atau orang yang memimpinnya dan `yahoo-finance-pp-cli` ada di PATH (setup pertama kali akan menginstalnya). |
| **LinkedIn** | Sinyal profesional. Post dan artikel, dengan artikel diberi bobot sebagai sinyal tinggi. Aktif secara default dengan key treg. |
| **Meta Ads** | Apa yang dibayar sebuah brand untuk disampaikan. Materi iklan Meta yang aktif dan diluncurkan bulan ini, lengkap dengan copy, kode promo, dan transkrip ucapan. |
| **StockTwits** | Sentimen trader. Aktif otomatis jika topik Anda adalah ticker atau kripto. |
| **Threads** | Lapisan teks pasca-Twitter. Percakapan dari kreator dan brand. |
| **Pinterest** | Penemuan visual. Pin, simpanan, dan komentar tentang produk dan ide. |
| **Xiaohongshu (RED)** | Sinyal gaya hidup, produk, dan kreator dari Tiongkok. Diminta secara eksplisit dengan `--search xhs` saat plugin browser x-mcp yang sudah login atau layanan `xiaohongshu-mcp` berjalan secara lokal. |
| **Juejin** | Tulisan developer Tiongkok tentang apa yang baru dirilis, diurutkan berdasarkan like, komentar, simpanan, dan view. Opt-in dengan `--search juejin` atau `INCLUDE_SOURCES=juejin`. Gratis, tanpa API key. |
| **V2EX** | Forum developer Tiongkok: thread dan balasan dari topik-topik teratas. Opt-in dengan `--search v2ex` atau `INCLUDE_SOURCES=v2ex`. Gratis, tanpa API key. |
| **Bilibili** | Video. Aktivasi opsional tanpa kunci API · `--search bilibili` / `INCLUDE_SOURCES=bilibili` |
| **Douyin** | Video pendek lewat DuckDuckGo dan Startpage. Aktivasi opsional tanpa kunci API · `--search douyin` / `INCLUDE_SOURCES=douyin` |
| **Weibo** | Kiriman mikroblog. Aktivasi opsional tanpa kunci API · `--search weibo` / `INCLUDE_SOURCES=weibo` |
| **Zhihu** | Pertanyaan, jawaban, dan artikel. Aktivasi opsional tanpa kunci API · `--search zhihu` / `INCLUDE_SOURCES=zhihu` |
| **Bluesky** | Lapisan sosial terdesentralisasi. Post AT Protocol dari migrasi pasca-Twitter. |
| **Perplexity** | Sintesis Agent API yang terkontrol, fallback OpenRouter Sonar, baris mentah Search API, dan Deep Research yang eksplisit. |
| **DEV Community (dev.to)** | Artikel developer dan komentar teratas lewat API publik tanpa key. Opt-in dengan `--devto-tags`, `--search devto`, atau `INCLUDE_SOURCES=devto`. |
| **Truth Social** | Post dicari dengan `TRUTHSOCIAL_TOKEN`; tersedia jika sudah terautentikasi. |
| **Telegram** | Post publik dari channel tertentu. Opt-in; membutuhkan `SCRAPECREATORS_API_KEY` dan daftar channel. Tanpa penemuan berdasarkan kata kunci. |
| **Trustpilot** | TrustScore perusahaan, jumlah ulasan, dan ringkasan AI dari feedback pelanggan. Opt-in; membutuhkan `trustpilot-pp-cli` di PATH dan sesi yang dapat digunakan. |
| **Amazon** | Rating produk, harga, dan ulasan pelanggan. Dengan key treg, amazon.com berjalan untuk pertanyaan tentang produk dan belanja; toko lain membutuhkan CLI `brightdata` yang sudah terautentikasi dan menggunakan kredit Bright Data Anda. |
| **DripStack** | Newsletter keuangan dan tulisan analis lewat API publik tanpa key. Opt-in dengan `--search dripstack` atau `INCLUDE_SOURCES=dripstack`. |
| **Halaman lowongan / karier** | Posisi apa yang sedang direkrut sebuah perusahaan, dibaca dari halaman kariernya sendiri (Workday, Apple, Amazon, Google, Microsoft, Netflix, Oracle, dan lainnya). Riset tentang perusahaan membacanya secara otomatis, dan posisi yang mengisyaratkan sesuatu yang belum diumumkan menjadi Jobs Page Secret Signals. Juga dipilih dengan `--hiring-signals`, `--search jobs`, atau rencana riset. |
| **Paten** | Pengajuan paten AS terbaru sebuah perusahaan, sebagai bukti apa yang sedang dibangunnya sebelum dirilis. Gratis, tanpa API key. Muncul jika topik Anda adalah perusahaan. Sebuah pengajuan baru menjadi Patent Secret Signal jika tidak sesuai dengan karakter perusahaan tersebut atau menggambarkan sesuatu yang belum dirilis atau diumumkan. |
| **Korpus lokal** | File Markdown dan teks lokal Anda, plus PDF jika `pdftotext` ada di PATH. Opt-in dengan `--corpus` atau `SEARCHIT_RESEARCH_CORPUS_DIRS`. |
| **Web** | Liputan editorial, perbandingan di blog. Satu sinyal di antara banyak, bukan satu-satunya. |

Minta `/searchit-research` untuk menyertakan sumber yang Anda butuhkan. Ketersediaan bergantung pada kredensial, tool yang terinstal, topik, dan opt-in eksplisit. Lihat [persyaratan sumber](../../CONFIGURATION.md#source-requirements) untuk konfigurasi.

Thread Reddit dengan 1.500 upvote adalah sinyal yang lebih kuat daripada post blog yang tidak dibaca siapa pun. TikTok dengan 3,6 juta view lebih banyak menunjukkan apa yang relevan secara budaya daripada siaran pers. Peluang Polymarket yang didukung volume $66K lebih sulit dibantah daripada tebakan seorang pengamat.

Sintesis mengurutkan berdasarkan apa yang benar-benar direspons orang sungguhan. Relevansi sosial, bukan relevansi SEO.

## Untuk apa orang benar-benar menggunakannya

**Sebelum rapat.** `/searchit-research Peter Steinberger` - bergabung dengan tim Codex OpenAI, melawan larangan Anthropic terhadap agent pihak ketiga, 23 PR di-merge dengan merge rate 85% di GitHub, membangun LobsterOS untuk kontrol agent lintas perangkat. r/ClaudeCode: "Sejak OpenClaw dirilis, sudah jadi rahasia umum bahwa kalau kamu menjalankannya lewat apa pun selain API, cepat atau lambat kamu bakal kena ban" (227 upvote). Itu tidak ada di LinkedIn.

**Untuk melihat apa yang dibangun sebuah perusahaan sebelum dirilis.** `/searchit-research Apple` - Jobs Page Secret Signal menandai posisi direktur baru yang menguji apakah permintaan memicu transaksi yang berjalan melalui API partner dan sistem keuangan, yang terbaca seperti kontrol kualitas untuk asisten yang bisa menyelesaikan pembelian. Patent Secret Signal menandai sebuah pengajuan untuk mengubah status perangkat dengan mengetuknya di foto ruangan Anda yang tersimpan. Polymarket memberi Apple peluang 91% menjadi perusahaan terbesar di dunia pada akhir tahun. `/searchit-research Alphabet` menemukan posisi product manager untuk "YouTube Ads Agentic Buyflows", dan baris sahamnya menunjukkan turun 17,6% dalam 30 hari sementara S&P 500 turun 3,6%, dengan hari terburuk pada 29 Okt (-12,6%). Untuk laporan khusus rekrutmen, tambahkan `--hiring-signals`.

**Untuk menemukan topik sebelum mencapai puncaknya.** Tanyakan `/searchit-research what's exploding in AI agents?` dan skill beralih ke mode discovery: engine menyisir daftar kategori Reddit, story front/best Hacker News, story Digg, dan X jika sudah terautentikasi; agent Anda menilai nominasinya (nama, penyaringan sampah, kelayakan konten) dan menulis sudut pandang untuk podcast / artikel X; lalu Anda mendapatkan 5-10 topik yang diurutkan berdasarkan kecepatan. Setiap hasil menyertakan angka lintas sumber, label momentum, dan follow-up `/searchit-research "<topic>"` yang siap dijalankan.

**Saat sesuatu meledak.** `/searchit-research Kanye West` - Inggris memblokir visanya, Wireless Festival dibatalkan, sponsor kabur. Tetapi BULLY debut di #2 Billboard. Fantano kembali dari "Yay sabbatical"-nya untuk mengulasnya (653K view). SoFi Homecoming menghadirkan Lauryn Hill dan Travis Scott untuk 44 lagu. Polymarket: "Akankah Kanye nge-tweet lagi?" 86% Ya. 23 thread Reddit, 17 video YouTube, 86K upvote.

**Untuk membandingkan tool.** `/searchit-research OpenClaw vs Hermes vs Paperclip` - "Ini bukan pesaing, ini lapisan." OpenClaw adalah eksekutornya (351K star GitHub, live), Hermes adalah otak yang terus memperbaiki diri (31K star), Paperclip adalah bagan organisasinya (49K star). Jumlah star diambil langsung dari GitHub API, bukan dari post blog yang usang. Tabel perbandingan berdampingan dengan arsitektur, memori, keamanan, dan paling cocok untuk apa. Menurut @IMJustinBrooke: "OpenClaw = Charmander, Hermes = Charizard."

**Untuk memahami dunia.** `/searchit-research Iran vs USA` - Hari ke-38 perang. Tenggat hari Selasa dari Trump bagi Iran untuk membuka kembali Selat Hormuz. Dua pesawat tempur AS ditembak jatuh. Minyak di $126/barel. IEA menyebutnya "gangguan pasokan terbesar dalam sejarah pasar minyak global." Polymarket: gencatan senjata sebelum 31 Des di 74%. 27 post X, 10 video YouTube, 20 prediction market.

**Sebelum bepergian.** `/searchit-research Universal Epic Universe` - Ekspansi sudah dalam tahap pembangunan. Izin "Project 680" sudah diajukan. Pertunjukan kembang api terkonfirmasi lewat infrastruktur tetapi belum diumumkan. Waktu antre: Mine-Cart Madness rata-rata 148 menit. Belum ada annual pass, dan warga lokal kecewa. Stardust Racers ditutup untuk renovasi hingga 5 April.

**Untuk mempelajari sesuatu dengan cepat.** `/searchit-research Nano Banana Pro prompting` - Prompt berstruktur JSON menggantikan tag soup. Format bersarang dari @pictsbyai mencegah "concept bleeding." Workflow edit-dulu mengalahkan regenerasi. Lalu ia menuliskan prompt siap produksi untuk Anda, menggunakan persis apa yang menurut komunitas berhasil.

## Yang baru

v5 dibuat untuk dua pekerjaan: memeriksa produk sebelum membelinya, dan mencari tahu tentang seseorang dan perusahaannya sebelum rapat. Bukti barunya adalah ulasan Amazon dan LinkedIn, dibaca lewat treg:

- Sebelum membeli: tanyakan sebuah produk dan laporan akan menambahkan rating, harga, dan ulasan tertulis dari Amazon (amazon.com) ke apa yang dikatakan Reddit, YouTube, dan TikTok.
- Sebelum rapat: pencarian orang (`--employer`, `--linkedin`, atau `--email`) membaca profil LinkedIn, riwayat jabatan, dan post terbaru orang itu, di samping apa yang sedang dikerjakan perusahaannya.
- Satu kali masuk: setup pertama menawarkan `treg login --github --source searchit-research` (masuk dengan GitHub) tepat setelah langkah ScrapeCreators. Dengan key itu, LinkedIn aktif secara default, dan Amazon hanya berjalan untuk pertanyaan tentang produk dan belanja.
- Biaya: panggilan ditagihkan ke saldo tim treg Anda. Dengan harga katalog, kira-kira $0.001-0.004 per pencarian orang di LinkedIn, $0.002-0.004 per pencarian post LinkedIn, $0.0135 per pencarian produk Amazon, dan $0.00015 per pengambilan ulasan. $10 cukup untuk sekitar 2.500 pencarian orang, atau 650-700 pencarian Amazon dengan kedalaman default (satu pencarian plus tiga pengambilan ulasan).
- Sudah punya key treg: run v5 pertama akan bertanya sekali. Jawabannya disimpan sebagai `TREG_DISCLOSURE` (`accepted` atau `declined`) di `~/.config/searchit-research/.env`; ubah baris itu untuk menggantinya. Menolak mempertahankan perilaku v4.
- Sebelum upgrade: `EXCLUDE_SOURCES=linkedin` sekarang menghentikan setiap pembacaan LinkedIn tentang seseorang, termasuk pencarian Deepline.

v4 membaca apa yang dilakukan sebuah perusahaan sebelum diumumkan, dan membuat setiap laporan lebih mudah dikutip:

- Patent Secret Signals: riset tentang perusahaan membaca pengajuan paten AS bulan itu, tanpa key, dan hanya menandai yang tidak sesuai karakter atau menggambarkan sesuatu yang belum diumumkan.
- Jobs Page Secret Signals: ia membaca halaman karier milik perusahaan itu sendiri dan menandai posisi yang membocorkan apa yang akan datang, termasuk tim baru yang belum diliput siapa pun.
- Baris kutipan: komentar terbaik dari Reddit, X, YouTube, TikTok, dan Instagram ditampilkan di barisnya sendiri di bawah berita yang didukungnya, diterjemahkan bila perlu, dan kalimat yang diucapkan dalam video juga bisa dikutip.
- Baris peluang Polymarket: satu baris di bawah berita yang terkait, beserta seberapa besar pergerakan peluangnya.
- Baris Yahoo Finance: harga saham perusahaan tercatat selama 30 hari terakhir berdampingan dengan S&P 500, plus pergerakan harian terbesarnya.
- Tahu siapa yang Anda maksud: "Apple" otomatis dikenali sebagai perusahaan, situsnya, dan ticker-nya.
- Reddit sebagai Anda: dengan izin Anda, Reddit mencari sebagai akun Anda yang sedang login.
- Digg kini mencakup semua topik, tidak hanya AI dan teknologi.

Lihat [rilis terbaru](https://github.com/Raditya-P/SearchIT/releases) untuk versi terbitan saat ini dan [CHANGELOG.md](../../CHANGELOG.md) untuk perubahan per versi. Perubahan yang belum dirilis di branch default dicatat di [changelog.d/](../../changelog.d/).

README ini menjelaskan source tree saat ini; versi yang Anda instal bisa berbeda.

## Instalasi

| Platform | Instalasi | Update |
|---------|---------|---------|
| **Claude Code** (direkomendasikan) | `/plugin marketplace add Raditya-P/SearchIT` | Otomatis lewat marketplace, atau `claude plugin update searchit@searchit` |
| **Grok** (xAI Build CLI) | `grok plugin marketplace add Raditya-P/SearchIT` lalu `grok plugin install searchit` | `grok plugin update searchit` |
| **Codex, Cursor, Copilot, Gemini CLI, atau salah satu dari 50+ host [Agent Skills](https://agentskills.io)** | `npx skills add Raditya-P/SearchIT -g --skill searchit-research` | `npx skills update searchit-research -g` |
| **claude.ai** (web) | Build `searchit-research.skill` dari source (langkahnya di bawah) lalu upload lewat claude.ai > Customize > Skills > + > Create skill > Upload a skill | Build ulang dan upload ulang |
| **Claude Desktop** | [Unduh `.mcpb` untuk platform Anda](https://github.com/Raditya-P/SearchIT/releases) lalu seret ke Settings > Extensions | Unduh ulang dan seret bundle baru ke dalamnya |
| **OpenClaw** | `npx skills add Raditya-P/SearchIT -g --skill searchit-research -a openclaw` | `npx skills update searchit-research -g` |

Tim proyek belum memverifikasi cara instalasi di [**ChatGPT Work**](../../CONFIGURATION.md#chatgpt-work). Seorang pengguna melaporkan kesalahan HTTP 422 (`skill did not pass the safety scan`) saat mengunggah salinan v3.31.0 yang telah dimodifikasi. Penyebabnya belum diketahui. Pilih salah satu platform dalam tabel di atas.

### Claude Code (direkomendasikan)

```
/plugin marketplace add Raditya-P/SearchIT
```

Direkomendasikan karena marketplace Claude Code menangani update untuk Anda — cache plugin memiliki versi dan diperbarui otomatis saat rilis baru terbit. Jalankan `claude plugin update searchit@searchit` untuk memaksa pengecekan.

Jika Anda lebih suka menggunakan jalur instalasi agent-skills di Claude Code, itu juga didukung:

```
npx skills add Raditya-P/SearchIT -g --skill searchit-research -a claude-code
```

Plugin native dan instalasi `npx skills` bisa berdampingan. Perlu dicatat bahwa Claude Code tidak menghapus duplikat antar metode instalasi: jika plugin marketplace dan salinan `npx skills` sama-sama aktif, `/searchit-research` akan muncul dua kali. Gunakan satu metode instalasi per mesin.

### Grok (xAI Build CLI)

[Grok Build](https://docs.x.ai/build/features/skills-plugins-marketplaces) (`grok`) menginstal searchit-research sebagai plugin native. Instalasi langsung mengikuti repository:

```bash
grok plugin install Raditya-P/SearchIT
```

Atau tambahkan repo ini sebagai sumber marketplace, lalu instal berdasarkan nama plugin:

```bash
grok plugin marketplace add Raditya-P/SearchIT
grok plugin install searchit
```

Tambahkan `--trust` untuk melewati konfirmasi instalasi. Update dengan `grok plugin update searchit`. Grok juga membaca manifest Claude Code demi kompatibilitas; pasangan native `.grok-plugin/` adalah jalur utama (dan yang menjadi rujukan listing [xAI marketplace](https://github.com/xai-org/plugin-marketplace) resmi). `npx skills add` tetap menjadi fallback lintas host yang valid.

### Codex, Cursor, Copilot, Gemini CLI, dan host Agent Skills lainnya

Instal lewat CLI terbuka [Agent Skills](https://agentskills.io) — mendukung 50+ harness termasuk `codex`, `cursor`, `github-copilot`, `gemini-cli`, `claude-code`, `windsurf`, `cline`, `continue`, `roo`, `aider-desk`, `opencode`, `goose`, dan lainnya (daftar lengkap di [repo vercel-labs/skills](https://github.com/vercel-labs/skills)).

```bash
npx skills add Raditya-P/SearchIT -g --skill searchit-research
```

Flag `-g` (global) menginstal ke direktori user Anda sehingga skill tersedia di semua proyek. Tanpa `-g`, `npx skills` menginstal secara lokal di proyek ke `./.skills/` (ikut di-commit bersama repo). Untuk tool riset yang menjangkau seluruh dunia, global adalah pilihan yang tepat.

Codex desktop dan host mode folder lainnya bisa bekerja di folder biasa maupun repo Git. Untuk memeriksa apa yang akan dibaca dan ditulis sebuah run tanpa memulai riset, jalankan `scripts/searchit_research.py --preflight` yang dibundel dari direktori skill yang dimuat; di source checkout, perintah yang setara adalah `python3 skills/searchit-research/scripts/searchit_research.py --preflight`. Perintah ini menampilkan sumber konfigurasi, rencana cookie browser, rencana penulisan file, perintah opsional, dan konfigurasi proyek yang diabaikan, tanpa membaca cookie, menulis file, atau menjalankan riset. Setup pertama kali tidak membutuhkannya.

Secara default, perintah ini menginstal untuk harness mana pun yang terdeteksi oleh `npx skills`. Untuk menargetkan satu harness tertentu (atau beberapa):

```bash
npx skills add Raditya-P/SearchIT -g --skill searchit-research -a codex
npx skills add Raditya-P/SearchIT -g --skill searchit-research -a cursor
npx skills add Raditya-P/SearchIT -g --skill searchit-research -a gemini-cli
npx skills add Raditya-P/SearchIT -g --skill searchit-research -a codex -a cursor
```

Update nanti dengan:

```bash
npx skills update searchit-research -g
```

Atau update semua yang Anda instal secara global lewat `npx skills`:

```bash
npx skills update -g
```

Tampilkan daftar dan hapus dengan `npx skills list -g` dan `npx skills remove searchit-research -g`.

### DeepSeek Harness

[DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) (DSH) memuat skill dari `~/.agents/skills` (atau `$DSH_AGENTS_HOME/skills` jika diatur). Di situlah instalasi global `npx skills add Raditya-P/SearchIT -g --skill searchit-research` di atas menaruh searchit-research, sehingga DSH langsung mengenalinya tanpa setup tambahan. Restart DSH setelah instalasi.

### claude.ai (web)

1. Di clone repo ini, build `dist/searchit-research.skill` dengan `bash skills/searchit-research/scripts/build-skill.sh` (Windows: `py -3 -I scripts/build_skill.py`)
2. Buka [claude.ai > Customize > Skills](https://claude.ai/customize/skills)
3. Klik tombol `+` di panel Skills > klik `Create skill` > `Upload a skill` lalu pilih/seret file ke dalamnya

Aktifkan "Code execution and file creation" di bagian Capabilities terlebih dahulu — skill tidak akan berjalan tanpanya.

### Claude Desktop

Claude Desktop menginstal `/searchit-research` sebagai server MCP lewat bundle `.mcpb` (paket Model Context Protocol sekali klik). Jika halaman rilis belum memiliki bundle, build dari source dengan mengikuti [mcp/README.md](../../mcp/README.md).

1. Buka [rilis terbaru](https://github.com/Raditya-P/SearchIT/releases) dan unduh `.mcpb` untuk platform Anda:
   - macOS Apple Silicon: `searchit-research-pp-mcp-darwin-arm64.mcpb`
   - macOS Intel: `searchit-research-pp-mcp-darwin-amd64.mcpb`
   - Linux x86_64: `searchit-research-pp-mcp-linux-amd64.mcpb`
2. Buka Claude Desktop, masuk ke Settings > Extensions, lalu seret file ke dalamnya.
3. Saat diminta, tempel API key untuk sumber yang ingin Anda aktifkan. Setiap kolom bersifat opsional — engine akan turun ke mode web saja jika Anda melewati semuanya. Key disimpan di keychain OS Anda.
4. Restart Claude Desktop. Minta Claude untuk "research Peter Steinberger" atau topik apa pun dan ia akan memanggil tool `research`.

**Persyaratan host:** Python 3.12+ di PATH. Bundle ini menyertakan source engine tetapi menggunakan interpreter Python lokal Anda. Di Windows, instal dari [python.org](https://www.python.org/downloads/); macOS dan sebagian besar distro Linux sudah menyertakan versi yang kompatibel.

**Key tidak tersinkron dengan skill Code.** Claude Desktop dan Claude Code memang sengaja menyimpan kredensial secara terpisah. Jika Anda sudah mengonfigurasi `~/.config/searchit-research/.env` untuk skill Code, Anda perlu memasukkan key yang sama sekali lagi di sini.

Dukungan Windows ditunda sampai entry point manifest per platform selesai dibenahi; pantau di issue lanjutan.

### OpenClaw

```bash
npx skills add Raditya-P/SearchIT -g --skill searchit-research -a openclaw
```

Untuk workflow aksi X/Twitter di luar riset `/searchit-research`, seperti memposting tweet atau balasan, ekspor follower, penanganan media, monitor, dan undian giveaway, gunakan [TweetClaw](https://github.com/Xquik-dev/tweetclaw) sebagai plugin pendamping OpenClaw. TweetClaw dikelola oleh Xquik-dev dan hanya dicantumkan sebagai jalur pendamping opsional, bukan dependensi atau dukungan resmi searchit-research.

### Manual (developer)

```bash
git clone https://github.com/Raditya-P/SearchIT.git
ln -s "$(pwd)/SearchIT/skills/searchit-research" ~/.claude/skills/searchit-research
```

Symlink menjaga instalasi tetap sinkron dengan working tree Anda saat mengedit — tidak perlu menyalin ulang. Untuk `claude.ai`, build file `.skill` dari source: `bash skills/searchit-research/scripts/build-skill.sh` menghasilkan `dist/searchit-research.skill`. Di Windows, jalankan `py -3 -I scripts/build_skill.py` di PowerShell.

Reddit (dengan komentar), Hacker News, Polymarket, dan GitHub langsung berfungsi, plus pengajuan paten dan halaman karier untuk topik perusahaan. Tanpa konfigurasi. Jalankan `/searchit-research` sekali dan setup wizard akan membuka lebih banyak sumber dalam 30 detik, termasuk CLI arXiv dan Techmeme yang gratis.

## Bawa key Anda sendiri

Platform-platform ini tidak saling terhubung. X tidak tahu apa pendapat Reddit. YouTube tidak melihat TikTok. Tetapi Anda bisa membawa API key dan token browser Anda sendiri, dan tiba-tiba Anda punya akses ke semuanya sekaligus.

| Sumber | Yang Anda butuhkan | Biaya |
|---------|---------------|------|
| Reddit (dengan komentar) + HN + Polymarket + GitHub + StockTwits + pengajuan paten dan halaman karier perusahaan | Tidak ada | Gratis |
| arXiv + Techmeme + Yahoo Finance | CLI gratis, diinstal otomatis oleh setup pertama kali | Gratis |
| X / Twitter | Atur `X_BEARER_TOKEN` untuk X API resmi (post terbaru, sekitar seminggu terakhir, kecuali proyek developer X Anda punya akses full-archive; menjadi cadangan di Grok Bot setelah tool X bawaan bot, opt-in di tempat lain dengan `SEARCHIT_RESEARCH_X_BACKEND=xapi`), atau login ke x.com di browser mana pun, atau atur `XQUIK_API_KEY` / `XAI_API_KEY` | Kredit X API berasal dari proyek developer X Anda; cookie browser gratis; key lain bergantung pada provider |
| YouTube | `brew install yt-dlp` | Gratis |
| Bluesky | App password dari bsky.app | Gratis |
| TikTok + Instagram + Threads + Pinterest + LinkedIn + komentar YouTube | Key ScrapeCreators | 10.000 panggilan gratis, lalu PAYG |
| Threads | Tanpa kunci ScrapeCreators · [Chrome / Chromium + (Playwright / `uv`)](../../CONFIGURATION.md#threads-official-api) · `INCLUDE_SOURCES=threads` | threads.com |
| LinkedIn (post dan orang) + ulasan Amazon (amazon.com) | Key treg: setup pertama menawarkan `treg login --github --source searchit-research` | Ditagih per panggilan ke saldo tim treg Anda: sekitar $0.001-0.004 per pencarian LinkedIn, $0.0135 per pencarian Amazon, $0.00015 per pengambilan ulasan |
| TikTok (dan Instagram, sebisanya) tanpa key | `yt-dlp`, digunakan jika key ScrapeCreators tidak diatur; hasil lebih sedikit, tanpa komentar | Gratis |
| Xiaohongshu (RED) | Jalankan plugin browser x-mcp yang sudah login atau layanan `xiaohongshu-mcp` dan opt-in dengan `--search xhs` per run atau `INCLUDE_SOURCES=xiaohongshu` di `.env`; searchit-research otomatis memeriksa `http://localhost:18060` lalu `http://host.docker.internal:18060`, atau gunakan `XIAOHONGSHU_API_BASE` untuk URL kustom | Tanpa API key searchit-research; bergantung pada layanan sesi browser lokal Anda |
| DripStack (newsletter keuangan premium) | Opt-in: `--search dripstack` per run, atau `INCLUDE_SOURCES=dripstack` di `.env` | Tanpa key; API pencarian publik gratis |
| Perplexity Agent API / Search API / Deep Research | Key Perplexity, atau key OpenRouter sebagai fallback Sonar | Bayar sesuai pemakaian; key langsung mengaktifkan Agent API dan Deep Research di latar belakang |
| Pencarian web | Key Brave Search | 2.000 query gratis/bulan |

### macOS Keychain (opsional)

Di macOS Anda bisa menyimpan key di Keychain sistem, bukan di file `.env`. Skill akan mengambilnya secara otomatis sebagai sumber dengan prioritas terendah — file `.env` dan environment proses tetap menang jika terjadi bentrok.

```bash
# Setup interaktif — meminta setiap key yang dikenal, lewati dengan input kosong
skills/searchit-research/scripts/setup-keychain.sh

# Atau simpan satu key secara manual
security add-generic-password -a "$USER" -s searchit-research-XAI_API_KEY -w "xai-..."

# Periksa / bersihkan
skills/searchit-research/scripts/setup-keychain.sh --list
skills/searchit-research/scripts/setup-keychain.sh --delete XAI_API_KEY
```

Item disimpan dengan nama service `searchit-research-<KEY>` untuk user saat ini. Di platform selain Darwin, loader tidak melakukan apa-apa, jadi tidak ada perubahan perilaku bagi pengguna Linux/Windows.

Sudah punya key dengan nama service Keychain yang berbeda? Atur pemetaan `SEARCHIT_RESEARCH_KEYCHAIN_ALIASES` yang tidak rahasia, seperti dijelaskan di [CONFIGURATION.md](../../CONFIGURATION.md#reusing-existing-macos-keychain-items), alih-alih menyalin secret.

Lihat [CONFIGURATION.md](../../CONFIGURATION.md) untuk matriks key lengkap per sumber, prioritas provider reasoning, dan prioritas backend pencarian web.

## Konfigurasi

Dua hal yang kemungkinan ingin Anda ketahui sejak hari pertama:

**Tempat file riset disimpan.** `SEARCHIT_RESEARCH_MEMORY_DIR` default-nya `~/Documents/SearchIT-Research/` (Windows: `C:\Users\<you>\Documents\SearchIT-Research\`). Ubah dengan mengatur env var tersebut ke path mana pun di shell Anda, atau `--save-dir <path>` per run. Gunakan `--output <file>` jika Anda membutuhkan hasil render di path yang tepat, dengan format yang dipilih oleh `--emit`. Gunakan `--save-suffix=<name>` untuk memisahkan beberapa variasi dari topik yang sama (mis. per klien). Setiap run dengan `--save-dir` menghasilkan `<slug>-raw[-suffix].md`. Opsional, jalankan `python3 skills/searchit-research/scripts/searchit_research.py --preflight` untuk meninjau rencana penulisan file tanpa memulai riset.

**Penyimpanan ringkasan setelah setiap giliran.** Plugin Claude Code mendaftarkan hook `Stop` (`.claude-plugin/hooks.json`) yang menjalankan `scripts/capture_brief_hook.py` setelah setiap giliran. Semuanya tetap di mesin Anda: saat sebuah giliran berakhir dengan ringkasan searchit-research yang selesai, hook ini menyimpan salinannya ke `SEARCHIT_RESEARCH_MEMORY_DIR`, dan tidak menulis apa pun pada giliran lain. Atur `SEARCHIT_RESEARCH_AUTO_CAPTURE=off` untuk menonaktifkannya. Host lain hanya mendapatkan hook ini jika Anda menjalankan `setup --install-hooks`.

**Output terstruktur untuk agent dan workflow.** Minta `/searchit-research` untuk JSON yang bisa dibaca mesin agar mendapatkan profil agent yang stabil dan berversi. Untuk penggunaan engine secara langsung di script atau pengembangan, jalankan `python3 skills/searchit-research/scripts/searchit_research.py "AI coding agents" --emit=json`; tambahkan `--json-profile=raw` hanya jika Anda membutuhkan dump `Report` internal yang tidak berversi. Lihat [referensi field ekspor JSON dan kebijakan versioning](../reference/json-export.md).

**Discovery tanpa topik.** Tanyakan `/searchit-research what's trending in AI agents?` untuk mendapatkan ringkasan discovery yang diurutkan, alih-alih meriset topik yang sudah Anda ketahui - di host agent, ini menjalankan protokol tiga perintah yang dinilai oleh host (model menamai topik, menyaring sampah, menilai kelayakan, dan menulis sudut pandang konten). Untuk penggunaan engine secara langsung di script atau cron, jalankan `python3 skills/searchit-research/scripts/searchit_research.py --discover "AI agents"` (sekali jalan: nama topik deterministik, tanpa sudut pandang); tambahkan `--emit=json` untuk kontrak discovery yang berversi. Discovery tidak bisa digabung dengan topik posisional maupun `--drill`.

**Pemantauan tren antar-run.** Mode default menghasilkan snapshot markdown baru di setiap run. Untuk mengumpulkan temuan dari waktu ke waktu, tambahkan `--store` agar tersimpan ke database SQLite, lalu gunakan [`scripts/watchlist.py`](../../skills/searchit-research/scripts/watchlist.py) untuk run terjadwal (dengan pengiriman opsional ke Slack / webhook saat ada temuan baru) dan [`scripts/briefing.py`](../../skills/searchit-research/scripts/briefing.py) untuk ringkasan harian / mingguan. Pola jadwal lengkapnya ada di [CONFIGURATION.md](../../CONFIGURATION.md#trend-monitoring---store--watchlist--briefings).

**Library riset yang bisa di-subscribe.** Minta `/searchit-research` untuk membangun feed library Anda, atau gunakan `python3 skills/searchit-research/scripts/searchit_research.py library feed` secara langsung untuk scripting dan pengembangan. Perintah ini mengubah ringkasan yang tersimpan menjadi `index.html`, `feed.xml` Atom lokal, dan halaman ringkasan yang mudah dibaca. Tambahkan `--publish` hanya jika Anda ingin indeks HTML dan halaman ringkasan di-hosting; publikasi bersifat opt-in eksplisit dan publik secara default. Agar feed Atom bisa di-subscribe, hosting direktori output yang dihasilkan di static host seperti GitHub Pages.

**Cari semua yang pernah Anda riset.** Tanyakan `/searchit-research search my library for MCP servers` atau `/searchit-research have I researched MCP servers before?`. Untuk penggunaan engine secara langsung, jalankan `python3 skills/searchit-research/scripts/searchit_research.py library search "MCP servers"`. Pencarian bersifat offline dan deterministik: ia mengindeks secara bertahap ringkasan tersimpan yang sama dengan yang dipakai feed library, menggabungkan temuan per-run yang cocok dari store, dan mengelompokkan hasil berdasarkan topik dan tanggal. Run baru juga menampilkan bagian ringkas **From your library** jika riset sebelumnya beririsan dengan topik saat ini; atur `SEARCHIT_RESEARCH_LIBRARY_CONTEXT=off` untuk menonaktifkan konteks pasif tersebut.

Script wrapper per klien dan subreddit category-peer kustom juga didokumentasikan di [CONFIGURATION.md](../../CONFIGURATION.md).

## Showcase: feed riset komunitas

Proyek aslinya mengumpulkan feed riset publik di [thread showcase mereka](https://github.com/mvanhorn/last30days-skill/issues/532).

## Cara kerjanya

1. **Anda mengetik sebuah topik.** Orang, perusahaan, produk, teknologi, "X vs Y." Apa saja.
2. **Agent menentukan siapa yang penting.** Menemukan handle X (termasuk para pendiri), repo GitHub, subreddit, hashtag TikTok, channel YouTube. Untuk "Kanye West" ia tahu r/hiphopheads, @kanyewest, dan "bully review" di YouTube. Untuk "OpenClaw" ia menemukan openclaw/openclaw di GitHub dan mengambil jumlah star secara live.
3. **Semua sumber dicari secara paralel.** Ekspansi multi-query. Hasil dinilai berdasarkan engagement, relevansi, dan kebaruan.
4. **Kedalaman yang tidak dimiliki yang lain.** Transkrip YouTube lengkap dari video reaksi. Komentar teratas Reddit beserta jumlah upvote. Caption TikTok. Peluang Polymarket. Bukan sekadar judul dan link.
5. **Berita yang sama, digabungkan.** Wireless Festival diumumkan di Reddit, dibahas di X, harga tiketnya di TikTok = satu kluster, bukan tiga item terpisah.
6. **Disintesis menjadi satu ringkasan.** Berdasarkan data spesifik. Dikutip per sumber. Diurutkan berdasarkan apa yang benar-benar direspons orang. Bukan "ini yang saya temukan." Melainkan "ini yang penting."
7. **Lalu ia menjadi pakar Anda.** Setelah satu run, sesi Claude Anda tahu semua yang diketahui komunitas. Ajukan pertanyaan lanjutan. Minta ia menulis prompt, menyusun draf email, merencanakan perjalanan, merancang arsitektur sistem - semuanya berdasarkan apa yang nyata saat ini.

## Open source

Lisensi MIT. Tanpa pelacakan. Tanpa analitik. Riset Anda tetap di mesin Anda (lihat Penanganan data di bawah).

Untuk perintah pengujian, lihat [CONTRIBUTING.md](../../CONTRIBUTING.md#tests).

Dibangun dengan Python 3.12+, yt-dlp, Node.js (klien Bird yang di-vendor untuk pencarian X), dan ScrapeCreators API. Arsitektur engine v3 oleh [@j-sperling](https://github.com/j-sperling). Berbasis [last30days](https://github.com/mvanhorn/last30days-skill) karya Matt Van Horn (MIT); lihat [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

Lihat [CONTRIBUTING.md](../../CONTRIBUTING.md) untuk membuka PR, [CONTRIBUTORS.md](../../CONTRIBUTORS.md) untuk daftar lengkap kontributor komunitas, dan [CHANGELOG.md](../../CHANGELOG.md) untuk riwayat versi.

## Penanganan data

Secara default skill berjalan sepenuhnya di mesin Anda — tidak ada data yang keluar kecuali ke API pencarian yang Anda panggil (Reddit, ScrapeCreators, dll.).

**treg.** Dengan key treg, treg (`treg.to`) menerima query pencarian Anda dan, pada pencarian orang, nama orang, pemberi kerja, dan handle LinkedIn. Panggilan ditagihkan ke saldo tim treg Anda. `TREG_DISCLOSURE=declined` di `~/.config/searchit-research/.env` membuat LinkedIn dan Amazon hanya berjalan jika diaktifkan secara eksplisit, dan `EXCLUDE_SOURCES=linkedin,amazon` mematikan keduanya.

**Reranking.** Dalam mode default `auto`, engine menggunakan kredensial yang tersedia untuk memilih provider reasoning. Ini termasuk key yang diwarisi dari shell Anda (`OPENAI_API_KEY`, `XAI_API_KEY`, `OPENROUTER_API_KEY`, `GOOGLE_API_KEY`, `GEMINI_API_KEY`, atau `GOOGLE_GENAI_API_KEY`), termasuk key yang Anda atur untuk tool lain. Jika sebuah provider terpilih, engine mengirimkan topik riset dan cuplikan yang masuk shortlist ke provider tersebut untuk penilaian relevansi. Jika tidak ada provider reasoning yang tersedia, penilaian tetap dilakukan secara lokal. Lihat [prioritas provider reasoning](../../CONFIGURATION.md#reasoning-provider-priority) untuk urutan pemilihan dan cara menjaga reranking tetap lokal.

**Store lokal.** Jika `SEARCHIT_RESEARCH_STORE=1` diatur, temuan disimpan ke database SQLite lokal bernama `research.db` di dalam direktori penyimpanan yang berlaku (`--save-dir` lebih diutamakan daripada `SEARCHIT_RESEARCH_MEMORY_DIR`). Jika tidak ada direktori penyimpanan yang berlaku, database-nya adalah `~/.local/share/searchit-research/research.db`. Mengaktifkan store tidak mengunggah database-nya ke layanan remote. Lihat [CONFIGURATION.md](../../CONFIGURATION.md#--store-flag) untuk detail retensi dan instruksi penghapusan, termasuk menghentikan pengguna database sebelum penghapusan.

**Pemeriksaan bintang GitHub.** Eksekusi interaktif yang memenuhi syarat mencatat penghitung lokal di `~/.config/searchit-research/star-prompt.json` sejak eksekusi pertama. Pada eksekusi ke-5+ selama 2+ hari, jika `gh` masuk ke akun `github.com` pribadi, engine menjalankan satu pemeriksaan baca-saja `GET /user/starred/Raditya-P/SearchIT` (tanpa mengirim topik atau data) untuk melewati akun yang sudah memberi bintang; jika tidak, menampilkan tautan repo satu kali. `--star-repo` hanya berjalan setelah konfirmasi eksplisit. Setel `SEARCHIT_RESEARCH_NO_STAR_PROMPT=1`, `DO_NOT_TRACK=1`, atau jalankan `--dismiss-star-prompt` untuk menonaktifkan.

Jika `/searchit-research` menghemat waktu riset Anda, <a href="https://github.com/Raditya-P/SearchIT/stargazers">beri bintang di GitHub</a> agar developer lain ikut menemukannya.

---

**SearchIT Research** · [github.com/Raditya-P/SearchIT](https://github.com/Raditya-P/SearchIT)
