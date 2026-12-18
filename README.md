# AI Viral Studio

**AI Viral Studio**, YouTube Shorts ve dikey (9:16) kısa video üretim sürecini tek bir masaüstü arayüzde birleştiren, modüler ve açık kaynaklı bir Python otomasyon aracıdır. İçerik bulma, hook/senaryo hazırlama, Türkçe seslendirme, kelime bazlı altyazı üretimi, akıllı dikey kırpma ve YouTube'a yükleme adımlarını uçtan uca otomatikleştirir.

> **Güvenlik:** Bu depoda hiçbir API anahtarı, OAuth kimlik bilgisi veya kişisel veri bulunmaz. Tüm anahtarlar yalnızca yerel makinenizde tutulur ve `.gitignore` ile sürüm kontrolünden hariç bırakılır.

---

## Projenin Amacı

Kısa video üretiminde tekrar eden teknik adımları (video arama, dikey formata uyarlama, seslendirme, altyazı zamanlama ve yükleme) otomatikleştirerek içerik üreticilerinin kurgu ve araçlar arası geçiş yerine fikir ve kaliteye odaklanmasını sağlar.

---

## İş Akışı (Pipeline)

```mermaid
flowchart LR
    A["1. Kaynak Video\n(yt-dlp / Pexels / Pixabay)"] --> B["2. Hook & Senaryo\n(29 şablon, çevrimdışı)"]
    B --> C["3. Türkçe Seslendirme\n(Edge-TTS)"]
    C --> D["4. Transkripsiyon\n(faster-whisper + FFmpeg)"]
    A --> E["5. Akıllı 9:16 Kırpma\n(OpenCV Yüz Takibi + Ken Burns)"]
    D --> F["6. Hormozi Stili Altyazı\n(ASS + FFmpeg)"]
    E --> F
    F --> G["7. Çıktı (output/)"]
    G --> H["8. YouTube Yükleme\n(Data API v3, isteğe bağlı)"]
```

| Aşama | Modül | Görev |
| :--- | :--- | :--- |
| Kaynak Bulma | `core/finder.py` | `yt-dlp` ile viral Shorts arama/indirme veya Pexels/Pixabay stok video çekme |
| Senaryo | `core/hooks.py` | AI modeli gerektirmeden 29 kanıtlanmış hook şablonu ile anında senaryo üretme |
| Seslendirme | `core/voice.py` | Microsoft Edge-TTS (`tr-TR-EmelNeural` / `tr-TR-AhmetNeural`) ile ücretsiz Türkçe ses |
| STT / Hizalama | `core/transcriber.py` | FFmpeg ile ses çıkarımı ve `faster-whisper` ile hızlı metin-zaman eşleştirme |
| Dikey Format | `core/reframe.py` | OpenCV Haar Cascade yüz takibi ile 1080×1920 kırpma ve Ken Burns zoom |
| Altyazı | `core/subtitler.py` | Vurgulu Hormozi stili `.ass` altyazı üretimi ve FFmpeg ile videoya yakma |
| Orkestrasyon | `core/pipeline.py` | Tüm üretim adımlarını sıralı ve kontrollü biçimde yönetme |
| Yükleme | `core/uploader.py` | OAuth 2.0 üzerinden YouTube Data API v3 ile doğrudan video yükleme |

---

## Gereksinimler

- **Python 3.10+** (önerilen: 3.12)
- **FFmpeg** (sistem `PATH` değişkeninde erişilebilir olmalı)
- İnternet bağlantısı (yalnızca `edge-tts`, video arama ve isteğe bağlı YouTube yükleme için)

---

## Kurulum

1. **Depoyu klonlayın:**
   ```powershell
   git clone https://github.com/VeyselSafetoglu/AI-Viral-Studio.git
   cd AI-Viral-Studio
   ```

2. **Sanal ortam oluşturun (önerilir):**
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Python bağımlılıklarını yükleyin:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **FFmpeg kurulumunu doğrulayın:**
   ```powershell
   ffmpeg -version
   ```

---

## API Anahtarlarını ve YouTube Bağlantısını Ayarlama

Tüm API anahtarları **isteğe bağlıdır**; sadece kullanacağınız özellikler için gereklidir.

### 1. Yapılandırma dosyasını oluşturun
`config.example.json` dosyasını `config.json` adıyla kopyalayın (veya uygulama içindeki **Ayarlar** sekmesinden doğrudan girip kaydedin):

```powershell
copy config.example.json config.json
```

```json
{
  "pexels_api_key": "",
  "pixabay_api_key": "",
  "youtube_client_secret": "client_secret.json",
  "edge_tts_voice": "tr-TR-EmelNeural",
  "whisper_model": "tiny",
  "output_dir": "output",
  "temp_dir": "temp"
}
```

### 2. Stok Video API Anahtarları (İsteğe Bağlı)
- **Pexels:** [pexels.com/api](https://www.pexels.com/api/) üzerinden ücretsiz hesap açıp API anahtarınızı alın ve `pexels_api_key` alanına yazın.
- **Pixabay:** [pixabay.com/api/docs](https://pixabay.com/api/docs/) üzerinden ücretsiz API anahtarınızı alın ve `pixabay_api_key` alanına yazın.

> `yt-dlp` ile video arama/indirme ve çevrimdışı hook/altyazı özellikleri API anahtarı **gerektirmez**.

### 3. YouTube Data API v3 Kurulumu (Otomatik Yükleme İçin)
1. [Google Cloud Console](https://console.cloud.google.com/) üzerinde yeni bir proje oluşturun.
2. **APIs & Services → Library** bölümünden **YouTube Data API v3** servisini etkinleştirin.
3. **OAuth consent screen** ekranını yapılandırın (Test kullanıcılarına kendi Google hesabınızı ekleyin).
4. **Credentials → Create Credentials → OAuth client ID** adımlarından uygulama türünü **Desktop app** olarak seçin.
5. İndirilen JSON dosyasını proje kök dizinine **`client_secret.json`** adıyla kaydedin.
6. İlk yükleme sırasında tarayıcınız açılır ve sizden OAuth onayı istenir. Onay sonrasında yerel olarak **`youtube_token.pkl`** oluşturulur.

---

## Çalıştırma

Windows'ta doğrudan başlatıcıyı kullanabilirsiniz:

```powershell
.\baslat.bat
```

veya terminalden:

```powershell
python main.py
```

Üretilen videolar `output/` klasörüne kaydedilir.

---

## Proje Yapısı

```text
AI-Viral-Studio/
├── main.py              # Uygulama giriş noktası
├── gui.py               # CustomTkinter masaüstü arayüzü
├── config.py            # Yerel config.json yönetimi
├── config.example.json  # Boş yapılandırma şablonu
├── requirements.txt     # Python bağımlılıkları
├── baslat.bat           # Windows hızlı başlatıcı
├── .gitignore           # Gizli dosyalar ve medya hariç tutma kuralları
└── core/
    ├── finder.py        # yt-dlp ve Pexels/Pixabay video arama
    ├── hooks.py         # 29 viral hook şablonu ve senaryo üretimi
    ├── voice.py         # Microsoft Edge-TTS seslendirme
    ├── transcriber.py   # faster-whisper transkripsiyon ve FFmpeg ses çıkarımı
    ├── reframe.py       # OpenCV yüz takipli 9:16 kırpma + Ken Burns zoom
    ├── subtitler.py     # Hormozi stili ASS altyazı üretimi ve yakma
    ├── pipeline.py      # Uçtan uca üretim orkestrasyonu
    └── uploader.py      # YouTube Data API v3 yükleyici
```

---

## Güvenlik ve Gizlilik

Aşağıdaki dosyalar `.gitignore` tarafından otomatik olarak dışarıda bırakılır:
- `config.json` (API anahtarlarınız)
- `client_secret.json` / `client_secrets.json` (Google OAuth istemci dosyası)
- `youtube_token.pkl` / `yt_token.json` (oturum token'ları)
- `output/`, `temp/` ve üretilen tüm medya dosyaları (`.mp4`, `.mp3`, `.wav`, `.ass`, `.srt`)

Bu dosyaları hiçbir zaman herkese açık bir Git deposuna yüklemeyin.
