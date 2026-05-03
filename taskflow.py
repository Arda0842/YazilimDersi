# ==============================================================================
# taskflow.py — TaskFlow v1.0
# ==============================================================================
# Proje   : Terminal tabanlı görev yöneticisi
# Versiyon: 1.0.0
# Amaç    : Fonksiyonlar, döngüler, veri yapıları ve hata yönetimi konularını
#           gerçek bir projede uygulayan, okunabilir ve sürdürülebilir kod.
#
# Mimari:
#   - Sabitler       : Dosyanın en üstü — değiştirilmesi kolay
#   - Veri katmanı   : JSON okuma/yazma, görev CRUD işlemleri
#   - Görünüm katmanı: Ekrana yazma fonksiyonları
#   - Kontrol katmanı: Komut ayrıştırma, ana döngü
#
# Kullanım:
#   python taskflow.py
# ==============================================================================

import json    # Python standart kütüphanesi — JSON okuma ve yazma için
import os      # Python standart kütüphanesi — Dosya sistemi işlemleri için
import sys     # Python standart kütüphanesi — Sistem düzeyi çıkış için


# ==============================================================================
# SABİTLER
# ==============================================================================
# Sabitler BÜYÜK_HARF ile yazılır — değişmeyeceklerini ilan eder.
# Bir sabiti değiştirmek gerektiğinde tek bir yerde değiştirilir,
# programın geri kalanı otomatik güncellenir.

VERSIYON       = "1.0.0"
UYGULAMA_ADI   = "TaskFlow"
JSON_DOSYASI   = "görevler.json"

# Komut metinleri sabit olarak tanımlanıyor.
# Komutu değiştirmek istersen yalnızca bu satırı düzenlersin.
CIKIS_KOMUTU   = "q"
LISTELE_KOMUTU = "listele"
TAMAM_KOMUTU   = "tamam"
SIL_KOMUTU     = "sil"
YARDIM_KOMUTU  = "yardim"

# Görünüm sabitleri
SATIR_GENISLIGI = 50   # Banner ve çizgi genişliği


# ==============================================================================
# VERİ KATMANI — Görev CRUD İşlemleri
# ==============================================================================
# Bu katmandaki fonksiyonlar yalnızca veriyi üretir veya dönüştürür.
# Ekrana YAZMAZLAR — bu görünüm katmanının işi.
# Neden? Ekrana yazan fonksiyonlar test edilmesi zor; deger döndürenler kolay.


def yeni_gorev_olustur(gorev_listesi, baslik, oncelik="orta"):
    """
    Yeni bir görev sözlüğü oluşturur ve döndürür.

    Bu fonksiyon görev listesini DEĞİŞTİRMEZ.
    Yalnızca yeni sözlüğü oluşturup döndürür.
    Listeye ekleme kararı çağıran koda bırakılır — iyi tasarım.

    ID üretimi: Mevcut en büyük id + 1.
    Liste boşsa id = 1.
    Silinen ID'ler tekrar kullanılmaz (basit strateji).

    Parametreler:
        gorev_listesi (list): Mevcut görevler — yalnızca ID üretimi için
        baslik (str): Görev başlığı
        oncelik (str): "yuksek", "orta", "dusuk" (varsayılan: "orta")

    Döndürür:
        dict: Yeni görev sözlüğü
    """
    if gorev_listesi:
        # max() ile en büyük id'yi bul, bir artır
        # generator expression: her elemanın id'sini tek tek al
        yeni_id = max(g["id"] for g in gorev_listesi) + 1
    else:
        yeni_id = 1    # Boş liste: ilk görev id = 1

    return {
        "id":         yeni_id,
        "baslik":     baslik,
        "oncelik":    oncelik,
        "tamamlandi": False,    # Yeni görev her zaman tamamlanmamış başlar
    }


def gorevi_tamamla(gorev_listesi, gorev_id):
    """
    Belirtilen ID'li görevi tamamlandı olarak işaretler.

    Görev bulunursa 'tamamlandi' alanını True yapar ve True döndürür.
    Görev bulunamazsa False döndürür.

    Parametreler:
        gorev_listesi (list): Görevler listesi — bu liste DEĞİŞTİRİLİR
        gorev_id (int): Tamamlanacak görevin ID'si

    Döndürür:
        bool: İşlem başarılıysa True, görev bulunamazsa False
    """
    for gorev in gorev_listesi:
        if gorev["id"] == gorev_id:     # ID eşleşti
            gorev["tamamlandi"] = True  # Sözlük doğrudan değiştiriliyor
            return True                  # Başarılı — döngüden çık
    return False    # Döngü bitti, ID bulunamadı


def gorevi_sil(gorev_listesi, gorev_id):
    """
    Belirtilen ID'li görevi listeden çıkarır.

    [:] dilim ataması kullanılıyor:
    gorev_listesi = [...] yazmak, fonksiyon içinde yeni yerel değişken
    oluşturur — dışarıdaki listeyi değiştirmez.
    gorev_listesi[:] = [...] ise listenin içeriğini yerinde değiştirir.

    Parametreler:
        gorev_listesi (list): Görevler listesi — bu liste DEĞİŞTİRİLİR
        gorev_id (int): Silinecek görevin ID'si

    Döndürür:
        bool: Silindiyse True, bulunamazsa False
    """
    onceki_uzunluk = len(gorev_listesi)

    # List comprehension: Silinmeyecek elemanları al
    # "ID eşleşmeyenleri tut" mantığı — eşleşeni otomatik dışar bırakır
    gorev_listesi[:] = [
        g for g in gorev_listesi
        if g["id"] != gorev_id
    ]

    # Uzunluk azaldıysa silme başarılı
    return len(gorev_listesi) < onceki_uzunluk


# ==============================================================================
# VERİ KATMANI — JSON Kalıcılık
# ==============================================================================


def gorevleri_kaydet(gorev_listesi):
    """
    Görev listesini JSON dosyasına yazar.

    'with' ifadesi: Dosyayı açar, blok bitince otomatik kapatır.
    Hata oluşsa bile dosya açık kalmaz.

    ensure_ascii=False: Türkçe karakterlerin (ş, ı, ö, ü, ç, ğ)
    bozulmadan yazılması için zorunlu.

    indent=2: Okunabilir biçimleme — debug sırasında JSON dosyasını
    açıp bakabilmek için.

    Parametreler:
        gorev_listesi (list): Kaydedilecek görevler

    Döndürür:
        bool: Başarılıysa True, hata varsa False
    """
    try:
        with open(JSON_DOSYASI, "w", encoding="utf-8") as dosya:
            json.dump(gorev_listesi, dosya, ensure_ascii=False, indent=2)
        return True
    except IOError as hata:
        # IOError: Yazma izni yoksa, disk doluysa, dosya kilitliyse
        print(f"  Kaydetme hatası: {hata}")
        return False


def gorevleri_yukle():
    """
    JSON dosyasından görev listesini yükler.

    İki aşamalı hata yönetimi:
    1. Dosya yoksa: Boş liste dön — ilk çalıştırmada dosya olmaz.
    2. Dosya varsa ama bozuksa: Uyar, boş liste dön.

    Döndürür:
        list: Görev listesi (dosya yoksa ya da hatada boş liste)
    """
    if not os.path.exists(JSON_DOSYASI):
        return []    # Dosya yok — yeni başlangıç

    try:
        with open(JSON_DOSYASI, encoding="utf-8") as dosya:
            return json.load(dosya)    # JSON → Python listesi
    except json.JSONDecodeError as hata:
        # Dosya bozuksa (yarım yazıldıysa, elle düzenlendiyse)
        print(f"  Uyarı: Görev dosyası bozuk — boş liste ile başlanıyor.")
        print(f"  Teknik detay: {hata}")
        return []
    except IOError as hata:
        print(f"  Dosya okuma hatası: {hata}")
        return []


# ==============================================================================
# GÖRÜNÜM KATMANI — Ekrana Yazma
# ==============================================================================
# Bu katmandaki fonksiyonlar yalnızca ekrana yazar.
# Veri üretmez, hesaplama yapmaz — yalnızca gösterir.
# Neden ayrı? Görünümü değiştirmek veri mantığını etkilememeli.


def banner_yaz():
    """
    Uygulama açılış bannerini yazar.

    '=' * SATIR_GENISLIGI: '=' karakterini SATIR_GENISLIGI kez tekraria eder.
    Bu str çarpma operatörü — Python'a özgü güzel bir özellik.
    """
    print("=" * SATIR_GENISLIGI)
    print(f"  {UYGULAMA_ADI} v{VERSIYON}")
    print("  Terminal Görev Yöneticisi")
    print("=" * SATIR_GENISLIGI)
    print()    # Görsel nefes aralığı


def yardim_yaz():
    """
    Kullanılabilir komutların listesini yazar.

    f-string genişlik belirtimi: :<20 = sola yaslanmış, 20 karakter genişlik.
    Bu, sütun hizalaması için kullanılır.
    """
    print()
    print("  Komutlar:")
    # :<20 formatı: Metni sola yasla, toplam 20 karakter genişliğinde yaz
    print(f"    {LISTELE_KOMUTU:<20} Tüm görevleri listele")
    print(f"    {TAMAM_KOMUTU} <id>           Görevi tamamlandı işaretle")
    print(f"    {SIL_KOMUTU} <id>            Görevi sil")
    print(f"    {YARDIM_KOMUTU:<20} Bu yardım metnini göster")
    print(f"    {CIKIS_KOMUTU:<20} Kaydet ve çık")
    print(f"    {'<başlık>':<20} Yeni görev olarak ekle")
    print()


def gorev_listesini_yaz(gorev_listesi):
    """
    Tüm görevleri tablo biçiminde yazar.

    Boş liste durumu ayrıca ele alınıyor — kullanıcıya net mesaj verir.

    sum() kullanımı: Generator expression ile koşullu sayma.
    sum(1 for g in liste if g["tamamlandi"])
    Her tamamlanan görev için 1 toplar.

    Parametreler:
        gorev_listesi (list): Gösterilecek görevler
    """
    if not gorev_listesi:    # Boş liste Python'da False değeri taşır
        print()
        print("  Hiç görev yok.")
        print()
        return    # Erken dönüş — altını çalıştırma

    print()
    # Sütun başlıkları — f-string ile hizalanmış
    print(f"  {'ID':<5} {'Başlık':<30} {'Öncelik':<9} Durum")
    print("  " + "-" * (SATIR_GENISLIGI - 2))

    for gorev in gorev_listesi:
        # Durum metni: tamamlandi True ise "TAMAM", değilse "BEKLİYOR"
        durum   = "TAMAM" if gorev["tamamlandi"] else "BEKLİYOR"
        # Uzun başlıklar kesilir — tablo bozulmasın
        baslik  = gorev["baslik"][:28]
        oncelik = gorev["oncelik"][:8]

        print(f"  {gorev['id']:<5} {baslik:<30} {oncelik:<9} {durum}")

    # Özet satırı
    print("  " + "-" * (SATIR_GENISLIGI - 2))
    tamamlanan = sum(1 for g in gorev_listesi if g["tamamlandi"])
    toplam     = len(gorev_listesi)
    print(f"  Toplam: {toplam} görev, {tamamlanan} tamamlandı.")
    print()


# ==============================================================================
# KONTROL KATMANI — Komut İşleme ve Ana Döngü
# ==============================================================================


def komutu_isle(girdi, gorev_listesi):
    """
    Kullanıcı girdisini ayrıştırır ve uygun işlemi tetikler.

    Komut yapısı:
    - Tek kelime: "listele", "yardim", "q"
    - Komut + ID: "tamam 3", "sil 5"
    - Diğer: Yeni görev başlığı

    split() ile boşluktan böleriz: "tamam 3" → ["tamam", "3"]
    lower() ile büyük/küçük harf duyarsız yaparız.

    Parametreler:
        girdi (str): Kullanıcıdan alınan ham metin
        gorev_listesi (list): Aktif görevler listesi

    Döndürür:
        bool: False dönerse ana döngüden çıkış yapılır
    """
    # Ham girdiyi temizle ve parçala
    girdi_temiz = girdi.strip()    # Baş ve son boşlukları temizle
    parcalar    = girdi_temiz.split()    # Boşluklardan böl

    if not parcalar:    # Boş girdi — hiçbir şey yapma
        return True

    komut = parcalar[0].lower()    # İlk parça komut, küçük harfe çevir

    # === Çıkış ===
    if komut == CIKIS_KOMUTU:
        print("  Kaydediliyor...")
        gorevleri_kaydet(gorev_listesi)
        print("  Görüşmek üzere!")
        return False    # Ana döngüden çık

    # === Listeleme ===
    elif komut == LISTELE_KOMUTU:
        gorev_listesini_yaz(gorev_listesi)

    # === Yardım ===
    elif komut == YARDIM_KOMUTU:
        yardim_yaz()

    # === Tamamlama: "tamam <id>" ===
    elif komut == TAMAM_KOMUTU:
        if len(parcalar) < 2:    # ID verilmedi
            print("  Kullanım: tamam <id>  Örnek: tamam 3")
            return True

        try:
            gorev_id = int(parcalar[1])    # İkinci parça ID olmalı
            if gorevi_tamamla(gorev_listesi, gorev_id):
                print(f"  Görev {gorev_id} tamamlandı olarak işaretlendi.")
                gorevleri_kaydet(gorev_listesi)    # Her değişiklikte kaydet
            else:
                print(f"  Görev {gorev_id} bulunamadı.")
        except ValueError:
            # int("abc") gibi dönüşümler ValueError fırlatır
            print(f"  Geçersiz ID: '{parcalar[1]}'. Örnek: tamam 3")

    # === Silme: "sil <id>" ===
    elif komut == SIL_KOMUTU:
        if len(parcalar) < 2:
            print("  Kullanım: sil <id>  Örnek: sil 3")
            return True

        try:
            gorev_id = int(parcalar[1])
            if gorevi_sil(gorev_listesi, gorev_id):
                print(f"  Görev {gorev_id} silindi.")
                gorevleri_kaydet(gorev_listesi)
            else:
                print(f"  Görev {gorev_id} bulunamadı.")
        except ValueError:
            print(f"  Geçersiz ID: '{parcalar[1]}'. Örnek: sil 3")

    # === Yeni Görev — Yukarıdaki hiçbiri değilse ===
    else:
        # Boş olmayan her metin yeni görev kabul edilir
        if girdi_temiz:
            yeni_gorev = yeni_gorev_olustur(gorev_listesi, girdi_temiz)
            gorev_listesi.append(yeni_gorev)
            gorevleri_kaydet(gorev_listesi)
            print(f"  Eklendi: [{yeni_gorev['id']}] {yeni_gorev['baslik']}")

    return True    # Döngüye devam et


def main():
    """
    Ana program girişi.

    Akış:
    1. Açılış bannerini göster
    2. JSON dosyasından görevleri yükle (dosya yoksa boş liste)
    3. Kullanıcıyı bilgilendir
    4. Komut al → işle → tekrarla (çıkış komutuna kadar)

    KeyboardInterrupt (Ctrl+C) ve EOFError (Ctrl+D) ayrıca
    yakalanır — terminal aniden kapanırsa veri kaybolmasın.
    """
    banner_yaz()

    gorev_listesi = gorevleri_yukle()    # Her açılışta önceki veriyle başla

    if gorev_listesi:
        print(f"  {len(gorev_listesi)} görev yüklendi.")
    else:
        print('  Yeni başlangıç. Yardım için "yardim" yazın.')

    print()

    # Ana döngü — kullanıcı "q" yazana kadar devam eder
    while True:
        try:
            girdi = input("> ")    # ">" prompt karakteri
        except (EOFError, KeyboardInterrupt):
            # Ctrl+D (Mac/Linux) veya Ctrl+C — zorunlu çıkış
            print("\n  Çıkılıyor...")
            gorevleri_kaydet(gorev_listesi)
            break

        devam_et = komutu_isle(girdi, gorev_listesi)

        if not devam_et:    # komutu_isle False döndürdü → çıkış isteği
            break


# ==============================================================================
# GİRİŞ NOKTASI
# ==============================================================================
# Bu yapı Python'un en yaygın deyimlerinden biridir.
#
# __name__ değişkeni:
# - Dosya doğrudan çalıştırılınca: __name__ == "__main__"
# - Başka dosyadan import edilince: __name__ == "taskflow"
#
# Bu kontrol olmadan import edildiğinde main() otomatik çalışır.
# Test dosyaları ya da diğer modüller bu dosyayı import edebilmeli.

if __name__ == "__main__":
    main()
