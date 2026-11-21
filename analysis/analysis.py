import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

survey = pd.read_csv("csv/survey.csv")
print(f"Всего анкет: {len(survey)}")

platforms = survey["preferred_platform"].fillna("Нет ответа")
platform_counts = platforms.value_counts()

print("\nВыбор платформы")
print(platform_counts.to_string())

platform_counts = platform_counts.sort_values()

plt.figure(figsize=(8, 5))
bars = plt.barh(platform_counts.index, platform_counts)
plt.bar_label(bars, padding=4)
plt.xlim(0, platform_counts.max() * 1.15)
plt.title("Какую платформу выбрали в анкете")
plt.xlabel("Количество ответов")
plt.tight_layout()
plt.savefig("analysis/platform_counts.png", dpi=150)
plt.close()

features = survey["top_feature"]
feature_counts = features.value_counts()
answered = feature_counts.sum()
missing = features.isna().sum()

plt.figure(figsize=(11, 6))
plt.pie(
    feature_counts,
    labels=feature_counts.index,
    autopct="%1.1f%%",
    startangle=90,
)
plt.title("Какие функции выбрали участники анкеты\n" f"Ответили: {answered} из {len(survey)}. Пропустили: {missing}")
plt.tight_layout()
plt.savefig("analysis/feature_counts.png", dpi=150, bbox_inches="tight")
plt.close()

arrivals = pd.read_csv("csv/arrivals.csv", parse_dates=["planned_time"])
arrivals["hour"] = arrivals["planned_time"].dt.hour
completed = arrivals[arrivals["is_cancelled"] == False]

delay_column = completed["delay_min"]
known_delays = delay_column[~delay_column.isna()]
delays = np.array(known_delays)

late_arrivals = delays >= 10
late_count = np.sum(late_arrivals)
late_share = np.mean(late_arrivals) * 100

print(f"\nОпоздали на 10 минут и больше: {late_count} из {len(delays)}")
print(f"Доля таких прибытий: {late_share:.1f}%")
hourly_delays = completed.groupby("hour")["delay_min"].agg(["median", "count"])

print("\nОтклонение от расписания по часам")
print(hourly_delays.to_string())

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
