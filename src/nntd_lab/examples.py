"""Three synthetic fixtures, not experimental findings."""
from .model import ResearchGraph

CASES = {
    "education": ("Адаптивне навчання", "Відповідність завдань компетентностям",
                  "Граф компетентностей", "Синтетичні навчальні профілі"),
    "information_systems": ("Якість наукової інформаційної системи",
                            "Простежуваність джерел", "Графове моделювання",
                            "Синтетичні бібліографічні записи"),
    "data_analysis": ("Відтворюваність аналізу даних", "Стійкість оцінок",
                      "Статистичне моделювання", "Синтетичні спостереження"),
}

def example(case: str) -> ResearchGraph:
    topic, focus, method, data = CASES[case]
    g = ResearchGraph()
    for id_, kind, label in [
        ("p","P",topic), ("q","Q",focus), ("o","O","Дослідити: "+focus),
        ("t","T","Побудувати і перевірити модель"), ("h","H","Модель покращує "+focus.lower()),
        ("k","K","Кандидатне наукове твердження"), ("m","M",method), ("d","D",data),
        ("x","X","Контрольований синтетичний сценарій"), ("e","E","Умовний доказ, не перевірений"),
        ("r","R","Очікуваний результат"), ("l","L","Синтетичний запис джерела"),
        ("c","C","Лише відкриті або синтетичні дані"), ("u","U","Зовнішня валідність"),
    ]:
        g.add_node(id_, kind, label)
    for i,(s,t,r) in enumerate([
        ("o","p","ADDRESSES"), ("o","q","ADDRESSES"), ("o","t","DECOMPOSES"),
        ("t","q","ADDRESSES"), ("t","m","USES"), ("x","m","USES"),
        ("x","d","USES"), ("x","h","TESTS"), ("x","e","PRODUCES"),
        ("x","r","PRODUCES"), ("e","h","SUPPORTS"), ("e","k","SUPPORTS"),
        ("e","d","DERIVED_FROM"), ("r","e","DERIVED_FROM"),
        ("r","t","ADDRESSES"), ("k","l","CITES"), ("c","x","CONSTRAINS"),
        ("r","u","ADDRESSES"),
    ],1):
        g.add_edge(f"e{i}",s,t,r)
    return g
