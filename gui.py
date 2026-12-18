"""
gui.py — Final Version GUI
Temiz 4 sekme: Viral Bulucu | Hook Motoru | Video Üretici | Ayarlar
God Class yok. Her sekme bağımsız, core modüllere delege eder.
"""
import os
import threading
import datetime
import traceback
from pathlib import Path
from typing import Optional

import tkinter as tk
from tkinter import messagebox, filedialog

try:
    import customtkinter as ctk
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    CTK = True
except ImportError:
    CTK = False

try:
    from PIL import Image, ImageTk
    PIL_OK = True
except ImportError:
    PIL_OK = False

import config as cfg_module
from core.voice import ALL_VOICES

# ─── Sabitler ────────────────────────────────────────────────────────────────
VERSION    = "1.0.0"
FONT       = "Segoe UI"
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

C = {
    "bg":       "#0a0a0c",
    "panel":    "#111115",
    "panel2":   "#18181d",
    "border":   "#26262e",
    "accent":   "#e63946",
    "accent2":  "#f4a261",
    "green":    "#2dc653",
    "blue":     "#48cae4",
    "text":     "#ececec",
    "muted":    "#7a7a8a",
    "entry":    "#1a1a20",
}


# ─── Ana Uygulama ─────────────────────────────────────────────────────────────
class App:
    def __init__(self):
        self._running     = False
        self._clone_transcript = ""   # Klonlama transkripti hook motoruna aktarılır

        self._build_window()
        self._build_header()
        self._build_nav()
        self._build_content()
        self._build_log()
        self._show_tab("find")
        self._log_welcome()

    # ══════════════════════════════════════════════════════════════════════════
    # PENCERE & ÇERÇEVE
    # ══════════════════════════════════════════════════════════════════════════
    def _build_window(self):
        self.root = ctk.CTk() if CTK else tk.Tk()
        self.root.title(f"AI Viral Studio  v{VERSION}")
        self.root.geometry("1120x900")
        self.root.minsize(960, 780)
        if not CTK:
            self.root.configure(bg=C["bg"])

    def _build_header(self):
        hf = self._frame(self.root, C["panel"])
        hf.pack(fill="x")
        inn = self._frame(hf, C["panel"])
        inn.pack(fill="x", padx=24, pady=12)
        self._label(inn, "🎬  AI VIRAL STUDIO",
                    font=(FONT, 20, "bold"), fg=C["accent"], bg=C["panel"]).pack(side="left")
        self._label(inn, f"v{VERSION}  |  Edge-TTS • Whisper • Hormozi",
                    font=(FONT, 10), fg=C["muted"], bg=C["panel"]).pack(side="right")

    def _build_nav(self):
        nf = self._frame(self.root, C["panel2"])
        nf.pack(fill="x")

        self._tabs = {
            "find":    self._btn(nf, "🔥  Viral Bulucu",  lambda: self._show_tab("find"),  130),
            "hook":    self._btn(nf, "⚡  Hook Motoru",   lambda: self._show_tab("hook"),  130),
            "produce": self._btn(nf, "🎬  Üretici",       lambda: self._show_tab("produce"),110),
            "upload":  self._btn(nf, "☁️  YouTube",        lambda: self._show_tab("upload"), 100),
            "settings":self._btn(nf, "⚙️  Ayarlar",        lambda: self._show_tab("settings"),100),
        }
        for btn in self._tabs.values():
            btn.pack(side="left", padx=6, pady=8)

    def _build_content(self):
        self.content = self._frame(self.root, C["bg"])
        self.content.pack(fill="both", expand=True)

        self.frames = {}
        builders = {
            "find":     self._build_find,
            "hook":     self._build_hook,
            "produce":  self._build_produce,
            "upload":   self._build_upload,
            "settings": self._build_settings,
        }
        for name, builder in builders.items():
            f = self._frame(self.content, C["bg"])
            builder(f)
            self.frames[name] = f

    def _show_tab(self, name: str):
        for f in self.frames.values():
            f.pack_forget()
        self.frames[name].pack(fill="both", expand=True)
        if CTK:
            for n, btn in self._tabs.items():
                btn.configure(fg_color=C["accent"] if n == name else C["border"])

    # ══════════════════════════════════════════════════════════════════════════
    # SEKME 1 — VİRAL BULUCU
    # ══════════════════════════════════════════════════════════════════════════
    def _build_find(self, parent):
        top = self._frame(parent, C["bg"])
        top.pack(fill="x", padx=20, pady=14)
        self._label(top, "🔥  Viral Video Bulucu & Klonlayıcı",
                    font=(FONT, 14, "bold"), fg=C["accent2"]).pack(anchor="w")
        self._label(top, "Konuyu yaz → En çok izlenen Shorts'ları bul → Klonla",
                    fg=C["muted"]).pack(anchor="w", pady=(2, 10))

        row = self._frame(parent, C["bg"])
        row.pack(fill="x", padx=20, pady=4)
        self._label(row, "Konu:", fg=C["text"]).pack(side="left")
        self.find_query = tk.StringVar(value="motivasyon")
        self._entry(row, self.find_query, 240).pack(side="left", padx=10)
        self._label(row, "Adet:", fg=C["muted"]).pack(side="left")
        self.find_max = tk.StringVar(value="6")
        self._option(row, ["3", "6", "9", "12"], self.find_max, 65).pack(side="left", padx=8)

        self._label(row, "Kaynak:", fg=C["muted"]).pack(side="left")
        self.find_source = tk.StringVar(value="youtube")
        self._option(row, ["youtube", "pexels", "pixabay"], self.find_source, 100).pack(side="left", padx=8)

        self._btn(row, "🔍  Ara", self._on_find, 100, C["accent"]).pack(side="left", padx=12)

        # Thumbnail grid (scrollable)
        if CTK:
            self.thumb_frame = ctk.CTkScrollableFrame(parent, fg_color=C["panel2"], height=380)
        else:
            self.thumb_frame = tk.Frame(parent, bg=C["panel2"])
        self.thumb_frame.pack(fill="both", expand=True, padx=20, pady=10)

    def _on_find(self):
        q = self.find_query.get().strip()
        if not q:
            return
        n = int(self.find_max.get())
        src = getattr(self, "find_source", tk.StringVar(value="youtube")).get()
        self._run(lambda: self._pipeline_find(q, n, src))

    def _pipeline_find(self, query: str, max_n: int, source: str):
        from core.finder import search_viral, search_stock
        self.root.after(0, lambda: [w.destroy() for w in self.thumb_frame.winfo_children()])
        
        if source == "youtube":
            videos = search_viral(query, max_n, log=self._log)
        else:
            api_key = cfg_module.get(f"{source}_api_key", "")
            if not api_key:
                self._log(f"{source.capitalize()} API key eksik! Ayarlar sekmesinden ekleyin.", "err")
                return
            videos = search_stock(query, source, max_n, api_key, log=self._log)

        if not videos:
            self._log("Sonuç bulunamadı.", "warn"); return

        import requests
        from io import BytesIO

        col, row = 0, 0
        for v in videos:
            card = self._frame(self.thumb_frame, C["panel"])
            self.root.after(0, lambda c=card, r=row, cl=col:
                            c.grid(row=r, column=cl, padx=8, pady=8, sticky="nw"))

            # Thumbnail
            img = None
            try:
                r = requests.get(v["thumbnail"], timeout=8)
                img = Image.open(BytesIO(r.content)) if PIL_OK else None
            except Exception:
                pass

            if img and PIL_OK:
                img.thumbnail((230, 136), Image.LANCZOS)
                photo = (ctk.CTkImage(light_image=img, size=(230, 136))
                         if CTK else ImageTk.PhotoImage(img))
                lbl = (ctk.CTkLabel(card, image=photo, text="")
                       if CTK else tk.Label(card, image=photo, bg=C["panel"]))
                lbl.image = photo
                lbl.pack()
            else:
                self._label(card, "[ Önizleme Yok ]",
                            fg=C["muted"], width=26, height=7).pack()

            views_s = f"{v['views']:,}" if v["views"] else "?"
            self._label(card,
                        v["title"][:36] + ("…" if len(v["title"]) > 36 else ""),
                        font=(FONT, 9, "bold"), fg=C["text"]).pack(padx=4, pady=(4, 0))
            self._label(card, f"⏱ {v['duration']}s   👁 {views_s}",
                        fg=C["muted"], font=(FONT, 8)).pack()

            btn_row = self._frame(card, C["panel"])
            btn_row.pack(pady=6)
            self._btn(btn_row, "⬇ İndir",
                      lambda u=v["url"], s=v.get("source", "youtube"): self._on_dl_video(u, s), 90, "#1a6b3a").pack(side="left", padx=3)
            
            if v.get("source", "youtube") == "youtube":
                self._btn(btn_row, "🧬 Klonla",
                          lambda vd=v: self._on_clone(vd), 90, C["accent2"]).pack(side="left", padx=3)

            col += 1
            if col >= 3:
                col = 0; row += 1

        self._log(f"✅ {len(videos)} viral video bulundu.", "ok")

    def _on_dl_video(self, url: str, source: str = "youtube"):
        def _dl():
            from core.finder import download_video, download_stock_video
            if source == "youtube":
                out = download_video(url, str(OUTPUT_DIR), log=self._log)
            else:
                out = download_stock_video(url, str(OUTPUT_DIR), log=self._log)
            self._log(f"✅ İndirildi: {Path(out).name}", "ok")
        self._run(_dl)

    def _on_clone(self, video: dict):
        """Video sesi indir → Whisper deşifre → Hook motoruna geç."""
        self._show_tab("hook")
        self.hook_topic.set(video["title"][:60])
        self.hook_output.delete("1.0", "end")
        self.hook_output.insert("end", f"🧬 Klonlanıyor: {video['title']}\n")

        def _clone():
            import tempfile
            from core.finder import download_audio_only
            from core.transcriber import transcribe

            tmp = tempfile.mkdtemp()
            wav = os.path.join(tmp, "clone_audio.wav")
            try:
                download_audio_only(video["url"], wav, log=self._log)
                segments = transcribe(wav, model_size="tiny", log=self._log)
                text = " ".join(s["text"] for s in segments)
                self._clone_transcript = text
                self.root.after(0, lambda: self.hook_output.insert(
                    "end", f"\n👂 Deşifre: {text[:150]}...\n\n✅ Konu alanı dolduruldu. "
                           f"'Hook Üret' butonuna bas!\n"))
                self._log("Klonlama verisi hazır. Hook üretebilirsin.", "ok")
            except Exception as e:
                self._log(f"[KLON] Hata: {e}", "err")
            finally:
                import shutil; shutil.rmtree(tmp, ignore_errors=True)

        self._run(_clone)

    # ══════════════════════════════════════════════════════════════════════════
    # SEKME 2 — HOOK MOTORU
    # ══════════════════════════════════════════════════════════════════════════
    def _build_hook(self, parent):
        top = self._frame(parent, C["bg"])
        top.pack(fill="x", padx=20, pady=14)
        self._label(top, "⚡  Viral Hook Motoru",
                    font=(FONT, 14, "bold"), fg=C["accent2"]).pack(anchor="w")
        self._label(top, "29 kanıtlanmış hook şablonu. Anında, internetsiz, AI gerekmez.",
                    fg=C["muted"]).pack(anchor="w", pady=(2, 10))

        r1 = self._frame(parent, C["bg"])
        r1.pack(fill="x", padx=20, pady=4)
        self._label(r1, "Konu:", fg=C["text"]).pack(side="left")
        self.hook_topic = tk.StringVar(value="kripto para yatırımı")
        self._entry(r1, self.hook_topic, 320).pack(side="left", padx=10)
        self._label(r1, "Adet:", fg=C["muted"]).pack(side="left")
        self.hook_count = tk.StringVar(value="5")
        self._option(r1, ["3", "5", "7", "10"], self.hook_count, 65).pack(side="left", padx=8)
        self._btn(r1, "⚡ Hook Üret", self._on_hook_gen, 130, C["accent"]).pack(side="left", padx=12)

        self._label(parent, "Üretilen Hooklar — Kopyala, düzenle, Üretici sekmesine yapıştır:",
                    fg=C["muted"], font=(FONT, 9)).pack(anchor="w", padx=20, pady=(8, 2))
        self.hook_output = tk.Text(parent, height=16, bg=C["entry"], fg=C["text"],
                                   font=(FONT, 11), wrap="word",
                                   insertbackground=C["text"], relief="flat",
                                   padx=12, pady=10)
        self.hook_output.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # Seçilen hooku üreticiye gönder butonu
        btn_f = self._frame(parent, C["bg"])
        btn_f.pack(fill="x", padx=20, pady=(0, 10))
        self._btn(btn_f, "→ Seçili Hooku Üreticiye Gönder",
                  self._send_hook_to_producer, 260, C["accent2"]).pack(side="left")
        self._label(btn_f, "  (Hooku seç, metni seç, butona bas)",
                    fg=C["muted"], font=(FONT, 9)).pack(side="left")

    def _on_hook_gen(self):
        from core.hooks import generate_scripts
        topic = self.hook_topic.get().strip()
        if not topic:
            messagebox.showwarning("Hata", "Konu boş olamaz."); return
        count = int(self.hook_count.get())
        scripts = generate_scripts(topic, transcript=self._clone_transcript, count=count)
        self.hook_output.delete("1.0", "end")
        for i, s in enumerate(scripts, 1):
            self.hook_output.insert("end", f"--- SENARYO {i} ---\n", "info")
            self.hook_output.insert("end", f"[BAŞLIK / HOOK]:\n{s['hook']}\n\n", "ok")
            self.hook_output.insert("end", f"[GÖVDE METİN]:\n{s['body']}\n\n")
        self._log(f"✅ {count} tam senaryo üretildi.", "ok")

    def _send_hook_to_producer(self):
        try:
            selected = self.hook_output.get(tk.SEL_FIRST, tk.SEL_LAST).strip()
        except tk.TclError:
            messagebox.showinfo("Bilgi", "Önce hook metnini fare ile seçin."); return
        self.prod_text.delete("1.0", "end")
        self.prod_text.insert("1.0", selected)
        self._show_tab("produce")
        self._log("Hook 'Üretici' sekmesine gönderildi.", "ok")

    # ══════════════════════════════════════════════════════════════════════════
    # SEKME 3 — VİDEO ÜRETİCİ
    # ══════════════════════════════════════════════════════════════════════════
    def _build_produce(self, parent):
        top = self._frame(parent, C["bg"])
        top.pack(fill="x", padx=20, pady=14)
        self._label(top, "🎬  Video Üretici",
                    font=(FONT, 14, "bold"), fg=C["accent2"]).pack(anchor="w")
        self._label(top, "Arka plan video + metin → Tam otomatik Shorts üretimi",
                    fg=C["muted"]).pack(anchor="w", pady=(2, 10))

        # Video seçimi
        r1 = self._frame(parent, C["bg"])
        r1.pack(fill="x", padx=20, pady=4)
        self._label(r1, "Arka Plan Video:", fg=C["text"], width=16).pack(side="left")
        self.prod_video = tk.StringVar()
        self._entry(r1, self.prod_video, 320).pack(side="left", padx=8)
        self._btn(r1, "📂 Seç", lambda: self.prod_video.set(
            filedialog.askopenfilename(filetypes=[("Video", "*.mp4 *.avi *.mov *.mkv")])),
            70, C["border"]).pack(side="left")

        # Seslendirilecek metin
        self._label(parent, "Seslendirilecek Metin (Hook):", fg=C["text"],
                    font=(FONT, 10)).pack(anchor="w", padx=20, pady=(10, 2))
        self.prod_text = tk.Text(parent, height=4, bg=C["entry"], fg=C["text"],
                                 font=(FONT, 11), wrap="word",
                                 insertbackground=C["text"], relief="flat",
                                 padx=10, pady=8)
        self.prod_text.pack(fill="x", padx=20, pady=(0, 6))
        self.prod_text.insert("1.0", "Hayatını değiştiren 5 alışkanlık. Biri bile seni dönüştürür.")

        # Ses & BGM satırı
        r2 = self._frame(parent, C["bg"])
        r2.pack(fill="x", padx=20, pady=4)
        self._label(r2, "Ses (Edge-TTS):", fg=C["text"], width=16).pack(side="left")
        self.prod_voice = tk.StringVar(value="tr-TR-EmelNeural")
        voice_names = list(ALL_VOICES.keys())
        voice_vals  = list(ALL_VOICES.values())
        self.prod_voice_name = tk.StringVar(value=voice_names[0])
        self._option(r2, voice_names, self.prod_voice_name, 220).pack(side="left", padx=8)

        r3 = self._frame(parent, C["bg"])
        r3.pack(fill="x", padx=20, pady=4)
        self._label(r3, "Arka Plan Müzik:", fg=C["text"], width=16).pack(side="left")
        self.prod_bgm = tk.StringVar()
        self._entry(r3, self.prod_bgm, 280).pack(side="left", padx=8)
        self._btn(r3, "📂 Seç", lambda: self.prod_bgm.set(
            filedialog.askopenfilename(filetypes=[("Audio", "*.mp3 *.wav")])),
            70, C["border"]).pack(side="left")

        # Seçenekler
        opts_f = self._frame(parent, C["panel2"])
        opts_f.pack(fill="x", padx=20, pady=10)
        self._label(opts_f, "Özellikler:", fg=C["accent"], font=(FONT, 10, "bold")).pack(
            side="left", padx=10, pady=8)

        self.opt_face  = self._checkbox(opts_f, "Yüz Takibi (9:16)", True)
        self.opt_zoom  = self._checkbox(opts_f, "Ken Burns Zoom", True)
        self.opt_subs  = self._checkbox(opts_f, "Hormozi Altyazı", True)
        self.opt_sharp = self._checkbox(opts_f, "HD Keskinleştirme", True)
        for w in [self.opt_face, self.opt_zoom, self.opt_subs, self.opt_sharp]:
            w.pack(side="left", padx=10)

        # Çıktı adı
        r4 = self._frame(parent, C["bg"])
        r4.pack(fill="x", padx=20, pady=4)
        self._label(r4, "Çıktı Adı:", fg=C["muted"], width=16).pack(side="left")
        self.prod_out_name = tk.StringVar(value="viral_video.mp4")
        self._entry(r4, self.prod_out_name, 220).pack(side="left", padx=8)

        self._btn(parent, "🚀  Viral Video Üret", self._on_produce,
                  280, C["accent"], font=(FONT, 13, "bold")).pack(pady=18)

    def _on_produce(self):
        video   = self.prod_video.get().strip()
        text    = self.prod_text.get("1.0", "end").strip()
        bgm     = self.prod_bgm.get().strip() or None
        out_name = self.prod_out_name.get().strip() or "viral_video.mp4"

        # Ses adını isimden al
        voice_name = self.prod_voice_name.get()
        voice_id   = ALL_VOICES.get(voice_name, "tr-TR-EmelNeural")

        if not video or not Path(video).exists():
            messagebox.showwarning("Hata", "Lütfen geçerli bir video dosyası seçin."); return
        if not text:
            messagebox.showwarning("Hata", "Seslendirilecek metin boş olamaz."); return

        output_path = str(OUTPUT_DIR / out_name)

        from core import pipeline
        self._run(lambda: pipeline.run(
            video_path=video,
            voice_text=text,
            output_path=output_path,
            voice=voice_id,
            bgm_path=bgm,
            use_face_crop=self._getopt(self.opt_face),
            use_zoom=self._getopt(self.opt_zoom),
            use_subtitles=self._getopt(self.opt_subs),
            use_sharpen=self._getopt(self.opt_sharp),
            whisper_model=cfg_module.get("whisper_model", "tiny"),
            log=self._log,
        ))

    # ══════════════════════════════════════════════════════════════════════════
    # SEKME 4 — YOUTUBE YÜKLEME
    # ══════════════════════════════════════════════════════════════════════════
    def _build_upload(self, parent):
        top = self._frame(parent, C["bg"])
        top.pack(fill="x", padx=20, pady=14)
        self._label(top, "☁️  YouTube'a Yükle",
                    font=(FONT, 14, "bold"), fg=C["accent2"]).pack(anchor="w")
        self._label(top, "Ürettiğin videoyu doğrudan YouTube'a yükle.",
                    fg=C["muted"]).pack(anchor="w", pady=(2, 10))

        r1 = self._frame(parent, C["bg"])
        r1.pack(fill="x", padx=20, pady=6)
        self._label(r1, "Video:", fg=C["text"], width=10).pack(side="left")
        self.up_video = tk.StringVar()
        self._entry(r1, self.up_video, 360).pack(side="left", padx=8)
        self._btn(r1, "📂", lambda: self.up_video.set(
            filedialog.askopenfilename(filetypes=[("MP4", "*.mp4")])),
            40, C["border"]).pack(side="left")

        r2 = self._frame(parent, C["bg"])
        r2.pack(fill="x", padx=20, pady=6)
        self._label(r2, "Başlık:", fg=C["text"], width=10).pack(side="left")
        self.up_title = tk.StringVar()
        self._entry(r2, self.up_title, 420).pack(side="left", padx=8)

        r3 = self._frame(parent, C["bg"])
        r3.pack(fill="x", padx=20, pady=6)
        self._label(r3, "Açıklama:", fg=C["text"], width=10).pack(side="left")
        self.up_desc = tk.StringVar(value="#shorts #viral #trending")
        self._entry(r3, self.up_desc, 420).pack(side="left", padx=8)

        r4 = self._frame(parent, C["bg"])
        r4.pack(fill="x", padx=20, pady=6)
        self._label(r4, "Etiketler:", fg=C["muted"], width=10).pack(side="left")
        self.up_tags = tk.StringVar(value="shorts,viral,trending,motivation")
        self._entry(r4, self.up_tags, 420).pack(side="left", padx=8)
        self._label(r4, "(virgülle ayır)", fg=C["muted"], font=(FONT, 9)).pack(side="left", padx=6)

        self._btn(parent, "☁️  YouTube'a Yükle", self._on_upload,
                  220, "#FF0000", font=(FONT, 12, "bold")).pack(pady=20)

    def _on_upload(self):
        v = self.up_video.get().strip()
        t = self.up_title.get().strip()
        d = self.up_desc.get().strip()
        tags = [x.strip() for x in self.up_tags.get().split(",") if x.strip()]
        if not v or not t:
            messagebox.showwarning("Hata", "Video ve başlık zorunludur."); return
        from core.uploader import upload
        self._run(lambda: upload(
            video_path=v, title=t, description=d, tags=tags,
            client_secret_file=cfg_module.get("youtube_client_secret") or "client_secret.json",
            log=self._log,
        ))

    # ══════════════════════════════════════════════════════════════════════════
    # SEKME 5 — AYARLAR
    # ══════════════════════════════════════════════════════════════════════════
    def _build_settings(self, parent):
        top = self._frame(parent, C["bg"])
        top.pack(fill="x", padx=20, pady=14)
        self._label(top, "⚙️  Ayarlar",
                    font=(FONT, 14, "bold"), fg=C["accent2"]).pack(anchor="w")

        current = cfg_module.load()

        fields = [
            ("Pexels API Key:",     "pexels_api_key",     400),
            ("Pixabay API Key:",    "pixabay_api_key",    400),
            ("YouTube Secret (JSON yolu):", "youtube_client_secret", 400),
        ]
        self._cfg_vars = {}
        for label, key, width in fields:
            row = self._frame(parent, C["bg"])
            row.pack(fill="x", padx=20, pady=6)
            self._label(row, label, fg=C["text"], width=24).pack(side="left")
            var = tk.StringVar(value=current.get(key, ""))
            self._entry(row, var, width).pack(side="left", padx=8)
            self._cfg_vars[key] = var

        r_w = self._frame(parent, C["bg"])
        r_w.pack(fill="x", padx=20, pady=6)
        self._label(r_w, "Whisper Modeli:", fg=C["text"], width=24).pack(side="left")
        self.cfg_whisper = tk.StringVar(value=current.get("whisper_model", "tiny"))
        self._option(r_w, ["tiny", "base", "small", "medium"], self.cfg_whisper, 100).pack(side="left", padx=8)
        self._label(r_w, "← tiny = hızlı, medium = doğru", fg=C["muted"], font=(FONT, 9)).pack(side="left")

        self._btn(parent, "💾  Kaydet", self._on_save_settings, 160, C["green"]).pack(padx=20, pady=20, anchor="w")

    def _on_save_settings(self):
        cfg = cfg_module.load()
        for key, var in self._cfg_vars.items():
            cfg[key] = var.get().strip()
        cfg["whisper_model"] = self.cfg_whisper.get()
        cfg_module.save(cfg)
        self._log("✅ Ayarlar kaydedildi.", "ok")

    # ══════════════════════════════════════════════════════════════════════════
    # LOG PANELİ
    # ══════════════════════════════════════════════════════════════════════════
    def _build_log(self):
        # Progress bar
        pb_frame = self._frame(self.root, C["bg"])
        pb_frame.pack(fill="x", padx=20, pady=(0, 4))
        self._prog_var = tk.DoubleVar(value=0.0)
        if CTK:
            self._progress = ctk.CTkProgressBar(pb_frame, variable=self._prog_var,
                                                  fg_color=C["border"], progress_color=C["accent"])
            self._progress.pack(fill="x")

        # Log kutusu
        log_frame = self._frame(self.root, C["panel"])
        log_frame.pack(fill="x", padx=20, pady=(0, 8))
        self.log_box = tk.Text(log_frame, height=7, bg=C["panel"], fg=C["text"],
                               font=(FONT, 9), state="disabled", relief="flat",
                               padx=8, pady=6)
        sb = tk.Scrollbar(log_frame, command=self.log_box.yview, bg=C["border"])
        self.log_box.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.log_box.pack(fill="both", expand=True)
        for tag, color in [("ok",C["green"]),("err",C["accent"]),
                           ("warn",C["accent2"]),("info",C["blue"]),("dim",C["muted"])]:
            self.log_box.tag_config(tag, foreground=color)

        # Status bar
        sf = self._frame(self.root, C["panel2"])
        sf.pack(fill="x", side="bottom")
        self.status_var = tk.StringVar(value="Hazır")
        self._label(sf, textvariable=self.status_var, fg=C["muted"],
                    bg=C["panel2"]).pack(side="left", padx=12, pady=4)
        self._btn(sf, "📂 Çıktı Klasörü", lambda: os.startfile(str(OUTPUT_DIR)) if os.name=="nt" else None,
                  140, C["border"]).pack(side="right", padx=12, pady=4)

    # ══════════════════════════════════════════════════════════════════════════
    # YARDIMCI METODLAR
    # ══════════════════════════════════════════════════════════════════════════
    def _log(self, msg: str, tag: str = ""):
        def _do():
            self.log_box.configure(state="normal")
            ts = datetime.datetime.now().strftime("%H:%M:%S")
            self.log_box.insert("end", f"[{ts}] {msg}\n", tag or "")
            self.log_box.see("end")
            self.log_box.configure(state="disabled")
        self.root.after(0, _do)

    def _set_prog(self, val: float):
        self.root.after(0, lambda: self._prog_var.set(val))

    def _set_stat(self, msg: str):
        self.root.after(0, lambda: self.status_var.set(msg))

    def _run(self, fn):
        if self._running:
            messagebox.showwarning("Meşgul", "Bir işlem zaten devam ediyor."); return
        self._running = True
        self._set_prog(0.1)
        self._set_stat("İşleniyor...")

        def _wrapper():
            try:
                fn()
                self._set_prog(1.0)
            except Exception as e:
                self._log(f"HATA: {e}", "err")
                self._log(traceback.format_exc(), "dim")
                self._set_prog(0.0)
            finally:
                self._running = False
                self._set_stat("Hazır")

        threading.Thread(target=_wrapper, daemon=True).start()

    def _log_welcome(self):
        self._log(f"AI Viral Studio v{VERSION} başlatıldı.", "info")
        deps = [("faster-whisper","faster_whisper"),("edge-tts","edge_tts"),
                ("yt-dlp","yt_dlp"),("moviepy","moviepy"),("cv2","cv2")]
        for name, mod in deps:
            try:
                __import__(mod)
                self._log(f"  ✓ {name}", "ok")
            except ImportError:
                self._log(f"  ✗ {name}  →  pip install {name}", "warn")

    # ── Widget fabrika metodları ─────────────────────────────────────────────
    def _frame(self, parent, bg):
        return (ctk.CTkFrame(parent, fg_color=bg, corner_radius=0)
                if CTK else tk.Frame(parent, bg=bg))

    def _label(self, parent, text="", **kw):
        if CTK:
            return ctk.CTkLabel(parent,
                text=text if not kw.get("textvariable") else "",
                text_color=kw.get("fg", C["text"]),
                font=kw.get("font"),
                textvariable=kw.get("textvariable"),
                width=kw.get("width", 0))
        return tk.Label(parent, text=text, bg=kw.get("bg", C["bg"]), **kw)

    def _entry(self, parent, var, width=200):
        return (ctk.CTkEntry(parent, textvariable=var, width=width, fg_color=C["entry"])
                if CTK else tk.Entry(parent, textvariable=var, width=width//8, bg=C["entry"],
                                     fg=C["text"], insertbackground=C["text"]))

    def _btn(self, parent, text, cmd, width=120, bg=None, **kw):
        bg = bg or C["border"]
        fnt = kw.get("font", (FONT, 10))
        return (ctk.CTkButton(parent, text=text, command=cmd, fg_color=bg, width=width, font=fnt)
                if CTK else tk.Button(parent, text=text, command=cmd, bg=bg, width=width//8,
                                      fg=C["text"], font=fnt, relief="flat"))

    def _option(self, parent, values, var, width=120):
        return (ctk.CTkOptionMenu(parent, values=values, variable=var,
                                   width=width, fg_color=C["entry"])
                if CTK else tk.OptionMenu(parent, var, *values))

    def _checkbox(self, parent, text, default=False):
        if CTK:
            cb = ctk.CTkCheckBox(parent, text=text, text_color=C["text"],
                                  fg_color=C["accent"], hover_color=C["accent2"])
            if default: cb.select()
            return cb
        else:
            var = tk.BooleanVar(value=default)
            tk.Checkbutton(parent, text=text, variable=var,
                           bg=C["panel2"], fg=C["text"], selectcolor=C["border"]).pack(side="left")
            return var

    def _getopt(self, widget) -> bool:
        if CTK:
            return bool(widget.get())
        elif isinstance(widget, tk.BooleanVar):
            return widget.get()
        return False

    def run(self):
        self.root.mainloop()
