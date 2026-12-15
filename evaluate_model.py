"""Оценка качества ML-модуля «Detective for Plants» на размеченной выборке.

Запуск (из корня проекта, в контейнере приложения):
    docker compose exec web python ml_eval/evaluate_model.py \
        --data /data/plantvillage_test --out ml_eval/report

Каталог --data должен содержать подкаталоги по классам (структура PlantVillage):
    /data/plantvillage_test/Tomato___Late_blight/*.jpg
    /data/plantvillage_test/Tomato___healthy/*.jpg ...

Результаты: report.json (все метрики), confusion_matrix.csv, threshold_curve.csv,
per_class.csv. Функции расчёта метрик не зависят от TensorFlow.
"""
import argparse
import csv
import json
import os
import re
import sys
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

# Соответствие имён каталогов PlantVillage названиям классов модели (app/ml/class_names.txt)
PLANTVILLAGE_MAP = {
    "Apple___Apple_scab": "Apple Scab",
    "Apple___Black_rot": "Apple Black Rot",
    "Apple___Cedar_apple_rust": "Apple Cedar Rust",
    "Apple___healthy": "Apple healthy",
    "Blueberry___healthy": "Blueberry healthy",
    "Cherry_(including_sour)___Powdery_mildew": "Cherry Powdery Mildew",
    "Cherry_(including_sour)___healthy": "Cherry healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": "Corn Gray Leaf Spot",
    "Corn_(maize)___Common_rust_": "Corn Common Rust",
    "Corn_(maize)___Northern_Leaf_Blight": "Corn Northern Leaf Blight",
    "Corn_(maize)___healthy": "Corn healthy",
    "Grape___Black_rot": "Grape Black Rot",
    "Grape___Esca_(Black_Measles)": "Grape Black Measles",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": "Grape Leaf Blight",
    "Grape___healthy": "Grape healthy",
    "Orange___Haunglongbing_(Citrus_greening)": "Orange Huanglongbing",
    "Peach___Bacterial_spot": "Peach Bacterial Spot",
    "Peach___healthy": "Peach healthy",
    "Pepper,_bell___Bacterial_spot": "Pepper Bacterial Spot",
    "Pepper,_bell___healthy": "Pepper healthy",
    "Potato___Early_blight": "Potato Early Blight",
    "Potato___Late_blight": "Potato Late Blight",
    "Potato___healthy": "Potato healthy",
    "Raspberry___healthy": "Raspberry healthy",
    "Soybean___healthy": "Soybean healthy",
    "Squash___Powdery_mildew": "Squash Powdery Mildew",
    "Strawberry___Leaf_scorch": "Strawberry Leaf Scorch",
    "Strawberry___healthy": "Strawberry healthy",
    "Tomato___Bacterial_spot": "Tomato Bacterial Spot",
    "Tomato___Early_blight": "Tomato Early Blight",
    "Tomato___Late_blight": "Tomato Late Blight",
    "Tomato___Leaf_Mold": "Tomato Leaf Mold",
    "Tomato___Septoria_leaf_spot": "Tomato Septoria Leaf Spot",
    "Tomato___Spider_mites Two-spotted_spider_mite": "Tomato Spider Mites",
    "Tomato___Target_Spot": "Tomato Target Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": "Tomato Yellow Leaf Curl Virus",
    "Tomato___Tomato_mosaic_virus": "Tomato Mosaic Virus",
    "Tomato___healthy": "Tomato healthy",
}
IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif")


def _norm(name: str) -> str:
    name = re.sub(r"\(.*?\)", " ", name)
    name = name.replace("___", " ").replace("_", " ").replace(",", " ")
    return re.sub(r"\s+", " ", name).strip().lower()


def map_folder(folder: str, class_names: Sequence[str]) -> Optional[str]:
    if folder in PLANTVILLAGE_MAP:
        return PLANTVILLAGE_MAP[folder]
    by_norm = {_norm(c): c for c in class_names}
    return by_norm.get(_norm(folder))


# ---------- метрики (без TensorFlow) ----------

def compute_metrics(cm: np.ndarray) -> Dict:
    """cm[i][j] – число изображений класса i, отнесённых к классу j."""
    cm = np.asarray(cm, dtype=float)
    n = cm.sum()
    tp = np.diag(cm)
    fp = cm.sum(axis=0) - tp
    fn = cm.sum(axis=1) - tp
    with np.errstate(divide="ignore", invalid="ignore"):
        precision = np.where(tp + fp > 0, tp / (tp + fp), 0.0)
        recall = np.where(tp + fn > 0, tp / (tp + fn), 0.0)
        f1 = np.where(precision + recall > 0, 2 * precision * recall / (precision + recall), 0.0)
    support = cm.sum(axis=1)
    present = support > 0  # усреднение только по классам, присутствующим в выборке
    return {
        "n": int(n),
        "accuracy": float(tp.sum() / n) if n else 0.0,
        "precision": precision.tolist(),
        "recall": recall.tolist(),
        "f1": f1.tolist(),
        "support": support.astype(int).tolist(),
        "macro_precision": float(precision[present].mean()),
        "macro_recall": float(recall[present].mean()),
        "macro_f1": float(f1[present].mean()),
        "weighted_f1": float((support * f1).sum() / n) if n else 0.0,
    }


def topk_accuracy(y_true: Sequence[str], topk_labels: Sequence[Sequence[str]], k: int = 3) -> float:
    hits = sum(1 for y, preds in zip(y_true, topk_labels) if y in list(preds)[:k])
    return hits / len(y_true) if y_true else 0.0


def threshold_curve(y_true: Sequence[str], top1: Sequence[str], p1: Sequence[float],
                    thresholds=(0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)) -> List[Dict]:
    rows, n = [], len(y_true)
    for tau in thresholds:
        idx = [i for i in range(n) if p1[i] >= tau]
        correct = sum(1 for i in idx if top1[i] == y_true[i])
        rows.append({
            "tau": tau,
            "accepted": len(idx),
            "coverage": len(idx) / n if n else 0.0,
            "precision": correct / len(idx) if idx else 1.0,
            "to_expert": n - len(idx),
        })
    return rows


def most_confused(cm: np.ndarray, labels: Sequence[str], top: int = 10) -> List[Dict]:
    pairs = []
    for i in range(len(labels)):
        for j in range(len(labels)):
            if i != j and cm[i][j] > 0:
                pairs.append({"true": labels[i], "predicted": labels[j], "count": int(cm[i][j])})
    return sorted(pairs, key=lambda x: -x["count"])[:top]


# ---------- прогон модели ----------

def collect_samples(data_dir: str, class_names: Sequence[str], limit: Optional[int]):
    samples, unmapped = [], []
    for folder in sorted(os.listdir(data_dir)):
        path = os.path.join(data_dir, folder)
        if not os.path.isdir(path):
            continue
        label = map_folder(folder, class_names)
        if label is None or label not in class_names:
            unmapped.append(folder)
            continue
        files = sorted(f for f in os.listdir(path) if f.lower().endswith(IMAGE_EXT))
        if limit:
            files = files[:limit]
        samples += [(os.path.join(path, f), label) for f in files]
    return samples, unmapped


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", required=True, help="каталог выборки с подкаталогами по классам")
    ap.add_argument("--out", default="ml_eval/report", help="каталог отчёта")
    ap.add_argument("--limit", type=int, default=None, help="не более N изображений на класс")
    ap.add_argument("--no-correction", action="store_true", help="оценивать сеть без корректирующего слоя")
    ap.add_argument("--ood", action="store_true",
                    help="выборка вне классов модели: считать только долю p1 >= tau (ложная уверенность)")
    args = ap.parse_args(argv)

    sys.path.insert(0, os.getcwd())
    from app.ml import get_classifier  # тот же способ загрузки, что и в приложении
    from app.ml.correction_model import apply_correction_model

    clf = get_classifier()
    labels = list(clf.class_names)
    os.makedirs(args.out, exist_ok=True)

    if args.ood:
        files = []
        for root, _, names in os.walk(args.data):
            files += [os.path.join(root, f) for f in names if f.lower().endswith(IMAGE_EXT)]
        p1 = []
        for f in sorted(files):
            preds = clf.predict(f, top_k=3)
            if not args.no_correction:
                preds = apply_correction_model(preds, top_k=3)
            p1.append(preds[0][1] if preds else 0.0)
        res = {"n": len(p1), "false_confidence": {str(t): sum(p >= t for p in p1) / len(p1) if p1 else 0.0
                                                  for t in (0.3, 0.5, 0.6, 0.7)}}
        json.dump(res, open(os.path.join(args.out, "ood_report.json"), "w"), ensure_ascii=False, indent=2)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    samples, unmapped = collect_samples(args.data, labels, args.limit)
    if unmapped:
        print("ВНИМАНИЕ: каталоги не сопоставлены с классами модели:", ", ".join(unmapped))
    if not samples:
        sys.exit("Нет изображений для оценки")

    idx = {c: i for i, c in enumerate(labels)}
    cm = np.zeros((len(labels), len(labels)), dtype=int)
    y_true, top1, p1, top3 = [], [], [], []
    for k, (path, label) in enumerate(samples, 1):
        preds = clf.predict(path, top_k=3)
        if not args.no_correction:
            preds = apply_correction_model(preds, top_k=3)
        pred_labels = [p[0] for p in preds]
        y_true.append(label)
        top1.append(pred_labels[0])
        p1.append(float(preds[0][1]))
        top3.append(pred_labels)
        cm[idx[label]][idx[pred_labels[0]]] += 1
        if k % 500 == 0:
            print(f"обработано {k} из {len(samples)}")

    m = compute_metrics(cm)
    curve = threshold_curve(y_true, top1, p1)
    report = {
        "n": m["n"], "accuracy": m["accuracy"], "top3_accuracy": topk_accuracy(y_true, top3, 3),
        "macro_precision": m["macro_precision"], "macro_recall": m["macro_recall"],
        "macro_f1": m["macro_f1"], "weighted_f1": m["weighted_f1"],
        "correction_applied": not args.no_correction,
        "threshold_curve": curve,
        "tau_for_precision_090": next((r["tau"] for r in curve if r["precision"] >= 0.90 and r["accepted"]), None),
        "most_confused": most_confused(cm, labels),
        "unmapped_folders": unmapped,
    }
    with open(os.path.join(args.out, "report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.out, "confusion_matrix.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["true\\pred"] + labels)
        for i, c in enumerate(labels):
            w.writerow([c] + cm[i].tolist())
    with open(os.path.join(args.out, "per_class.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["class", "support", "precision", "recall", "f1"])
        for i, c in enumerate(labels):
            w.writerow([c, m["support"][i], round(m["precision"][i], 4), round(m["recall"][i], 4), round(m["f1"][i], 4)])
    with open(os.path.join(args.out, "threshold_curve.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(curve[0].keys())); w.writeheader(); w.writerows(curve)
    print(json.dumps({k: v for k, v in report.items() if k not in ("threshold_curve", "most_confused")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
