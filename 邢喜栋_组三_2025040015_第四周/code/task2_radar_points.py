# -*- coding: utf-8 -*-
"""
任务 2：计算并核对雷达点
输入：scan.json（原始测距，保留原始束号）
输出：
  - points.laser.csv：beam_id,angle_deg,range_m,x_laser_m,y_laser_m
  - wall_map.png：雷达原点、两面墙、全部投影点的等比例图
坐标系：以雷达为原点 O(0,0)，+x 向前（前墙 x=A），+y 向左（左墙 y=B）。
角度 θ 从 +x 轴逆时针计量，x = r·cosθ，y = r·sinθ。
"""
import json
import math
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# 中文字体（Windows）
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

# ========== 1. 读取原始 scan.json ==========
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
IMG_DIR = os.path.join(BASE_DIR, "images")
SCAN_PATH = os.path.join(DATA_DIR, "scan.json")
CSV_PATH = os.path.join(DATA_DIR, "points_laser.csv")
FIG_PATH = os.path.join(IMG_DIR, "02_扫描点等比例图.png")

# 墙线位置（与任务 1 几何一致：前墙 x=A，左墙 y=B）
A = 2.5   # 前墙距
B = 3.0   # 左墙距


def load_scan(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def valid_range(r, rmin, rmax):
    """量程有效性判定：非空、有限、在 [range_min, range_max] 内。"""
    if r is None:
        return False
    if not isinstance(r, (int, float)) or not math.isfinite(r):
        return False
    return rmin <= r <= rmax


# ========== 2. 逐束还原角度、过滤、坐标换算 ==========
def compute_points(scan):
    angle_min = float(scan["angle_min_deg"])
    inc = float(scan["angle_increment_deg"])
    rmin = float(scan["range_min_m"])
    rmax = float(scan["range_max_m"])
    ranges = scan["ranges_m"]

    rows = []
    for beam_id, r in enumerate(ranges):
        angle_deg = angle_min + beam_id * inc
        if not valid_range(r, rmin, rmax):
            continue  # 缺测/超量程束不写入 CSV
        theta = math.radians(angle_deg)
        x = r * math.cos(theta)
        y = r * math.sin(theta)
        rows.append({
            "beam_id": beam_id,
            "angle_deg": angle_deg,
            "range_m": float(r),
            "x": x,
            "y": y,
        })
    return rows


# ========== 3. 写 CSV（保留足够精度） ==========
def write_csv(rows, path):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["beam_id", "angle_deg", "range_m", "x_laser_m", "y_laser_m"])
        for row in rows:
            w.writerow([
                row["beam_id"],
                f"{row['angle_deg']:.6f}",
                f"{row['range_m']:.6f}",
                f"{row['x']:.6f}",
                f"{row['y']:.6f}",
            ])


# ========== 4. 等比例绘图 ==========
def draw_map(rows, path):
    fig, ax = plt.subplots(figsize=(7, 7))

    # 两面墙（线段）：前墙 x=A 从 y=0 到 B；左墙 y=B 从 x=0 到 A
    ax.plot([A, A], [0, B], color="#c0392b", lw=2.5, label="前墙 x=A=2.5 m")
    ax.plot([0, A], [B, B], color="#2980b9", lw=2.5, label="左墙 y=B=3.0 m")

    # 雷达原点
    ax.plot(0, 0, marker="*", color="black", markersize=18, label="雷达原点 O(0,0)")

    # 投影点 + 射线
    for row in rows:
        x, y = row["x"], row["y"]
        ax.plot([0, x], [0, y], color="gray", lw=0.8, ls="--", alpha=0.6)
        ax.plot(x, y, marker="o", color="#27ae60", markersize=8)
        ax.annotate(
            f"束{row['beam_id']}\n({x:.3f},{y:.3f})",
            (x, y), textcoords="offset points", xytext=(8, 6), fontsize=9,
        )

    ax.set_xlim(-0.4, A + 0.6)
    ax.set_ylim(-0.4, B + 0.6)
    ax.set_aspect("equal", adjustable="box")  # 等比例
    ax.set_xlabel("x_laser / m（向前）")
    ax.set_ylabel("y_laser / m（向左）")
    ax.set_title("雷达原点、两面墙与投影点（等比例）")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper left", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ========== 5. 墙线偏差核对 ==========
def check_wall(rows, tol=1e-3):
    """
    核对每个投影点到所属墙线的偏差：
      前墙点 |x-A|，左墙点 |y-B|。按更靠近哪面墙判定归属。
    """
    print("束号 | 角度(°) | 距离(m) | x(m) | y(m) | 归属墙 | 墙线偏差(m) | 判定")
    ok = True
    for row in rows:
        dx = abs(row["x"] - A)
        dy = abs(row["y"] - B)
        if dx <= dy:
            wall, dev = "前墙", dx
        else:
            wall, dev = "左墙", dy
        passed = dev <= tol
        ok = ok and passed
        print(f" {row['beam_id']}  | {row['angle_deg']:6.1f} | {row['range_m']:.4f} | "
              f"{row['x']:.4f} | {row['y']:.4f} | {wall} | {dev:.6f} | {'OK' if passed else 'FAIL'}")
    return ok


if __name__ == "__main__":
    scan = load_scan(SCAN_PATH)
    rows = compute_points(scan)
    write_csv(rows, CSV_PATH)
    draw_map(rows, FIG_PATH)

    print(f"有效束数：{len(rows)} / 原始束数：{len(scan['ranges_m'])}")
    all_ok = check_wall(rows, tol=1e-3)
    print("\nCSV 已写入：", CSV_PATH)
    print("墙面图已写入：", FIG_PATH)
    print("全部偏差 ≤ 0.001 m：", all_ok)
