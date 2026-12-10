# Архітектура
Незалежне Python-ядро NetworkX MultiDiGraph → валідатор/метрики/переходи → генератор/експериментальний runner → CSV/JSON/графіки. FastAPI + SQLite згодом PostgreSQL; Cytoscape.js + Chart.js; Ollama — окремий опціональний модуль. GitHub Pages — лише статична демонстрація. S1 не включає вебсервер або LLM.
Структура: src/nntd_lab (ядро), tests, docs, datasets, experiments, results. CLI smoke test не є науковим експериментом. Python 3.11/3.12 CI. Публічний репозиторій: без секретів, службової інформації, персональних даних; .env локальний.
