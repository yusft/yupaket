# yupaket

Projendeki npm ve PyPI bağımlılıklarını tarar. Sahte paketleri (`expresss`, `loadsh` gibi yazım taklitleri) ve kurulumda kod indiren tehlikeli betikleri bulur. GitHub Action olarak da çalışır.

## Özellikler

- `package.json` ve `requirements.txt` okur
- Popüler paketlere çok benzeyen adları yakalar (`djanga` → `django`)
- `postinstall` gibi betiklerde `curl`, `wget`, `| bash`, `base64` izlerini bulur
- Tehlikeli bulguda çıkış kodu `1`, böylece CI'yi durdurur
- İnternete çıkmaz

## Kurulum

Python 3.10 veya üstü gerekir. Harici paket kullanmaz.

```bash
git clone https://github.com/yusft/yupaket.git
cd yupaket
```

## Kullanım

```bash
python -m yupaket /proje/klasoru
python -m yupaket samples/zararli
python -m yupaket . --json
```

## GitHub Action

Kendi deponun iş akışına ekle:

```yaml
- uses: actions/checkout@v4
- uses: actions/setup-python@v5
  with: { python-version: "3.12" }
- uses: yusft/yupaket@main
  with: { path: "." }
```

Şüpheli bir bağımlılık bulunursa adım hata verir.

## Test

```bash
pip install pytest
python -m pytest
```

## Sorumluluk Reddi

Bu araç eğitim ve savunma amaçlı geliştirilmiştir. Yalnızca sahibi olduğun ya da test etmek için açık izin aldığın sistemlerde kullan. Aracın kullanımından doğan tüm sorumluluk kullanıcıya aittir; geliştirici, yanlış kullanım veya ortaya çıkabilecek herhangi bir zarardan sorumlu tutulamaz.

## Lisans

MIT
