# Makine Öğrenmesi ile SQL Injection (SQLi) Tespiti

## 1. Proje Hakkında

Bu proje, SQL Injection (SQLi) saldırılarını makine öğrenmesi yöntemleri kullanarak tespit etmek amacıyla geliştirilmiştir.

Sistem, kullanıcı tarafından girilen SQL sorgularını TF-IDF yöntemiyle sayısal özelliklere dönüştürür ve eğitilmiş Logistic Regression modeli aracılığıyla sınıflandırır. Analiz sonucunda sorgunun normal veya kötü amaçlı olma durumu, güven skoru ve tehdit seviyesi kullanıcıya sunulur.

## 2. Projenin Amacı

- SQL Injection saldırılarını otomatik olarak tespit etmek.
- Makine öğrenmesi yöntemlerinin siber güvenlik alanındaki kullanımını incelemek.
- Farklı sınıflandırma algoritmalarının performanslarını karşılaştırmak.
- Analiz sonuçlarını web arayüzü üzerinden kullanıcıya sunmak.
- Geçmiş analizleri SQLite veritabanında saklamak.

## 3. Kullanılan Teknolojiler

| Teknoloji | Kullanım Amacı |
|---|---|
| Python | Proje geliştirme dili |
| Pandas, NumPy | Veri işleme |
| Scikit-learn | Makine öğrenmesi |
| TF-IDF | Metin özellik çıkarımı |
| Logistic Regression | Nihai sınıflandırma modeli |
| FastAPI | REST API geliştirme |
| SQLite | Analiz geçmişini saklama |
| HTML, CSS, JavaScript | Web arayüzü |
| Jupyter Notebook | Veri analizi ve model geliştirme |

## 4. Veri Seti ve Ön İşleme

Projede normal ve kötü amaçlı SQL sorgularından oluşan bir veri seti kullanılmıştır.

Veri incelemesi ve temizleme işlemleri sonucunda 64.170 kayıt elde edilmiştir:

- Malicious: 38.306
- Normal: 25.864

Veri setindeki etiket tutarsızlığı tespit edilen bir kayıt analiz dışında bırakılmıştır. Ham veri dosyası korunmuştur.

## 5. Model Geliştirme

Metin tabanlı SQL sorguları TF-IDF yöntemiyle özellik vektörlerine dönüştürülmüştür.

Karşılaştırılan algoritmalar:

- Logistic Regression
- Multinomial Naive Bayes
- Random Forest

Veri seti eğitim ve test kümelerine %80-%20 oranında ayrılmıştır. Bölme işleminde sınıf dağılımının korunması için stratified yaklaşımı kullanılmıştır.

### Model Performansları

| Model | Accuracy | Precision | Recall | F1-Score |
|---|---:|---:|---:|---:|
| Logistic Regression | %99.40 | %99.59 | %99.40 | %99.50 |
| Multinomial Naive Bayes | %90.08 | %86.40 | %98.96 | %92.25 |
| Random Forest | %93.53 | %99.87 | %89.27 | %94.27 |

Karşılaştırma sonucunda nihai model olarak Logistic Regression seçilmiştir.

## 6. Sistem Mimarisi

Proje temel olarak üç bileşenden oluşmaktadır:

1. Veri analizi ve makine öğrenmesi modeli
2. FastAPI tabanlı backend
3. HTML, CSS ve JavaScript tabanlı web arayüzü

Backend, gelen sorguyu model aracılığıyla analiz eder. Tam analiz sonuçları SQLite veritabanına kaydedilir ve arayüzde görüntülenir.

## 7. Proje Klasör Yapısı

- `01_Veri_Analizi/`: Veri analizi çalışmaları
- `02_Model_Gelistirme/`: Model eğitimi ve kayıtlı modeller
- `03_Backend/`: FastAPI uygulaması ve veritabanı
- `04_Web_Arayuz/`: Kullanıcı arayüzü
- `05_Rapor/`: Akademik proje raporu
- `06_Ekran_Goruntuleri/`: Proje ekran görüntüleri
- `07_Yedekler/`: Yedek dosyalar
- `data/raw/`: Ham veri seti

## 8. Kurulum ve Çalıştırma

Proje ana dizininde sanal ortamı etkinleştirin:

```bash
source venv/bin/activate
cd 03_Backend
uvicorn main:app --reload
```
Uygulama çalışırken aşağıdaki adresler kullanılabilir:

- API: http://127.0.0.1:8000/
- Web arayüzü: http://127.0.0.1:8000/app
- Swagger dokümantasyonu: http://127.0.0.1:8000/docs

## 9. API Uç Noktaları

| Metot | Endpoint | Açıklama |
|---|---|---|
| GET | `/` | API durumunu kontrol eder |
| GET | `/app` | Web arayüzünü sunar |
| POST | `/api/analyze/quick` | Hızlı analiz gerçekleştirir |
| POST | `/api/analyze` | Analiz yapar ve geçmişe kaydeder |
| GET | `/api/history` | Analiz geçmişini listeler |
| GET | `/api/models/performance` | Model performans bilgilerini sunar |
| DELETE | `/api/history` | Analiz geçmişini temizler |

## 10. Önemli Not

Bu proje akademik ve eğitim amaçlı geliştirilmiştir. Makine öğrenmesi tabanlı sınıflandırma sonuçları kesin güvenlik garantisi sağlamaz. Gerçek sistemlerde ek güvenlik kontrolleri ve güvenli SQL sorgulama yöntemleri kullanılmalıdır.
