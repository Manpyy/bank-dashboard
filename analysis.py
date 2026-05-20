import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load data
df = pd.read_csv("data/td_branch_data.csv")

# =========================
# FILTER REGION
# =========================

df = df[df["Region"] == "Southwest Ontario"]

# =========================
# KPI CALCULATIONS
# =========================

df["Profit"] = df["Sales"] - df["Cost"]
df["Profit Margin %"] = (df["Profit"] / df["Sales"]) * 100

# =========================
# EXECUTIVE SUMMARY
# =========================

print("\n===== SOUTHWEST ONTARIO SUMMARY =====")
print(f"Total Sales: ${df['Sales'].sum():,.0f}")
print(f"Total Profit: ${df['Profit'].sum():,.0f}")
print(f"Avg Profit Margin: {df['Profit Margin %'].mean():.2f}%")

# =========================
# BRANCH PERFORMANCE (CORE VIEW)
# =========================

branch_kpi = df.groupby("Branch")[["Sales", "Profit", "Customers"]].sum().sort_values(by="Profit", ascending=False)

print("\n===== BRANCH PERFORMANCE (SW ONTARIO) =====")
print(branch_kpi)

# =========================
# PRODUCT PERFORMANCE BY BRANCH REGION
# =========================

product_kpi = df.groupby("Product")[["Sales", "Profit"]].sum().sort_values(by="Profit", ascending=False)

print("\n===== PRODUCT PERFORMANCE =====")
print(product_kpi)

# =========================
# VISUAL 1: PROFIT BY BRANCH
# =========================

plt.figure(figsize=(8,5))
sns.barplot(x=branch_kpi.index, y=branch_kpi["Profit"], palette="Blues_r")
plt.title("Profit by Branch (Southwest Ontario)")
plt.xlabel("Branch")
plt.ylabel("Profit")
plt.show()

# =========================
# VISUAL 2: SALES BY BRANCH
# =========================

plt.figure(figsize=(8,5))
sns.barplot(x=branch_kpi.index, y=branch_kpi["Sales"], palette="Greens_r")
plt.title("Sales by Branch (Southwest Ontario)")
plt.xlabel("Branch")
plt.ylabel("Sales")
plt.show()

# =========================
# VISUAL 3: PRODUCT PROFIT
# =========================

plt.figure(figsize=(8,5))
sns.barplot(x=product_kpi.index, y=product_kpi["Profit"], palette="Oranges_r")
plt.title("Product Profit Contribution")
plt.xticks(rotation=20)
plt.show()

# =========================
# EXPORT DASHBOARD
# =========================

with pd.ExcelWriter("sw_ontario_branch_dashboard.xlsx") as writer:
    df.to_excel(writer, sheet_name="Raw Data", index=False)
    branch_kpi.to_excel(writer, sheet_name="Branch KPI")
    product_kpi.to_excel(writer, sheet_name="Product KPI")

print("\nExcel dashboard created: sw_ontario_branch_dashboard.xlsx")