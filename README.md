# TaskFlow

Terminal tabanlı görev yöneticisi. Kayseri Bilişim Akademisi Python Yazılım Serisi kapsamında geliştirilmektedir.

## Ne Sorununu Çözüyor?

Günlük görevleri terminal üzerinden hızla kaydetmek, listelemek ve tamamlamak için.

## Kurulum

```bash
# Depoyu klonla
git clone https://github.com/KULLANICI_ADIN/taskflow.git
cd taskflow

# Virtual environment oluştur ve aktifleştir
python -m venv .venv
source .venv/bin/activate  # Mac/Linux
.venv\Scripts\activate     # Windows

# Geliştirme araçlarını yükle
pip install -r requirements.txt
```

## Kullanım

```bash
python taskflow.py
```

| Komut | Açıklama |
|---|---|
| `listele` | Tüm görevleri listele |
| `tamam <id>` | Görevi tamamlandı işaretle |
| `sil <id>` | Görevi sil |
| `yardim` | Yardım metnini göster |
| `q` | Kaydet ve çık |
| `<başlık>` | Yeni görev ekle |

## Versiyon Geçmişi

| Versiyon | Özellikler |
|---|---|
| v0.1.0 | Tek görev, input + print |
| v0.2.0 | while döngüsü, çoklu görev, q komutu |
| v1.0.0 | CRUD, JSON kalıcılık, komut ayrıştırma |

## Kalite Kontrolü

```bash
isort taskflow.py && black taskflow.py && flake8 taskflow.py
# Sıfır çıktı = PEP8 uyumlu
```
