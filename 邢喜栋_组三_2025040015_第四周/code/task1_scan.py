# -*- coding: utf-8 -*-
"""
任务1：生成并过滤测距
坐标系：以雷达为原点，+x 向前（前墙 x=a），+y 向左（左墙 y=b）。
编号从 0 开始，第 i 束角度 = 首束角 + i * 角间隔。只取射线前方最近交点。
"""
import json
import math
import copy
import os

# 作业目录结构：code\ 放脚本，data\ 放数据，images\ 放图
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

# ========== 1. 自选参数（作业时可改成你自己的数值） ==========
FRAME_ID = "laser_link"      # 参考系名
A = 2.5                      # 前墙距 x=a，单位米
B = 3.0                      # 左墙距 y=b，单位米
ANGLE_MIN_DEG = 0.0          # 首束角（度）
ANGLE_INCREMENT_DEG = 30.0    # 固定角间隔（度）
N_BEAMS = 4                  # 束数
RANGE_MIN_M = 0.2            # 最小有效量程（米）
RANGE_MAX_M = 5.0           # 最大有效量程（米）
EPS = 1e-6                   # 分母接近 0 的阈值（判定平行）


# ========== 2. 几何求交：逐束计算到墙的距离 ==========
def compute_ranges():
    ranges = []
    hit_wall = []            # 记录每束最近交点落在哪面墙，便于核对
    for i in range(N_BEAMS):
        theta_deg = ANGLE_MIN_DEG + i * ANGLE_INCREMENT_DEG
        theta = math.radians(theta_deg)
        c, s = math.cos(theta), math.sin(theta)

        candidates = []      # (墙名, 候选距离)
        # 前墙 x=a：t = a / cosθ，要求 cosθ 为正且远离 0
        if c > EPS:
            candidates.append(("front", A / c))
        # 左墙 y=b：t = b / sinθ，要求 sinθ 为正且远离 0
        if s > EPS:
            candidates.append(("left", B / s))

        if not candidates:
            ranges.append(None)          # 无交点填 null
            hit_wall.append("none")
        else:
            wall, t = min(candidates, key=lambda x: x[1])  # 取最近交点
            ranges.append(round(t, 4))
            hit_wall.append(wall)
    return ranges, hit_wall


# ========== 3. 存入 scan.json（角度用度） ==========
def save_scan(path, ranges):
    scan = {
        "frame_id": FRAME_ID,
        "angle_min_deg": ANGLE_MIN_DEG,
        "angle_increment_deg": ANGLE_INCREMENT_DEG,
        "range_min_m": RANGE_MIN_M,
        "range_max_m": RANGE_MAX_M,
        "ranges_m": ranges,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(scan, f, ensure_ascii=False, indent=2)
    return scan


# ========== 4. 过滤：保留有限且在量程内的值，不重新编号 ==========
def filter_ranges(ranges):
    valid_idx = []
    removed = []
    for i, r in enumerate(ranges):
        if r is None or not math.isfinite(r):
            removed.append({"beam": i, "reason": "缺测/非有限值(null/NaN/inf)", "value": r})
            continue
        if r < RANGE_MIN_M:
            removed.append({"beam": i, "reason": f"小于最小量程 {RANGE_MIN_M} m", "value": r})
            continue
        if r > RANGE_MAX_M:
            removed.append({"beam": i, "reason": f"大于最大量程 {RANGE_MAX_M} m", "value": r})
            continue
        valid_idx.append(i)   # 保留原始束号，不重新编号
    return valid_idx, removed


if __name__ == "__main__":
    # 4.1 生成原始扫描
    ranges, hit_wall = compute_ranges()
    print("束号 | 角度(度) | 落点墙 | 测距(m)")
    for i, (r, w) in enumerate(zip(ranges, hit_wall)):
        deg = ANGLE_MIN_DEG + i * ANGLE_INCREMENT_DEG
        print(f" {i}  |  {deg:5.1f}  |  {w:5s} | {r}")

    save_scan(os.path.join(DATA_DIR, "scan.json"), ranges)

    # 4.2 自制异常副本：注入缺测、低于最小量程、超量程
    bad = copy.deepcopy(ranges)
    bad[1] = 0.1          # 低于最小量程
    bad[2] = None         # 缺测
    bad[3] = 6.5          # 超量程
    save_scan(os.path.join(DATA_DIR, "scan_anomaly.json"), bad)

    # 4.3 过滤异常副本（原始扫描先记一次有效束号，过滤后再记一次）
    raw_valid, _ = filter_ranges(ranges)
    valid_idx, removed = filter_ranges(bad)

    print("\n原始扫描有效束号:", raw_valid)
    print("过滤后有效束号（保留原编号）:", valid_idx)
    print("剔除记录:")
    for rec in removed:
        print(f"  束 {rec['beam']}: {rec['reason']}, value={rec['value']}")

    report = {
        "raw_valid_beams": raw_valid,
        "filtered_valid_beams": valid_idx,
        "removed": removed,
    }
    with open(os.path.join(DATA_DIR, "filter_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
