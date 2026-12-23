# -*- coding: utf-8 -*-
"""
任务 3：雷达坐标系 -> base_link（车体坐标系）变换
------------------------------------------------
输入（任务 2 产物）：
  points.laser.csv  列：beam_id, angle_deg, range_m, x_laser_m, y_laser_m

变换模型（雷达系 laser_link 相对车体系 base_link）：
  安装平移：t = (tx, ty)   雷达原点在车体系中的位置（米）
  偏航角：  yaw           雷达 x 轴相对车体 x 轴的朝向（度，逆时针为正）

  车体坐标 = R(yaw) * P_laser + t
  其中旋转矩阵 R(yaw) = [[ cos yaw, -sin yaw],
                          [ sin yaw,  cos yaw]]

逆变换（校验用）：
  P_laser' = R(-yaw) * (P_base - t)
  先减安装平移，再按负偏航角旋转，与原始雷达点比较，误差 ≤ 0.001 m。

输出：
  points_base.csv  列：beam_id, origin_x_m, origin_y_m, hit_x_m, hit_y_m
    - 起点 origin：雷达原点在车体系中的坐标，即 t 本身
    - 命中点 hit ：激光落点变换到车体系后的坐标
"""
import csv
import math
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
LASER_CSV = os.path.join(DATA_DIR, "points_laser.csv")
BASE_CSV = os.path.join(DATA_DIR, "points_base.csv")

# ========== 1. 自行标注雷达安装参数（base_link 下） ==========
# 雷达安装平移（米）：雷达原点在车体系中的位置
TX_M = 0.35   # 雷达相对车体前方（x 正向）的距离
TY_M = 0.10   # 雷达相对车体中线向左（y 正向）的偏移
# 非零偏航角（度）：雷达朝向相对车体正向偏转，逆时针为正
YAW_DEG = 12.0

TOL_M = 1e-3  # 回代允许误差（米）


def rot_yaw(x, y, yaw_rad):
    """按 yaw 角旋转点。"""
    c, s = math.cos(yaw_rad), math.sin(yaw_rad)
    return c * x - s * y, s * x + c * y


def transform_to_base(x_l, y_l):
    """雷达系 -> 车体系：R(yaw)·P_laser + t。"""
    xr, yr = rot_yaw(x_l, y_l, YAW_RAD)
    return xr + TX_M, yr + TY_M


def inverse_to_laser(x_b, y_b):
    """车体系 -> 雷达系：R(-yaw)·(P_base - t)，即先减平移再按负偏航旋转。"""
    dx, dy = x_b - TX_M, y_b - TY_M
    return rot_yaw(dx, dy, -YAW_RAD)


# ========== 2. 读取任务 2 雷达点表 ==========
def load_laser_points(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append({
                "beam_id": int(r["beam_id"]),
                "x_l": float(r["x_laser_m"]),
                "y_l": float(r["y_laser_m"]),
            })
    return rows


# ========== 3. 变换并写 points_base.csv ==========
def write_base(rows, path):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["beam_id", "origin_x_m", "origin_y_m", "hit_x_m", "hit_y_m"])
        for row in rows:
            # 起点：雷达原点 (0,0) 变换到车体系 = 平移 t
            ox, oy = transform_to_base(0.0, 0.0)
            # 命中点：雷达落点变换到车体系
            hx, hy = transform_to_base(row["x_l"], row["y_l"])
            row["ox"], row["oy"], row["hx"], row["hy"] = ox, oy, hx, hy
            w.writerow([
                row["beam_id"],
                f"{ox:.6f}", f"{oy:.6f}",
                f"{hx:.6f}", f"{hy:.6f}",
            ])


# ========== 4. 校验：束号/行数一致 + 逆变换回代误差 ==========
def verify(rows, tol=TOL_M):
    print("安装平移 tx = %.4f m, ty = %.4f m；偏航角 yaw = %.2f°" % (TX_M, TY_M, YAW_DEG))
    print("束号 | 原始雷达(x,y) | 车体命中(x,y) | 回代雷达(x,y) | 误差(m) | 判定")
    all_ok = True
    for row in rows:
        x_b, y_b = row["hx"], row["hy"]
        x_back, y_back = inverse_to_laser(x_b, y_b)
        err = math.hypot(x_back - row["x_l"], y_back - row["y_l"])
        ok = err <= tol
        all_ok = all_ok and ok
        print(f" {row['beam_id']} | ({row['x_l']:.4f},{row['y_l']:.4f}) | "
              f"({x_b:.4f},{y_b:.4f}) | ({x_back:.4f},{y_back:.4f}) | "
              f"{err:.6f} | {'OK' if ok else 'FAIL'}")
    return all_ok


if __name__ == "__main__":
    YAW_RAD = math.radians(YAW_DEG)

    laser_rows = load_laser_points(LASER_CSV)
    write_base(laser_rows, BASE_CSV)

    ok = verify(laser_rows)
    print(f"\n有效束数：{len(laser_rows)}；CSV 已写入：{BASE_CSV}")
    print(f"全部回代误差 ≤ {TOL_M} m：", ok)
