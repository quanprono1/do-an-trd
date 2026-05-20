import streamlit as st
import math

# ==========================================
# CẤU HÌNH TRANG WEB
# ==========================================
st.set_page_config(page_title="Термогазодинамический расчет ТРД", layout="wide")

# ==========================================
# KHỐI 1: GIAO DIỆN THANH TRƯỢT (INPUTS)
# ==========================================
st.sidebar.header("Исходные данные")

st.sidebar.subheader("Параметры полета")
M_p = st.sidebar.number_input("Число Маха (M_п)", 0.0, 5.0, 1.5, 0.1)
H = st.sidebar.slider("Высота H (м)", 0, 20000, 11000, 500)

st.sidebar.subheader("Параметры цикла")
pi_k = st.sidebar.slider("Степень повышения давления (π_k*)", 10.0, 40.0, 15.0, 0.5)
T_g = st.sidebar.slider("Температура газа (T_г*) [K]", 1000, 2000, 1400, 50)

st.sidebar.subheader("КПД и Коэффициенты")
eta_k = st.sidebar.number_input("КПД компрессора (η_k)", 0.5, 1.0, 0.85, 0.01)
eta_g = st.sidebar.number_input("КПД камеры сгорания (η_г)", 0.5, 1.0, 0.98, 0.01)
eta_t = st.sidebar.number_input("КПД турбины (η_т*)", 0.5, 1.0, 0.92, 0.01)
eta_m = st.sidebar.number_input("Механический КПД (η_m)", 0.8, 1.0, 0.99, 0.01)
sigma_ks = st.sidebar.number_input("Коэф. давления в КС (σ_кс)", 0.8, 1.0, 0.95, 0.01)
phi_c = st.sidebar.number_input("Коэф. скорости сопла (φ_c)", 0.8, 1.0, 0.98, 0.01)
delta_otb = st.sidebar.number_input("Отбор воздуха (δ_отб)", 0.0, 0.2, 0.02, 0.01)

# Hằng số nhiệt động
c_p_air = 1005
c_p_gas = 1165
Hu = 42900000

# ==========================================
# KHỐI 2: ĐỘNG CƠ TÍNH TOÁN TOÁN HỌC
# ==========================================
# --- Bước 1-6: Khí quyển & Đầu vào ---
if H <= 11000:
    T_H = 288.15 - 0.0065 * H
    P_H = 101325 * math.pow(1 - 0.0065 * H / 288.15, 5.25588)
else:
    T_H = 216.65
    P_H = 22632 * math.exp(-0.00015766 * (H - 11000))

a_H = math.sqrt(1.4 * 287 * T_H)
V_p = M_p * a_H
sigma_bx = 0.97 if M_p <= 1 else 0.97 - 0.1 * math.pow(M_p - 1, 1.5)
lambda_p = math.sqrt((1.2 * M_p**2) / (1 + 0.2 * M_p**2))
tau_p = 1 - (lambda_p**2) / 6
pi_p = math.pow(tau_p, 3.5)

# --- Bước 7-8: Máy nén (Компрессор) ---
P_B = P_H * sigma_bx / pi_p
T_B = T_H / tau_p
P_K = P_B * pi_k
T_K = T_B * (1 + (math.pow(pi_k, 0.286) - 1) / eta_k)

# --- Bước 9-12: Buồng đốt & Tuốc bin (КС и Турбина) ---
P_g = P_K * sigma_ks
# Tính q_T (Nhiên liệu tương đối)
q_t = (c_p_gas * T_g - c_p_air * T_K) / (Hu * eta_g - c_p_gas * T_g + c_p_air * T_H)

# Tính chức năng X_T và thông số sau tuốc bin
X_t = (c_p_air * (T_K - T_B)) / (c_p_gas * T_g * eta_t * (1 + q_t) * (1 - delta_otb) * eta_m)
pi_t = math.pow((1 - X_t), -4.03)
P_T = P_g / pi_t
T_T = T_g * (1 - X_t * eta_t)

# --- Bước 13-20: Loa phụt & Hiệu suất (Сопло - Theo nhánh ТРД) ---
# Tỷ số áp suất tại loa phụt
pi_lambda_cs = P_H / P_T 

# Hàm ngược tìm lambda_cs (k=1.33 -> (k+1)/(k-1) = 7.06, (k-1)/k = 0.248)
if pi_lambda_cs < 1:
    lambda_cs = math.sqrt(7.0606 * (1 - math.pow(pi_lambda_cs, 0.248)))
else:
    lambda_cs = 0.0 

lambda_c = lambda_cs * phi_c
C_c = 17.9 * lambda_c * math.sqrt(T_T) # Tốc độ dòng khí phụt

# Lực đẩy riêng và Tiêu hao nhiên liệu riêng
P_yd = (1 + q_t * (1 - delta_otb)) * C_c - V_p
if P_yd > 0:
    C_yd = 3600 * (q_t * (1 - delta_otb)) / P_yd
else:
    C_yd = 0.0

# ==========================================
# KHỐI 3: GIAO DIỆN CHÍNH (DASHBOARD)
# ==========================================
st.title("✈️ Термогазодинамический расчет ТРД")
st.markdown("---")

# TẠO 3 THẺ TABS ĐỂ PHÂN LOẠI KẾT QUẢ
tab1, tab2, tab3 = st.tabs(["🌤️ Входные условия", "⚙️ Компрессор и Турбина", "🚀 Характеристики (Сопло)"])

with tab1:
    st.subheader("Параметры стандартной атмосферы и Входного устройства")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Температура (T_н)", f"{T_H:.2f} K")
    c2.metric("Давление (P_н)", f"{P_H:.2f} Pa")
    c3.metric("Скорость полета (V_п)", f"{V_p:.2f} м/с")
    c4.metric("Коэфф. σ_вх", f"{sigma_bx:.4f}")

with tab2:
    st.subheader("Параметры за компрессором (Сечение В-К)")
    c1, c2 = st.columns(2)
    c1.metric("Давление за компрессором (P_k*)", f"{P_K:.2f} Pa")
    c2.metric("Температура за компрессором (T_k*)", f"{T_K:.2f} K")
    
    st.markdown("---")
    st.subheader("Параметры за турбиной (Сечение Г-Т)")
    c3, c4, c5 = st.columns(3)
    c3.metric("Давление за турбиной (P_т*)", f"{P_T:.2f} Pa")
    c4.metric("Температура за турбиной (T_т*)", f"{T_T:.2f} K")
    c5.metric("Расход топлива (q_т)", f"{q_t:.5f}")

with tab3:
    st.subheader("Параметры сопла и Удельные характеристики")
    c1, c2 = st.columns(2)
    c1.metric("Скорость истечения из сопла (C_c)", f"{C_c:.2f} м/с")
    c2.metric("Приведенная скорость (λ_c)", f"{lambda_c:.4f}")
    
    st.markdown("---")
    st.success("Финальные характеристики двигателя (Kết quả cuối cùng)")
    c3, c4 = st.columns(2)
    c3.metric("Удельная тяга (P_уд)", f"{P_yd:.2f} (Н·с)/кг")
    c4.metric("Удельный расход топлива (C_уд)", f"{C_yd:.4f} кг/(Н·ч)")