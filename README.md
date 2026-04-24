# 🔐 Login Activity Monitoring System

A real-time login anomaly detection system built using Machine Learning and Streamlit. It monitors user login behaviour and automatically flags suspicious activity using the Isolation Forest algorithm.

---

## 📌 Project Overview

This project detects unusual login patterns by analyzing:
- Login hour (time of day)
- Day of week
- Login frequency per user

It provides a live dashboard with alerts, risk scoring, and visual graphs.

---

## ✨ Features

- 🔑 User login page with input validation
- 🚨 Real-time suspicious login detection
- 📊 Interactive dashboard with login activity graph
- 📋 Complete login history table
- 🖥️ Device & IP address tracking
- ⏱️ Session timer
- ⚠️ Risk scoring — Low / Medium / High
- 💾 Auto-saves all login data to CSV

---

## 🛠️ Technologies Used

| Technology     | Purpose                        |
|----------------|--------------------------------|
| Python 3       | Core programming language      |
| Streamlit      | Web dashboard UI               |
| Scikit-learn   | IsolationForest ML model       |
| Pandas         | Data handling and CSV storage  |
| Matplotlib     | Login activity graph           |
| Socket/Platform| Device & IP info collection    |

---

## 📁 Project Structure

```
anomaly_project/
│
├── app.py              # Main Streamlit web application
├── Anomaly.py          # Standalone anomaly detection script
├── activity.csv        # Login activity dataset
├── README.md           # Project documentation
└── requirements.txt    # Required Python libraries
```

---

## ⚙️ How to Install & Run

### Step 1 — Install required libraries
```bash
pip install -r requirements.txt
```

### Step 2 — Run the Streamlit app
```bash
streamlit run app.py
```

### Step 3 — (Optional) Run standalone detection script
```bash
python Anomaly.py
```

---

## 🤖 How It Works

1. User logs in through the web interface
2. Login details (hour, day, frequency) are recorded in `activity.csv`
3. The **Isolation Forest** model analyzes the login pattern
4. If the pattern is unusual, it is flagged as suspicious
5. Risk level is assigned — Low, Medium, or High
6. Dashboard displays alerts, history, and graphs in real time

### Why Isolation Forest?
- It is an **unsupervised** algorithm — no labeled data needed
- Works well for **anomaly detection** in small datasets
- The `contamination=0.2` parameter means it expects ~20% of logins to be anomalous

---

## 📊 Sample Output

- ✅ Normal login → Green alert, Low risk
- ⚠️ Suspicious login → Red alert, High risk
- 📈 Graph shows login hours over time with anomalies marked in red

---

## 👨‍💻 Developed By

- Name: Ritu
- Branch: B.Tech CSE — 2nd Year  
- College: CGC UNIVERSITY MOHALI 

---

## 📚 References

- [Scikit-learn IsolationForest Documentation](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html)
- [Streamlit Documentation](https://docs.streamlit.io)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
