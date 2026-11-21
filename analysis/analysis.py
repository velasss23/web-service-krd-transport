import pandas as pd
import matplotlib.pyplot as plt

survey = pd.read_csv("csv/survey.csv")

platforms = survey["preferred_platform"].fillna("Нет ответа")
platform_counts = platforms.value_counts()

print(f"Всего анкет: {len(survey)}")
print(platform_counts)

ax = platform_counts.sort_values().plot.barh()
ax.set_title("Какую платформу выбрали в анкете")
ax.set_xlabel("Количество ответов")
ax.set_ylabel("")

ax.bar_label(ax.containers[0], padding=4)
ax.margins(x=0.12)

plt.tight_layout()
plt.savefig("analysis/platform_counts.png", dpi=150)

features = survey["top_feature"]
feature_counts = features.value_counts()

answered = int(feature_counts.sum())
missing = int(features.isna().sum())

fig, ax = plt.subplots(figsize=(12, 6))

wedges, _, _ = ax.pie(
    feature_counts,
    startangle=90,
    autopct="%1.1f%%",
    pctdistance=0.78,
    wedgeprops={"width": 0.45, "edgecolor": "white"},
)

legend_labels = [f"{feature} — {count}" for feature, count in feature_counts.items()]

ax.legend(
    wedges,
    legend_labels,
    title="Функция и число голосов",
    loc="center left",
    bbox_to_anchor=(1, 0.5),
)

ax.set_title("Какие функции выбрали участники анкеты")
ax.text(0, 0, f"{answered}\nответов", ha="center", va="center")
fig.text(0.5, 0.03, f"Пропустили вопрос: {missing}", ha="center")

fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig("analysis/feature_counts.png", dpi=150, bbox_inches="tight")
plt.close(fig)

features = survey["top_feature"]
feature_counts = features.value_counts()
missing = features.isna().sum()

plt.figure(figsize=(11, 6))
plt.pie(
    feature_counts,
    labels=feature_counts.index,
    autopct="%1.1f%%",
    startangle=90,
)
plt.title(
    "Какие функции выбрали участники анкеты\n"
    f"Ответили: {feature_counts.sum()} из {len(survey)}. Пропустили: {missing}"
)
plt.tight_layout()
plt.savefig("analysis/feature_counts.png", dpi=150, bbox_inches="tight")
plt.close()

arrivals = pd.read_csv("csv/arrivals.csv", parse_dates=["planned_time"])

completed = arrivals.loc[arrivals["is_cancelled"] == False].copy()
completed["hour"] = completed["planned_time"].dt.hour

hourly_delays = completed.groupby("hour")["delay_min"].agg(["median", "count"])
print(hourly_delays)

# Добавляем все 24 часа, чтобы линия прерывалась там, где нет данных.
median_by_hour = hourly_delays["median"].reindex(range(24))

plt.figure(figsize=(11, 5))
plt.plot(median_by_hour.index, median_by_hour, marker="o")
plt.title("Медианное отклонение от расписания по часам")
plt.xlabel("Час прибытия по расписанию")
plt.ylabel("Медианное отклонение, мин")
plt.xticks(range(24))
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("analysis/hourly_delays.png", dpi=150)
plt.close()
