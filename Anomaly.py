import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest
import datetime

# ============================================================
#  Login Activity Anomaly Detection — Standalone Script
#  Features: multi-feature detection (hour + day + frequency)
#            risk scoring (Low / Medium / High)
#            fixed: no infinite loop
# ============================================================

CSV_PATH = "activity.csv"

# ---------------- Load & Prepare Data ----------------
print("\n===== Login Activity Anomaly Detection =====\n")

try:
    data = pd.read_csv(CSV_PATH)
except FileNotFoundError:
    print(f"ERROR: '{CSV_PATH}' not found. Please ensure the file exists.")
    exit(1)

# Ensure multi-feature columns exist
if "Day_of_Week" not in data.columns:
    data["Day_of_Week"] = 0   # default Monday if missing

if "Login_Count" not in data.columns:
    # Compute cumulative login count per user
    data["Login_Count"] = data.groupby("User").cumcount() + 1

# Feature matrix — multi-feature detection
FEATURES = ["Login_Hour", "Day_of_Week", "Login_Count"]
X = data[FEATURES].fillna(0)

# ---------------- Train Model ----------------
model = IsolationForest(contamination=0.2, random_state=42)
model.fit(X)

# ---------------- Predict ----------------
data["Anomaly"]       = model.predict(X)          # 1=normal, -1=anomaly
data["Anomaly_Score"] = model.decision_function(X)

# ---------------- Risk Label ----------------
def get_risk(score, label):
    if label == 1:
        return "Low"
    elif score >= -0.1:
        return "Medium"
    else:
        return "High"

data["Risk_Level"] = data.apply(
    lambda r: get_risk(r["Anomaly_Score"], r["Anomaly"]), axis=1
)

# ---------------- Display Results ----------------
print(data[["User", "Login_Hour", "Day_of_Week", "Login_Count",
            "Anomaly_Score", "Anomaly", "Risk_Level"]].to_string(index=False))

print("\n\n===== Suspicious Login Alerts =====\n")
alerts = data[data["Anomaly"] == -1]

if alerts.empty:
    print("✅ No suspicious logins detected.")
else:
    for _, row in alerts.iterrows():
        user  = row.get("User", "Unknown")
        hour  = int(row["Login_Hour"])
        risk  = row["Risk_Level"]
        score = row["Anomaly_Score"]
        day   = int(row["Day_of_Week"])
        day_name = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][day] if 0 <= day <= 6 else "?"
        print(f"⚠  ALERT | User: {user:<10} | Hour: {hour:02d}:00 | Day: {day_name} "
              f"| Risk: {risk:<6} | Score: {score:.4f}")

# ---------------- Summary ----------------
total      = len(data)
anomalies  = int((data["Anomaly"] == -1).sum())
normal     = total - anomalies
high_risk  = int((data["Risk_Level"] == "High").sum())
med_risk   = int((data["Risk_Level"] == "Medium").sum())

print("\n===== Summary =====")
print(f"Total Logins     : {total}")
print(f"Normal Logins    : {normal}")
print(f"Anomalies Found  : {anomalies}")
print(f"  ↳ High Risk    : {high_risk}")
print(f"  ↳ Medium Risk  : {med_risk}")

# ---------------- Save Results ----------------
out_path = "results.csv"
data.to_csv(out_path, index=False)
print(f"\n✅ Results saved to '{out_path}'")

# ---------------- Plot ----------------
data["Index"] = range(len(data))

normal_data  = data[data["Anomaly"] ==  1]
anomaly_data = data[data["Anomaly"] == -1]
medium_data  = data[(data["Anomaly"] == -1) & (data["Risk_Level"] == "Medium")]
high_data    = data[(data["Anomaly"] == -1) & (data["Risk_Level"] == "High")]

plt.figure(figsize=(12, 6))
ax = plt.gca()
ax.set_facecolor("#1e293b")
plt.gcf().patch.set_facecolor("#0f172a")

plt.plot(data["Index"], data["Login_Hour"],
         color="cyan", linewidth=2, label="Login Activity")

if not high_data.empty:
    plt.scatter(high_data["Index"], high_data["Login_Hour"],
                color="red", marker="X", s=180, zorder=5, label="High Risk Anomaly")

if not medium_data.empty:
    plt.scatter(medium_data["Index"], medium_data["Login_Hour"],
                color="orange", marker="^", s=150, zorder=5, label="Medium Risk Anomaly")

plt.title("User Login Activity — Anomaly Detection", color="white", fontsize=14)
plt.xlabel("Login Attempt Number", color="white")
plt.ylabel("Login Hour (24hr)", color="white")
plt.tick_params(colors="white")
plt.legend(facecolor="#1e293b", labelcolor="white")
plt.grid(color="#334155", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("anomaly_plot.png", dpi=150, bbox_inches="tight")
print("📊 Plot saved to 'anomaly_plot.png'")
plt.show()

# ---------------- Real-Time Simulation (FIXED — no infinite loop) ----------------
print("\n===== Real-Time Login Simulation (10 samples) =====\n")

import random

NUM_SAMPLES = 10   # ✅ Fixed: finite loop instead of while True

for i in range(NUM_SAMPLES):
    sim_hour     = random.randint(0, 23)
    sim_day      = random.randint(0, 6)
    sim_count    = random.randint(1, 20)
    sim_features = [[sim_hour, sim_day, sim_count]]

    pred  = model.predict(sim_features)[0]
    score = model.decision_function(sim_features)[0]
    risk  = get_risk(score, pred)
    day_name = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][sim_day]

    status = "⚠  SUSPICIOUS" if pred == -1 else "✓  Normal     "
    print(f"[{i+1:02d}] {status} | Hour: {sim_hour:02d}:00 | Day: {day_name} "
          f"| Count: {sim_count:02d} | Risk: {risk:<6} | Score: {score:.4f}")

print("\n✅ Simulation complete.")
