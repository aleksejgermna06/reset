"""
Контрольный пример для раздела 5.3.
Воспроизводит таблицы 66-71, проверяет формулы и строит рисунки 118-120.
Запуск: python control_example.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from collections import Counter, defaultdict

OUT = "figures_control"
os.makedirs(OUT, exist_ok=True)

# ============================================================
# 1. МАТРИЦА ОШИБОК (таблица 66)
# ============================================================
CLASSES = ["Late Blight", "Early Blight", "Leaf Mold", "healthy"]
CM = np.array([
    [26, 2, 1, 1],
    [2, 19, 2, 2],
    [1, 2, 16, 1],
    [1, 1, 0, 23],
], dtype=float)

def compute_metrics(cm):
    cm = np.asarray(cm, dtype=float)
    n = cm.sum()
    tp = np.diag(cm)
    fp = cm.sum(axis=0) - tp
    fn = cm.sum(axis=1) - tp
    with np.errstate(divide="ignore", invalid="ignore"):
        precision = np.where(tp + fp > 0, tp / (tp + fp), 0.0)
        recall = np.where(tp + fn > 0, tp / (tp + fn), 0.0)
        f1 = np.where(precision + recall > 0,
                      2 * precision * recall / (precision + recall), 0.0)
    support = cm.sum(axis=1)
    predicted = cm.sum(axis=0)
    return {
        "n": int(n),
        "accuracy": float(tp.sum() / n),
        "precision": precision, "recall": recall, "f1": f1,
        "support": support, "predicted": predicted,
        "macro_precision": float(precision.mean()),
        "macro_recall": float(recall.mean()),
        "macro_f1": float(f1.mean()),
        "weighted_f1": float((support * f1).sum() / n),
    }

m = compute_metrics(CM)

print("=" * 70)
print("ТАБЛИЦА 66 — МЕТРИКИ ПО КЛАССАМ")
print("=" * 70)
print(f"{'Класс':<15}{'Истинных':>10}{'Предсказ.':>11}{'Precision':>11}{'Recall':>9}{'F1':>9}")
for i, c in enumerate(CLASSES):
    print(f"{c:<15}{int(m['support'][i]):>10}{int(m['predicted'][i]):>11}"
          f"{m['precision'][i]:>11.4f}{m['recall'][i]:>9.4f}{m['f1'][i]:>9.4f}")
print(f"{'Macro':<15}{int(m['n']):>10}{int(m['n']):>11}"
      f"{m['macro_precision']:>11.4f}{m['macro_recall']:>9.4f}{m['macro_f1']:>9.4f}")
print(f"{'Weighted F1':<47}{m['weighted_f1']:>9.4f}")
print(f"\nAccuracy = {m['accuracy']:.4f}")

# Проверка (assert) — если не совпадает, скрипт упадёт с ошибкой
assert abs(m["accuracy"] - 0.840) < 1e-3
assert abs(m["macro_f1"] - 0.8368) < 1e-3
assert abs(m["weighted_f1"] - 0.8391) < 1e-3
print("[OK] Таблица 66 воспроизведена (accuracy=0,840; Macro-F1=0,8368; Weighted-F1=0,8391)")

# ============================================================
# 2. TOP-3 И ПОРОГ (таблицы 67-68)
# ============================================================
PROBS = [
    ("Late Blight",  ["Late Blight", "Early Blight", "Leaf Mold"], 0.82),
    ("Late Blight",  ["Early Blight", "Late Blight", "healthy"], 0.46),
    ("Early Blight", ["Early Blight", "Late Blight", "Leaf Mold"], 0.71),
    ("Early Blight", ["Leaf Mold", "Early Blight", "Late Blight"], 0.41),
    ("Leaf Mold",    ["Leaf Mold", "Early Blight", "healthy"], 0.64),
    ("Leaf Mold",    ["healthy", "Late Blight", "Early Blight"], 0.52),
    ("healthy",      ["healthy", "Leaf Mold", "Early Blight"], 0.93),
    ("healthy",      ["healthy", "Late Blight", "Leaf Mold"], 0.77),
    ("Late Blight",  ["Late Blight", "Early Blight", "healthy"], 0.58),
    ("Early Blight", ["Late Blight", "Leaf Mold", "healthy"], 0.35),
    ("Leaf Mold",    ["Leaf Mold", "Late Blight", "Early Blight"], 0.88),
    ("healthy",      ["Leaf Mold", "healthy", "Early Blight"], 0.34),
]
y_true = [t for t, _, _ in PROBS]
top1 = [p[0] for _, p, _ in PROBS]
p1 = [c for _, _, c in PROBS]
top3 = [p for _, p, _ in PROBS]

def topk_accuracy(y_true, topk_labels, k=3):
    hits = sum(1 for y, preds in zip(y_true, topk_labels) if y in list(preds)[:k])
    return hits / len(y_true)

def threshold_curve(y_true, top1, p1, thresholds):
    rows, n = [], len(y_true)
    for tau in thresholds:
        idx = [i for i in range(n) if p1[i] >= tau]
        correct = sum(1 for i in idx if top1[i] == y_true[i])
        rows.append({"tau": tau, "accepted": len(idx),
                     "coverage": len(idx) / n,
                     "precision": correct / len(idx) if idx else 1.0,
                     "to_expert": n - len(idx)})
    return rows

top1_acc = sum(1 for y, t in zip(y_true, top1) if y == t) / len(y_true)
top3_acc = topk_accuracy(y_true, top3, 3)
curve = threshold_curve(y_true, top1, p1, thresholds=(0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8))

print("\n" + "=" * 70)
print("ТАБЛИЦЫ 67-68 — TOP-K И ПОРОГ")
print("=" * 70)
print(f"Top-1 = {top1_acc*100:.1f} %  |  Top-3 = {top3_acc*100:.1f} %")
print(f"{'τ':>5}{'Автомат.':>11}{'Покрытие':>11}{'Точность':>11}{'Эксперту':>11}")
for r in curve:
    print(f"{r['tau']:>5.1f}{r['accepted']:>11}{r['coverage']*100:>10.1f}%"
          f"{r['precision']*100:>10.1f}%{r['to_expert']:>11}")

assert abs(top1_acc - 7/12) < 1e-3
assert abs(top3_acc - 10/12) < 1e-3
print("[OK] Top-1 (58,3 %) и Top-3 (83,3 %) воспроизведены")

# ============================================================
# 3. КОРРЕКТИРУЮЩИЙ СЛОЙ (таблицы 69-71)
# ============================================================
def _signature(labels):
    return " | ".join([str(x).strip() for x in labels[:3] if str(x).strip()])

def train_correction_model(examples, min_support=1):
    by_sig = defaultdict(Counter)
    for ex in examples:
        sig = _signature(ex["ai_predictions"])
        by_sig[sig][ex["expert_label"].strip()] += 1
    out = {}
    for sig, counts in by_sig.items():
        filtered = {k: v for k, v in counts.items() if v >= min_support}
        if not filtered:
            continue
        total = sum(filtered.values())
        best, cnt = max(filtered.items(), key=lambda x: x[1])
        out[sig] = {"counts": filtered, "best_label": best,
                    "best_ratio": cnt / total, "support": total}
    return out

JOURNAL = [
    {"ai_predictions": ["Tomato Early Blight", "Tomato Late Blight", "Tomato Leaf Mold"], "expert_label": "Tomato Late Blight"},
    {"ai_predictions": ["Tomato Early Blight", "Tomato Late Blight", "Tomato Leaf Mold"], "expert_label": "Tomato Late Blight"},
    {"ai_predictions": ["Tomato Early Blight", "Tomato Late Blight", "Tomato Leaf Mold"], "expert_label": "Tomato Late Blight"},
    {"ai_predictions": ["Tomato Early Blight", "Tomato Late Blight", "Tomato Leaf Mold"], "expert_label": "Tomato Early Blight"},
    {"ai_predictions": ["Tomato Early Blight", "Tomato Leaf Mold", "Tomato healthy"], "expert_label": "Tomato Early Blight"},
    {"ai_predictions": ["Tomato Early Blight", "Tomato Leaf Mold", "Tomato healthy"], "expert_label": "Tomato Early Blight"},
    {"ai_predictions": ["Tomato Late Blight", "Tomato Early Blight", "Tomato healthy"], "expert_label": "Tomato Late Blight"},
    {"ai_predictions": ["Tomato Late Blight", "Tomato Early Blight", "Tomato healthy"], "expert_label": "Tomato Late Blight"},
    {"ai_predictions": ["Tomato Leaf Mold", "Tomato healthy", "Tomato Early Blight"], "expert_label": "Tomato Leaf Mold"},
    {"ai_predictions": ["Tomato healthy", "Tomato Leaf Mold", "Tomato Early Blight"], "expert_label": "Tomato Leaf Mold"},
]

D = sum(1 for j in JOURNAL if j["ai_predictions"][0] != j["expert_label"]) / len(JOURNAL)
model = train_correction_model(JOURNAL, min_support=1)
SIG = "Tomato Early Blight | Tomato Late Blight | Tomato Leaf Mold"
entry = model[SIG]

print("\n" + "=" * 70)
print("ТАБЛИЦЫ 69-71 — КОРРЕКТИРУЮЩИЙ СЛОЙ")
print("=" * 70)
print(f"D = {D*100:.1f} %")
print(f"Сигнатура: {SIG}")
print(f"  counts={dict(entry['counts'])}; best={entry['best_label']}; "
      f"ratio={entry['best_ratio']:.2f}; support={entry['support']}")
score = min(0.995, max(0.48, 0.55 + min(entry['best_ratio'], 0.4)) + 0.01 * min(entry['support'], 10))
print(f"  score = {score:.4f}")

assert abs(D - 0.40) < 1e-9
assert entry["best_label"] == "Tomato Late Blight"
assert abs(entry["best_ratio"] - 0.75) < 1e-9
assert entry["support"] == 4
assert abs(score - 0.99) < 1e-3

# Сценарий Б: единственная запись
single = [{"ai_predictions": ["Tomato Leaf Mold", "Tomato healthy", "Tomato Early Blight"],
           "expert_label": "Tomato Early Blight"}]
assert train_correction_model(single, min_support=1) != {}
assert train_correction_model(single, min_support=3) == {}
print("[OK] Таблицы 69-71 воспроизведены (D=40 %, Late Blight/0,75/4, score=0,99, min_support=3 отбрасывает)")

# ============================================================
# 4. РИСУНКИ 118, 119, 120
# ============================================================
# Рисунок 118 — матрица ошибок
fig, ax = plt.subplots(figsize=(6.5, 5.5))
im = ax.imshow(CM, cmap="Blues")
ax.set_xticks(range(len(CLASSES))); ax.set_yticks(range(len(CLASSES)))
ax.set_xticklabels(CLASSES, rotation=30, ha="right")
ax.set_yticklabels(CLASSES)
for i in range(len(CLASSES)):
    for j in range(len(CLASSES)):
        color = "white" if CM[i, j] > CM.max() / 2 else "black"
        ax.text(j, i, int(CM[i, j]), ha="center", va="center",
                color=color, fontsize=13, fontweight="bold")
ax.set_xlabel("Предсказанный класс")
ax.set_ylabel("Истинный класс")
ax.set_title("Матрица ошибок контрольного примера")
plt.colorbar(im, ax=ax, label="Количество изображений")
plt.tight_layout()
plt.savefig(f"{OUT}/fig118_confusion_matrix.png", dpi=300)
plt.close()

# Рисунок 119 — метрики по классам (с числами над столбиками)
x = np.arange(len(CLASSES)); w = 0.25
fig, ax = plt.subplots(figsize=(10, 6))

bars1 = ax.bar(x - w, m["precision"], w, label="Precision", color="tab:blue")
bars2 = ax.bar(x,     m["recall"],    w, label="Recall",    color="tab:orange")
bars3 = ax.bar(x + w, m["f1"],        w, label="F1",        color="tab:green")

# Функция для подписей
def add_labels(bars, values):
    for bar, val in zip(bars, values):
        height = bar.get_height()
        ax.annotate(f'{val:.3f}',             # текст (3 знака после запятой)
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),            # сдвиг вверх на 3 пункта
                    textcoords="offset points",
                    ha='center', va='bottom',
                    fontsize=9, fontweight='bold')

add_labels(bars1, m["precision"])
add_labels(bars2, m["recall"])
add_labels(bars3, m["f1"])

ax.set_xticks(x)
ax.set_xticklabels(CLASSES, rotation=20, ha="right")
ax.set_ylim(0, 1.15)  # чуть выше, чтобы числа не обрезались
ax.set_ylabel("Значение")
ax.set_title("Precision, Recall и F1 по классам (контрольный пример)")
ax.legend(loc="upper right")
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(f"{OUT}/fig119_per_class.png", dpi=300)
plt.close()

# Рисунок 120 — кривая порога
taus = [r["tau"] for r in curve]
covs = [r["coverage"] * 100 for r in curve]
precs = [r["precision"] * 100 for r in curve]
fig, ax = plt.subplots(figsize=(9, 5.5))
ax.plot(taus, covs,  "o-", color="tab:blue", label="Покрытие C(τ), %")
ax.plot(taus, precs, "s-", color="tab:red",  label="Точность P(τ), %")
ax.set_xlabel("Порог уверенности τ")
ax.set_ylabel("Процент (%)")
ax.set_ylim(0, 105)
ax.set_title("Покрытие и точность при разных порогах (контрольный пример)")
ax.grid(alpha=0.3); ax.legend()
plt.tight_layout()
plt.savefig(f"{OUT}/fig120_threshold_curve.png", dpi=300)
plt.close()

print("\n" + "=" * 70)
print(f"РИСУНКИ СОХРАНЕНЫ В {OUT}/")
print("  fig118_confusion_matrix.png")
print("  fig119_per_class.png")
print("  fig120_threshold_curve.png")
print("=" * 70)