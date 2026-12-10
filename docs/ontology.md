# Онтологія v0.1
Вершини: P проблема; Q питання; O мета; T завдання; H гіпотеза; K твердження; M метод; D дані; X експеримент; E доказ; R результат; L джерело; C обмеження; U невирішене питання.

Напрям ребра (джерело → ціль), початкові приклади:
- DECOMPOSES: O→T, T→T; ADDRESSES: O→P, T→Q, R→T
- USES: T→M, X→M/D; TESTS: X→H
- SUPPORTS/REFUTES: E→K/H; VALIDATES: X→M/K
- PRODUCES: X→E/R; DERIVED_FROM: E→D/X/L, R→E/X
- DEPENDS_ON: T→T, X→T; CONSTRAINS: C→T/M/X
- CITES: K→L; CONTRADICTS: K→K; REVISES: H→H, K→K
Типи з первісної рамки об'єднані з розширеннями плану (PRODUCES, CONTRADICTS); остаточну матрицю кінців зафіксувати в S2.
Атрибути: id, type, label, description, status, completion, uncertainty, importance, provenance, version, reviewed; для ребра також source, target, relation, evidence/status. Числові оцінки в [0,1] або null; null не є нулем. Походження: researcher/expert/algorithm/llm/synthetic, джерело та версія. Не припускати експертної валідації за замовчуванням.
