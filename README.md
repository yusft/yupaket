# yupaket

Bir projenin `package.json` (npm) ve `requirements.txt` (PyPI) bağımlılıklarını tarar; **yazım taklidi (typosquat)** paketleri ve **tehlikeli kurulum betiklerini** yakalar. GitHub Action olarak eklendiğinde şüpheli bir bağımlılık görülürse derlemeyi (CI) düşürür.

İnternete çıkmaz, yalnızca yerel dosyalara bakar. Python 3.10+ standart kütüphanesi; bağımlılık yok.

## Ne arar

- **Typosquat:** bağımlılık adı, gömülü popüler paket listesine çok benziyor ama tam o değilse (`expresss`→`express`, `loadsh`→`lodash`, `djanga`→`django`, `python3-dateutil`→`python-dateutil`). Düzenleme mesafesi 1, ya da harf yer değiştirmesi (mesafe 2, aynı uzunluk ve önek).
- **Tehlikeli kurulum betiği:** npm `preinstall`/`install`/`postinstall`/`prepare` betiğinde `curl`, `wget`, `node -e`, `child_process`, `base64`, `| bash` gibi kurulumda kod indirip çalıştırma izleri.
- **Geçersiz npm adı:** büyük harf veya boşluk içeren paket adları.

## Kullanım

```bash
python -m yupaket                  # bulunduğun klasör
python -m yupaket samples/zararli  # belirli proje
python -m yupaket paket/package.json
python -m yupaket . --json
```

Yüksek riskli bir bulgu varsa çıkış kodu `1`, yoksa `0` (CI'de kullanışlı).

## GitHub Action

`action.yml` bir composite action'dır. Örnek iş akışı `.github/workflows/ornek.yml` içinde. Başka bir depoda:

```yaml
- uses: actions/checkout@v4
- uses: actions/setup-python@v5
  with: { python-version: "3.12" }
- uses: yusft/yupaket@main
  with: { path: "." }
```

Şüpheli bağımlılık bulunursa adım hata verir ve PR/push kontrolü kırmızı olur.

## Test

```bash
pip install pytest
python -m pytest
```

## Yapı

```
yupaket/
  manifests.py   package.json / requirements.txt -> bağımlılıklar + betikler
  distance.py    Levenshtein mesafesi
  popular.py     sık kullanılan paket adları (typosquat referansı)
  scan.py        kontroller -> bulgular
  cli.py         komut satırı, CI çıkış kodu
action.yml       GitHub composite action
samples/         bir temiz, bir riskli proje
tests/           pytest
```

## Sınırlar

Paket kayıtlarını (npm/PyPI) sorgulamaz; popüler liste gömülüdür ve kısadır, genişletilebilir. Bir paketin gerçekten zararlı olup olmadığını indirip incelemez; ad benzerliği ve manifest içeriğine bakar. Bulgular incelenmeli, körü körüne engellenmemelidir.

## Lisans

MIT
