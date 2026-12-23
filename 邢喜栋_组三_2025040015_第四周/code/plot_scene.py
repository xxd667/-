#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务一、任务三配图

01_墙面俯视尺寸图.png
    前墙 x = A、左墙 y = B 相交的俯视尺寸图，标注墙距与四束方向。
03_车体系射线图.png
    任务三安装变换后，两面墙与四条射线在 base_link 下的样子。

参数与 task1_scan.py / task3_transform_base.py 保持一致。
"""

import csv
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
IMG_DIR = os.path.join(BASE_DIR, "images")

# ---- 场景与安装参数（与脚本一致） ----
A = 2.5           # 前墙 x = A
B = 3.0           # 左墙 y = B
ANGLE_MIN = 0.0
INC = 30.0
N_BEAMS = 4
TX, TY = 0.35, 0.10
YAW_DEG = 12.0


def read_points(path):
    rows = []
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows.append(r)
    return rows


def draw_dimension():
    fig, ax = plt.subplots(figsize=(7.0, 6.4))
    ax.plot([A, A], [0, B], color="#c0392b", lw=2.6, label=f"前墙 x = A = {A:.3f} m")
    ax.plot([0, A], [B, B], color="#1f6fb2", lw=2.6, label=f"左墙 y = B = {B:.3f} m")
    ax.plot(0, 0, marker="*", color="black", markersize=17, zorder=6, label="雷达原点 O(0, 0)")

    # 四束方向（只画方向线，长度到墙面）
    for i in range(N_BEAMS):
        deg = ANGLE_MIN + i * INC
        th = math.radians(deg)
        co, si = math.cos(th), math.sin(th)
        cands = []
        if abs(co) > 1e-9 and co > 0:
            cands.append(A / co)
        if abs(si) > 1e-9 and si > 0:
            cands.append(B / si)
        r = min(cands)
        x, y = r * co, r * si
        ax.plot([0, x], [0, y], ls="--", lw=1.0, color="#7f8c8d", alpha=0.9)
        # 标签沿射线摆，避开坐标轴与墙线
        if abs(si) < 1e-9:            # 束0 贴着 +x 轴
            lx, ly = r * 0.55, 0.10
        elif abs(co) < 1e-9:          # 束3 贴着 +y 轴
            lx, ly = 0.14, r * 0.55
        else:
            lx, ly = x * 0.55, y * 0.55
        ax.annotate(f"束{i}  {deg:.0f}°", (lx, ly), fontsize=9, color="#555")

    # 尺寸标注
    ax.annotate("", xy=(A, -0.42), xytext=(0, -0.42),
                arrowprops=dict(arrowstyle="<->", color="#444", lw=1.2))
    ax.text(A / 2, -0.35, f"A = {A:.3f} m", ha="center", va="bottom", fontsize=10)
    ax.annotate("", xy=(-0.42, B), xytext=(-0.42, 0),
                arrowprops=dict(arrowstyle="<->", color="#444", lw=1.2))
    ax.text(-0.5, B / 2, f"B = {B:.3f} m", rotation=90, ha="right", va="center", fontsize=10)

    # 坐标方向
    ax.annotate("", xy=(0.7, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="#e67e22", lw=1.6))
    ax.text(0.5, 0.24, "+x 向前", color="#e67e22", fontsize=10)
    ax.annotate("", xy=(0, 0.7), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="#e67e22", lw=1.6))
    ax.text(0.12, 0.72, "+y 向左", color="#e67e22", fontsize=10)

    ax.set_xlim(-0.8, A + 0.7)
    ax.set_ylim(-0.7, B + 0.7)
    ax.set_aspect("equal")
    ax.grid(alpha=0.25, ls="--")
    ax.set_xlabel("x / m")
    ax.set_ylabel("y / m")
    ax.set_title("前墙 x=A 与左墙 y=B 相交的俯视尺寸图")
    ax.legend(loc="upper right", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG_DIR, "01_墙面俯视尺寸图.png"), dpi=170)
    plt.close(fig)


def draw_base(rows):
    import math
    yaw = math.radians(YAW_DEG)

    def to_base(x, y):
        return math.cos(yaw) * x - math.sin(yaw) * y + TX, math.sin(yaw) * x + math.cos(yaw) * y + TY

    fig, ax = plt.subplots(figsize=(7.4, 6.2))
    # 两面墙在车体系下的像
    for p1, p2, color, label in (
        ((A, 0), (A, B), "#c0392b", "前墙（车体系像）"),
        ((0, B), (A, B), "#1f6fb2", "左墙（车体系像）"),
    ):
        a1, a2 = to_base(*p1), to_base(*p2)
        ax.plot([a1[0], a2[0]], [a1[1], a2[1]], color=color, lw=2.2, label=label)

    for r in rows:
        hx, hy = float(r["hit_x_m"]), float(r["hit_y_m"])
        ax.plot([TX, hx], [TY, hy], ls="--", lw=1.0, color="#7f8c8d", alpha=0.9)
        ax.plot(hx, hy, "o", color="#27ae60", ms=8, zorder=5)
        bid = int(r["beam_id"])
        off, ha = (8, 6), "left"
        if bid == 0:
            off, ha = (6, -20), "left"
        elif bid == 2:
            off, ha = (-10, 12), "right"
        ax.annotate(f"束{bid}\n({hx:.3f},{hy:.3f})", (hx, hy), ha=ha,
                    textcoords="offset points", xytext=off, fontsize=8.5)

    ax.plot(TX, TY, "o", color="black", ms=9, zorder=6, label=f"雷达原点 ({TX:.2f}, {TY:.2f})")
    ax.plot(0, 0, "s", color="#e67e22", ms=8, zorder=6, label="base_link 原点")
    ax.annotate("", xy=(0.75, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="#e67e22", lw=1.4))
    ax.text(0.58, -0.14, "+x_base", color="#e67e22", fontsize=9)
    ax.annotate("", xy=(0, 0.75), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="#e67e22", lw=1.4))
    ax.text(0.04, 0.72, "+y_base", color="#e67e22", fontsize=9)

    ax.set_xlim(-0.9, A + 1.2)
    ax.set_ylim(-0.8, B + 1.3)
    ax.set_aspect("equal")
    ax.grid(alpha=0.25, ls="--")
    ax.set_xlabel("x_base / m")
    ax.set_ylabel("y_base / m")
    ax.set_title(f"车体坐标系下的射线（安装平移 {TX:.2f},{TY:.2f} m，偏航 {YAW_DEG:+.1f}°）")
    ax.legend(loc="lower right", fontsize=8.5, framealpha=0.95)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG_DIR, "03_车体系射线图.png"), dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    draw_dimension()
    rows = read_points(os.path.join(DATA_DIR, "points_base.csv"))
    draw_base(rows)
    print("已生成：01_墙面俯视尺寸图.png、03_车体系射线图.png")
