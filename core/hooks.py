"""
hooks.py — 29 kanıtlanmış viral hook şablonu + tam senaryo üretimi.
AI modeline gerek yok. Anında, internetsiz çalışır.
"""
import random
import re
from typing import List, Dict

# ─── Hook Şablonları (Dikkat Çekici Açılış Cümlesi) ─────────────────────────
HOOKS: List[str] = [
    # MERAK AÇICALAR
    "{konu} hakkında kimsenin söylemediği {sayi} gerçek.",
    "{yil} yıl {konu} yaptım. Öğrendiklerimi şimdi anlatıyorum.",
    "{konu} ile ilgili yanlış bildiğin {sayi} şey var.",
    "Bu videoyu izlemeden önce {konu} hakkında hiçbir şey bilmiyordun.",
    "{konu}'da herkesin yaptığı {sayi} büyük hata.",
    # ACIYI AÇICALAR
    "{konu}'dan para kazanamıyorsan sebebi bu.",
    "{konu} seni neden yoruyor? Asıl sebep şu.",
    "Hâlâ {konu}'da ilerleme kaydedemiyorsan bu videoyu izle.",
    "{konu}'da başarısız olanların yüzde doksanı bunu bilmiyor.",
    "Bu {sayi} hatayı yapıyorsan {konu}'da asla ilerleyemezsin.",
    # RAKAM / LİSTE
    "{konu} için {sayi} ipucu. Biri bile seni değiştirir.",
    "Günde {sayi} dakika. {konu}'da fark yaratmak bu kadar basit.",
    "{sayi} adımda {konu}'da uzman ol.",
    "{konu} için {sayi} araç. Hepsi ücretsiz.",
    "Bu {sayi} alışkanlık {konu}'da her şeyi değiştirir.",
    # KARŞITLIK
    "Zenginler {konu}'ı böyle kullanıyor. Biz böyle.",
    "Uzmanlar {konu}'da bunu yapıyor. Sen ne yapıyorsun?",
    "Başarılılar {konu}'ı öğrenmek için para öder. Sen bedavaya alabilirsin.",
    "{konu}'da {yil} yılda öğrendiklerimi sen {sayi} dakikada öğreneceksin.",
    "Yanlış bilen {konu}'dan kaçıyor. Doğru bilen para kazanıyor.",
    # HİKAYE
    "{yil} yıl önce {konu} hakkında hiçbir şey bilmiyordum. Şimdi bak.",
    "Bir gün {konu} ile uğraşırken her şeyi değiştiren şeyi keşfettim.",
    "Bana '{konu} işe yaramaz' diyene kadar bunu bilmiyordum.",
    "Herkes bana '{konu} çalışmaz' dedi. Yanılıyorlardı.",
    "{konu} beni mahvedecekti. Bunun yerine hayatımı değiştirdi.",
    # POLEMİK
    "{konu} hakkında öğretilen her şey yanlış.",
    "Bu videodan sonra {konu}'a bakışın değişecek.",
    "{konu} için tavsiye aldığın herkes seni yanıltıyor.",
    "Eğer {konu} bu kadar kolay olsaydı herkes yapardı. İşte sırrı:",
]

# ─── Gövde Metin Şablonları (Hook'tan sonra gelen açıklama) ─────────────────
# Her şablon, hook'u mantıklı şekilde tamamlayan 3-5 cümle içerir.
BODY_TEMPLATES: List[str] = [
    (
        "Çoğu insan {konu}'a başlamadan önce {sayi} yıl bekliyor çünkü nereden başlayacağını bilmiyor. "
        "Ama gerçek şu ki, doğru adımı bilirsen bu iş düşündüğünden çok daha kolay. "
        "Sana bugün bunu anlatacağım. Hazırsan devam et."
    ),
    (
        "{konu} dünyasında {sayi} farklı yöntem var. "
        "Ama bunların sadece {sayi_kucuk} tanesi gerçekten işe yarıyor. "
        "Geri kalanlar zamanını ve paranı çalıyor. "
        "Bu videoda sana sadece işe yarayanları göstereceğim."
    ),
    (
        "Ben de bir zamanlar tam olarak senin yerindeydim. "
        "{konu} konusunda ne yapacağımı bilmiyor, yanlış insanların tavsiyelerini dinliyordum. "
        "Ta ki şunu keşfedene kadar. "
        "Şimdi dikkatini ver çünkü bu bilgi bedava verilmez."
    ),
    (
        "Araştırmalar gösteriyor ki {konu}'da başarılı olanların ortak {sayi} alışkanlığı var. "
        "Bu alışkanlıkları hayatına katman için büyük bir zaman ya da para harcaman gerekmiyor. "
        "Tek ihtiyacın doğru bilgi. Hadi başlayalım."
    ),
    (
        "{konu}'da {yil} yıldır çalışıyorum. "
        "Bu sürede yüzlerce insanın aynı hataları tekrar tekrar yaptığını gördüm. "
        "Bu hataları bilseydin, şu an çok farklı bir yerde olurdun. "
        "Ama şimdi seni bu döngüden çıkaracağım."
    ),
    (
        "Sana kısa ve öz anlatacağım çünkü zamanın değerli. "
        "{konu} için bilmen gereken {sayi} şey var. "
        "Bu {sayi} şeyi öğrenen insanlar {yil} yıl sonra bambaşka bir yerde oluyor. "
        "Dikkatini ver."
    ),
    (
        "İnsanlar {konu}'u karmaşık sanıyor. Değil. "
        "Bunu karmaşık göstermek isteyenler var çünkü basit olduğunu öğrenirsen onlara ihtiyacın kalmaz. "
        "Sana gerçeği anlatacağım."
    ),
]


# ─── Yardımcı ────────────────────────────────────────────────────────────────
def _extract_keywords(transcript: str, n: int = 2) -> List[str]:
    stop = {"ve","bir","bu","da","de","ki","mi","mı","mu","mü","için","ile","ne",
            "o","ben","sen","biz","siz","onlar","ama","ya","şu","hem","hiç","ise",
            "olan","olarak","gibi","kadar","daha","çok","en","nasıl","neden","evet","hayır"}
    words = re.findall(r'\b[a-zA-ZçğıöşüÇĞİÖŞÜ]{4,}\b', transcript.lower())
    freq: Dict[str, int] = {}
    for w in words:
        if w not in stop:
            freq[w] = freq.get(w, 0) + 1
    return sorted(freq, key=freq.get, reverse=True)[:n]  # type: ignore


def _fill(template: str, konu: str) -> str:
    sayi       = random.choice([3, 5, 7, 10, 12, 15])
    sayi_kucuk = random.choice([2, 3])
    yil        = random.choice([3, 5, 7, 10])
    return (template
            .replace("{konu}",       konu)
            .replace("{sayi_kucuk}", str(sayi_kucuk))
            .replace("{sayi}",       str(sayi))
            .replace("{yil}",        str(yil)))


# ─── Ana Fonksiyon ────────────────────────────────────────────────────────────
def generate_scripts(
    topic: str,
    transcript: str = "",
    count: int = 5
) -> List[Dict[str, str]]:
    """
    Tam seslendirme senaryosu üretir.

    Her senaryo şunları içerir:
      - "hook"   : Dikkat çekici açılış cümlesi (Başlık / Hook)
      - "body"   : Konuyu açıklayan gövde metin (3-5 cümle)
      - "script" : Hook + Body birleşimi → Direkt TTS'e gönderilecek metin

    Returns: [{"hook": str, "body": str, "script": str}, ...]
    """
    if not topic.strip():
        raise ValueError("Konu boş olamaz.")

    konu = topic.strip()
    if transcript and len(transcript) > 50:
        kws = _extract_keywords(transcript)
        if kws:
            konu = f"{konu} ({', '.join(kws)})"

    hook_pool = random.sample(HOOKS, min(count, len(HOOKS)))
    body_pool = random.choices(BODY_TEMPLATES, k=count)

    results = []
    for hook_tmpl, body_tmpl in zip(hook_pool, body_pool):
        hook   = _fill(hook_tmpl, konu)
        body   = _fill(body_tmpl, konu)
        script = f"{hook}\n\n{body}"
        results.append({"hook": hook, "body": body, "script": script})

    return results


# Geriye dönük uyumluluk için (eski kod varsa)
def generate_hooks(topic: str, transcript: str = "", count: int = 5) -> List[str]:
    return [s["hook"] for s in generate_scripts(topic, transcript, count)]
