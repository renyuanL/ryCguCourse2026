# -*- coding: utf-8 -*-
"""
退休方案比較（含 matplotlib 圖表）
--------------------------------------------------
方案1：
    初始資金 2,000,000
    每年固定領 12% = 240,000
    王先生去世後，剩餘資金歸金融機構

方案2：
    初始資金 2,000,000
    年化報酬率 10%
    每年固定提領 6% * 初始本金 = 120,000
    王先生去世後，剩餘資產留給子女

方案3：
    初始資金 2,000,000
    年化報酬率 10%
    每年提領「當年年初資產」的 6%
    但每年提領上限 360,000
    王先生去世後，剩餘資產留給子女

本程式功能：
1. 模擬三方案每年的資產與提領
2. 列出 10 / 20 / 30 年摘要比較
3. 使用 matplotlib 畫圖：
   - 年末資產變化
   - 累積提領現金
   - 每年提領金額
   - 家庭總價值變化
"""

import pandas as pd
import matplotlib.pyplot as plt

#  有些電腦 matplotlib 預設字型不支援中文，可以在程式前面加：
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei"]
plt.rcParams["axes.unicode_minus"] = False

# =========================================================
# 1. 基本參數設定
# =========================================================
INITIAL_ASSET = 2_000_000      # 初始退休金
ANNUAL_RETURN = 0.10           # 年化報酬率 10%
YEARS = 40                     # 模擬年數，可自行修改

# 方案1：每年固定領 12% * 初始本金
SCHEME1_WITHDRAW = INITIAL_ASSET * 0.12   # 240,000

# 方案2：每年固定領 6% * 初始本金
SCHEME2_WITHDRAW = INITIAL_ASSET * 0.06   # 120,000

# 方案3：每年提領年初資產的 6%，但有上限
SCHEME3_RATE = 0.06
SCHEME3_CAP = 360_000


# =========================================================
# 2. 方案1：固定提領 240,000，不留遺產
# =========================================================
def simulate_scheme1(years: int) -> pd.DataFrame:
    """
    方案1模擬：
    - 每年固定領 240,000
    - 因為題目設定剩餘資金歸金融機構，所以對家庭而言遺產為 0
    - 這裡仍保留年度提領與累積提領，方便畫圖比較
    """
    rows = []
    cumulative_cash = 0

    for year in range(1, years + 1):
        withdraw = SCHEME1_WITHDRAW
        cumulative_cash += withdraw

        rows.append({
            "year": year,
            "start_asset": None,             # 方案1不追蹤可繼承資產
            "growth": None,
            "withdraw": withdraw,
            "end_asset": 0,                  # 家庭視角下，遺產視為 0
            "cumulative_cash": cumulative_cash,
            "total_family_value": cumulative_cash
        })

    return pd.DataFrame(rows)


# =========================================================
# 3. 方案2：10%報酬，每年固定領 120,000
# =========================================================
def simulate_scheme2(years: int) -> pd.DataFrame:
    """
    方案2模擬：
    遞迴公式：
        A_n = A_(n-1) * (1 + 0.10) - 120000
    """
    asset = INITIAL_ASSET
    cumulative_cash = 0
    rows = []

    for year in range(1, years + 1):
        start_asset = asset
        growth = start_asset * ANNUAL_RETURN
        withdraw = SCHEME2_WITHDRAW
        end_asset = start_asset + growth - withdraw
        cumulative_cash += withdraw

        rows.append({
            "year": year,
            "start_asset": start_asset,
            "growth": growth,
            "withdraw": withdraw,
            "end_asset": end_asset,
            "cumulative_cash": cumulative_cash,
            "total_family_value": cumulative_cash + end_asset
        })

        asset = end_asset

    return pd.DataFrame(rows)


# =========================================================
# 4. 方案3：10%報酬，每年提領資產 6%，上限 360,000
# =========================================================
def simulate_scheme3(years: int) -> pd.DataFrame:
    """
    方案3模擬：
    - 每年提領 = min(年初資產 * 6%, 360000)
    - 年末資產 = 年初資產 + 投資成長 - 提領

    若尚未碰到上限時，資產遞迴：
        A_n = A_(n-1) * (1 + 0.10 - 0.06) = 1.04 * A_(n-1)
    """
    asset = INITIAL_ASSET
    cumulative_cash = 0
    rows = []

    for year in range(1, years + 1):
        start_asset = asset
        growth = start_asset * ANNUAL_RETURN
        withdraw = min(start_asset * SCHEME3_RATE, SCHEME3_CAP)
        end_asset = start_asset + growth - withdraw
        cumulative_cash += withdraw

        rows.append({
            "year": year,
            "start_asset": start_asset,
            "growth": growth,
            "withdraw": withdraw,
            "end_asset": end_asset,
            "cumulative_cash": cumulative_cash,
            "total_family_value": cumulative_cash + end_asset
        })

        asset = end_asset

    return pd.DataFrame(rows)


# =========================================================
# 5. 整理摘要表
# =========================================================
def summarize_at_years(check_years=(10, 20, 30)) -> pd.DataFrame:
    """
    比較指定年數下三個方案的：
    - 累積提領現金
    - 遺產 / 剩餘資產
    - 家庭總價值
    """
    result = []

    for y in check_years:
        df1 = simulate_scheme1(y)
        df2 = simulate_scheme2(y)
        df3 = simulate_scheme3(y)

        last1 = df1.iloc[-1]
        last2 = df2.iloc[-1]
        last3 = df3.iloc[-1]

        result.append({
            "years": y,

            "方案1_累積現金": round(last1["cumulative_cash"], 2),
            "方案1_遺產": round(last1["end_asset"], 2),
            "方案1_家庭總價值": round(last1["total_family_value"], 2),

            "方案2_累積現金": round(last2["cumulative_cash"], 2),
            "方案2_遺產": round(last2["end_asset"], 2),
            "方案2_家庭總價值": round(last2["total_family_value"], 2),

            "方案3_累積現金": round(last3["cumulative_cash"], 2),
            "方案3_遺產": round(last3["end_asset"], 2),
            "方案3_家庭總價值": round(last3["total_family_value"], 2),
            "方案3_當年提領": round(last3["withdraw"], 2),
        })

    return pd.DataFrame(result)


# =========================================================
# 6. 找出方案3何時碰到提領上限
# =========================================================
def find_scheme3_cap_year(max_year=100):
    """
    找出方案3第幾年開始碰到 360,000 提領上限
    若 max_year 內沒碰到，回傳 None
    """
    asset = INITIAL_ASSET

    for year in range(1, max_year + 1):
        withdraw = min(asset * SCHEME3_RATE, SCHEME3_CAP)

        if abs(withdraw - SCHEME3_CAP) < 1e-9:
            return year

        growth = asset * ANNUAL_RETURN
        asset = asset + growth - withdraw

    return None


# =========================================================
# 7. 畫圖函式
# =========================================================
def plot_results(df1: pd.DataFrame, df2: pd.DataFrame, df3: pd.DataFrame):
    """
    使用 matplotlib 畫三張圖：
    1. 年末資產變化圖
    2. 累積提領現金圖
    3. 每年提領金額圖
    """

    # -----------------------------
    # 圖1：年末資產變化圖
    # -----------------------------
    plt.figure(figsize=(10, 6))
    plt.plot(df1["year"], df1["end_asset"], marker="o", label="方案1：年末資產（家庭視角）")
    plt.plot(df2["year"], df2["end_asset"], marker="o", label="方案2：年末資產")
    plt.plot(df3["year"], df3["end_asset"], marker="o", label="方案3：年末資產")
    plt.title("三種退休方案：年末資產變化")
    plt.xlabel("年份")
    plt.ylabel("金額")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    # -----------------------------
    # 圖2：累積提領現金圖
    # -----------------------------
    plt.figure(figsize=(10, 6))
    plt.plot(df1["year"], df1["cumulative_cash"], marker="o", label="方案1：累積提領")
    plt.plot(df2["year"], df2["cumulative_cash"], marker="o", label="方案2：累積提領")
    plt.plot(df3["year"], df3["cumulative_cash"], marker="o", label="方案3：累積提領")
    plt.title("三種退休方案：累積提領現金")
    plt.xlabel("年份")
    plt.ylabel("金額")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    # -----------------------------
    # 圖3：每年提領金額圖
    # -----------------------------
    plt.figure(figsize=(10, 6))
    plt.plot(df1["year"], df1["withdraw"], marker="o", label="方案1：每年提領")
    plt.plot(df2["year"], df2["withdraw"], marker="o", label="方案2：每年提領")
    plt.plot(df3["year"], df3["withdraw"], marker="o", label="方案3：每年提領")
    plt.title("三種退休方案：每年提領金額")
    plt.xlabel("年份")
    plt.ylabel("金額")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    # ------------------------------
    # 圖4：家庭總價值變化圖
    # ------------------------------
    plt.figure(figsize=(10, 6))
    plt.plot(df1["year"], df1["total_family_value"], marker="o", label="方案1：家庭總價值")
    plt.plot(df2["year"], df2["total_family_value"], marker="o", label="方案2：家庭總價值")
    plt.plot(df3["year"], df3["total_family_value"], marker="o", label="方案3：家庭總價值")
    plt.title("三種退休方案：家庭總價值變化")
    plt.xlabel("年份")
    plt.ylabel("金額")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()



# =========================================================
# 8. 主程式
# =========================================================
if __name__ == "__main__":
    # 執行模擬
    df1 = simulate_scheme1(YEARS)
    df2 = simulate_scheme2(YEARS)
    df3 = simulate_scheme3(YEARS)

    # 顯示前幾年資料
    print("=== 方案1（前5年）===")
    print(df1.head(), "\n")

    print("=== 方案2（前5年）===")
    print(df2.head(), "\n")

    print("=== 方案3（前5年）===")
    print(df3.head(), "\n")

    # 輸出摘要表
    summary = summarize_at_years((10, 20, 30))
    print("=== 10 / 20 / 30 年摘要比較 ===")
    print(summary, "\n")

    # 找出方案3何時碰到上限
    cap_year = find_scheme3_cap_year(100)
    if cap_year is not None:
        print(f"方案3大約在第 {cap_year} 年開始碰到每年 {SCHEME3_CAP:,} 元提領上限。")
    else:
        print("在設定的模擬範圍內，方案3尚未碰到提領上限。")

    # 畫圖
    plot_results(df1, df2, df3)