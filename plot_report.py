"""Генерация рисунков для диплома по результатам evaluate_model.py."""
import argparse
import json
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # чтобы работало без графической оболочки в Docker
import matplotlib.pyplot as plt
import numpy as np

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="input_dir", default="ml/report", help="папка с report.json и csv")
    ap.add_argument("--out", dest="out_dir", default="ml/report/figures", help="куда сохранять рисунки")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)

    # --- 1. Загружаем отчёт ---
    with open(os.path.join(args.input_dir, "report.json"), "r", encoding="utf-8") as f:
        report = json.load(f)

    # --- 2. Матрица ошибок (для реальной модели) ---
    cm_path = os.path.join(args.input_dir, "confusion_matrix.csv")
    if os.path.exists(cm_path):
        cm = pd.read_csv(cm_path, index_col=0)
        plt.figure(figsize=(20, 16))
        plt.imshow(cm.values, cmap="Blues", aspect="auto")
        plt.colorbar(label="Количество изображений")
        plt.xticks(range(len(cm.columns)), cm.columns, rotation=90, fontsize=7)
        plt.yticks(range(len(cm.index)), cm.index, fontsize=7)
        plt.xlabel("Предсказанный класс")
        plt.ylabel("Истинный класс")
        plt.title(f"Матрица ошибок (N = {report['n']})", fontsize=14)
        plt.tight_layout()
        plt.savefig(os.path.join(args.out_dir, "fig_real_confusion_matrix.png"), dpi=200)
        plt.close()
        print("Сохранено: fig_real_confusion_matrix.png")

    # --- 3. Метрики по классам (per_class.csv) ---
    pc_path = os.path.join(args.input_dir, "per_class.csv")
    if os.path.exists(pc_path):
        pc = pd.read_csv(pc_path)
        # Сортируем по F1 для наглядности
        pc = pc.sort_values("f1", ascending=True)

        # Столбчатая диаграмма F1 по всем классам
        plt.figure(figsize=(12, 10))
        plt.barh(pc["class"], pc["f1"], color="tab:blue")
        plt.xlabel("F1-мера")
        plt.title("F1-мера по классам (реальная модель)")
        plt.grid(axis="x", alpha=0.3)
        plt.tight_layout()
        plt.savefig(os.path.join(args.out_dir, "fig_real_f1_per_class.png"), dpi=200)
        plt.close()
        print("Сохранено: fig_real_f1_per_class.png")

        # Топ-10 худших классов (для текста диплома)
        worst = pc.head(10)
        plt.figure(figsize=(9, 6))
        plt.barh(worst["class"], worst["f1"], color="tab:red")
        plt.xlabel("F1-мера")
        plt.title("10 классов с наименьшей F1-мерой")
        plt.grid(axis="x", alpha=0.3)
        plt.tight_layout()
        plt.savefig(os.path.join(args.out_dir, "fig_real_worst10_f1.png"), dpi=200)
        plt.close()
        print("Сохранено: fig_real_worst10_f1.png")

    # --- 4. Кривая порога (threshold_curve) ---
    if "threshold_curve" in report:
        curve = report["threshold_curve"]
        taus = [r["tau"] for r in curve]
        covs = [r["coverage"] * 100 for r in curve]
        precs = [r["precision"] * 100 for r in curve]
        to_expert = [r["to_expert"] for r in curve]

        fig, ax1 = plt.subplots(figsize=(9, 6))
        ax1.plot(taus, covs, "o-", color="tab:blue", label="Покрытие C(τ), %")
        ax1.plot(taus, precs, "s-", color="tab:red", label="Точность P(τ), %")
        ax1.set_xlabel("Порог уверенности τ")
        ax1.set_ylabel("Процент (%)")
        ax1.set_ylim(0, 105)
        ax1.set_title("Покрытие и точность при разных порогах (реальная модель)")
        ax1.grid(alpha=0.3)
        ax1.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(args.out_dir, "fig_real_threshold_curve.png"), dpi=200)
        plt.close()
        print("Сохранено: fig_real_threshold_curve.png")

    # --- 5. Сводная таблица (метрики + целевые значения) ---
    summary = {
        "Показатель": ["Accuracy", "Macro-F1", "Weighted-F1", "Top-3 accuracy", "N"],
        "Цель": [0.90, 0.85, "-", 0.97, "-"],
        "Факт": [
            report["accuracy"],
            report["macro_f1"],
            report["weighted_f1"],
            report["top3_accuracy"],
            report["n"],
        ],
    }
    df_sum = pd.DataFrame(summary)
    plt.figure(figsize=(8, 3))
    plt.axis("off")
    table = plt.table(
        cellText=df_sum.values,
        colLabels=df_sum.columns,
        cellLoc="center",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 1.8)
    plt.title("Результаты оценки модели (таблица 72)", fontsize=12, pad=20)
    plt.tight_layout()
    plt.savefig(os.path.join(args.out_dir, "fig_real_table72.png"), dpi=200, bbox_inches="tight")
    plt.close()
    print("Сохранено: fig_real_table72.png")

    print(f"\nВсе рисунки сохранены в: {args.out_dir}")

if __name__ == "__main__":
    main()