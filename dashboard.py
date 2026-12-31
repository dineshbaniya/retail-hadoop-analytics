import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

Path("reports").mkdir(exist_ok=True)
df = pd.read_csv("results.txt", sep="\t", names=["Key", "Value"])
df[["Metric", "Name"]] = df["Key"].str.split("|", expand=True)

def get(metric):
    return df[df["Metric"] == metric][["Name", "Value"]].sort_values("Name")

stores, products, cats = get("STORE"), get("PRODUCT"), get("CATEGORY")
hourly, daily = get("HOUR"), get("DAY")
top_stores = stores.nlargest(10, "Value")
bottom_stores = stores.nsmallest(10, "Value")
top_products = products.nlargest(10, "Value")
daily["Change_Percent"] = daily["Value"].pct_change() * 100
alerts = daily[daily["Change_Percent"] <= -10]

def save(name):
    plt.tight_layout()
    plt.savefig("reports/" + name, dpi=150)
    plt.close()

# 1. Horizontal bar: top stores
plt.figure(figsize=(10, 6))
bars = plt.barh(top_stores["Name"][::-1], top_stores["Value"][::-1] / 1e5,
                color="#2a9d8f")
plt.bar_label(bars, fmt="%.1f", padding=3)
plt.title("Top 10 Stores by Revenue")
plt.xlabel("Revenue (INR lakh)")
save("1_top_stores.png")

# 2. Lollipop: best-selling products
p = top_products[::-1]
plt.figure(figsize=(10, 6))
plt.hlines(p["Name"], 0, p["Value"], color="#e76f51", linewidth=2)
plt.plot(p["Value"], p["Name"], "o", color="#e76f51", markersize=10)
plt.xlim(left=0)
plt.title("Top 10 Best-Selling Products")
plt.xlabel("Units sold")
save("2_top_products.png")

# 3. Donut: category share
c = cats.sort_values("Value", ascending=False)
share = c["Value"] / c["Value"].sum() * 100
plt.figure(figsize=(9, 6))
wedges, _ = plt.pie(c["Value"], startangle=90, counterclock=False,
                    wedgeprops={"width": 0.4})
plt.legend(wedges, [f"{n}: {s:.1f}%" for n, s in zip(c["Name"], share)],
           loc="center left", bbox_to_anchor=(0.95, 0.5))
plt.text(0, 0, f"Rs {c['Value'].sum() / 1e7:.2f}\ncrore",
         ha="center", va="center", fontsize=14)
plt.title("Revenue Share by Category")
save("3_category_share.png")

# 4. 24-hour clock: revenue by hour
angles = hourly["Name"].astype(int) / 24 * 2 * np.pi
plt.figure(figsize=(8, 8))
ax = plt.subplot(projection="polar")
ax.set_theta_zero_location("N")
ax.set_theta_direction(-1)
ax.bar(angles, hourly["Value"] / 1e7, width=2 * np.pi / 24 * 0.9,
       align="edge", color="#457b9d")
ax.set_xticks(np.arange(24) / 24 * 2 * np.pi)
ax.set_xticklabels([f"{h:02d}" for h in range(24)])
ax.set_title("Revenue by Hour (24-hour clock, INR crore)", pad=20)
save("4_hourly_clock.png")

# 5. Area chart: daily sales
days = daily["Name"].str[5:]
values = daily["Value"] / 1e7
plt.figure(figsize=(10, 5))
plt.fill_between(days, values, color="#8ab17d", alpha=0.5)
plt.plot(days, values, color="#386641", marker="s")
for d, v, ch in zip(days, values, daily["Change_Percent"]):
    label = f"{v:.2f}" if pd.isna(ch) else f"{v:.2f}\n({ch:+.1f}%)"
    plt.annotate(label, (d, v), xytext=(0, 8),
                 textcoords="offset points", ha="center")
plt.ylim(0, values.max() * 1.25)
plt.title("Daily Sales (month-day)")
plt.ylabel("Revenue (INR crore)")
save("5_daily_sales.png")

for name, data in [("top_stores", top_stores), ("bottom_stores", bottom_stores),
                   ("top_products", top_products), ("daily_sales", daily),
                   ("sales_alerts", alerts)]:
    data.to_csv(f"reports/{name}.csv", index=False)

print("Highest revenue store:", top_stores.iloc[0].tolist())
print("Lowest revenue store:", bottom_stores.iloc[0].tolist())
print("Top product:", top_products.iloc[0].tolist())
if alerts.empty:
    print("No daily sales drop of 10% or more.")
for _, r in alerts.iterrows():
    print(f"ALERT: {r['Name']} sales fell {abs(r['Change_Percent']):.2f}%")
print("5 charts saved in the reports folder.")
