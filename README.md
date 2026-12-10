# NNTD Graph Lab

Експериментальна платформа до статті «Модель графоорієнтованого представлення стану наукового дослідження».

Версія 0.2.0 — S2–S3: типізована онтологія Pydantic, орієнтований мультиграф NetworkX, CRUD, JSON/GraphML, три синтетичні приклади.

## Запуск (Python 3.11+)
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pytest -q
python -m nntd_lab
python -m nntd_lab --case education --export-dir /tmp/nntd-examples
```
Інші приклади: information_systems, data_analysis.

Документація: [S2–S3](docs/s2_s3.md), [модель](docs/article_model.md), [онтологія S0](docs/ontology.md), [метрики](docs/metrics.md), [протокол](docs/experiment_protocol.md), [архітектура](docs/architecture.md), [дорожня карта](docs/roadmap.md).

Виключно відкриті й синтетичні дані. Не завантажувати службові чи персональні матеріали. Відповідність остаточному рукопису потребує авторської звірки. Демонстраційні дані не є науковими результатами.
