#!/usr/bin/env python3
"""
Modelos y Simulación — TP1, TP2 y TP3
Simulador de calentamiento de fluidos con pérdidas térmicas.
"""

import math
import numpy as np
import matplotlib.pyplot as plt


# ─────────────────────────────────────────────────────────────
# TABLAS DE DATOS
# ─────────────────────────────────────────────────────────────

MATERIALES = [
    # (nombre,                          CCT [W/m·K],  calidad)
    ("Poliuretano expandido (PUR)",     0.025,  "Excelente aislante"),
    ("Telgopor / Poliestireno exp.",    0.040,  "Excelente aislante"),
    ("Fibra de vidrio",                 0.038,  "Excelente aislante"),
    ("Lana de vidrio",                  0.040,  "Excelente aislante"),
    ("Corcho natural",                  0.045,  "Muy buen aislante"),
    ("Madera de pino",                  0.120,  "Buen aislante"),
    ("Plástico / PVC",                  0.190,  "Aislante regular"),
    ("Vidrio",                          1.000,  "Mal aislante"),
    ("Acero inoxidable",               16.000,  "Muy mal aislante"),
]

FLUIDOS = [
    # (nombre,           densidad [kg/m³],  cp [J/kg·K])
    ("Agua",              1000.0,  4186.0),
    ("Aceite vegetal",     880.0,  1900.0),
    ("Miel",              1400.0,  2500.0),
    ("Alcohol etílico",    789.0,  2440.0),
]


# ─────────────────────────────────────────────────────────────
# UTILIDADES DE ENTRADA
# ─────────────────────────────────────────────────────────────

def pedir_float(prompt, default):
    while True:
        raw = input(f"{prompt} [{default}]: ").strip()
        if raw == "":
            return float(default)
        try:
            return float(raw)
        except ValueError:
            print("  ⚠  Valor inválido. Ingrese un número.")


def pedir_str(prompt, default):
    raw = input(f"{prompt} [{default}]: ").strip()
    return raw if raw else str(default)


def pedir_opcion(prompt, opciones, default):
    while True:
        raw = input(f"{prompt} [{default}]: ").strip().lower()
        if raw == "":
            return default
        if raw in opciones:
            return raw
        print(f"  ⚠  Opciones: {', '.join(opciones)}")


def elegir_material():
    """Muestra el menú de materiales y retorna (nombre, CCT)."""
    print()
    ancho = 36
    print(f"  {'N°':>3}  {'Material':<{ancho}}  {'CCT [W/m·K]':>12}  Aislación")
    print("  " + "─" * (ancho + 28))
    for i, (nombre, cct, calidad) in enumerate(MATERIALES, 1):
        print(f"  {i:>3}  {nombre:<{ancho}}  {cct:>12.3f}  {calidad}")
    print(f"    0  {'Otro (ingresar CCT manualmente)':<{ancho}}")
    print("  " + "─" * (ancho + 28))

    while True:
        raw = input("  Seleccione número de material [2 - Telgopor]: ").strip()
        n = 2 if raw == "" else (int(raw) if raw.lstrip("-").isdigit() else -1)
        if 1 <= n <= len(MATERIALES):
            nombre, cct, _ = MATERIALES[n - 1]
            print(f"  → {nombre}  (CCT = {cct} W/m·K)")
            return nombre, cct
        elif n == 0:
            nombre = pedir_str("  Nombre del material", "Otro")
            cct    = pedir_float("  CCT (W/m·K)", 0.04)
            return nombre, cct
        print(f"  ⚠  Ingrese un número entre 0 y {len(MATERIALES)}.")


def elegir_fluido():
    """Muestra el menú de fluidos y retorna (nombre, densidad, cp)."""
    print()
    print(f"  {'N°':>3}  {'Fluido':<20}  {'Densidad [kg/m³]':>18}  {'Cp [J/kg·K]':>12}")
    print("  " + "─" * 60)
    for i, (nombre, dens, cp) in enumerate(FLUIDOS, 1):
        print(f"  {i:>3}  {nombre:<20}  {dens:>18.1f}  {cp:>12.1f}")
    print("  " + "─" * 60)

    while True:
        raw = input("  Seleccione número de fluido [1 - Agua]: ").strip()
        n = 1 if raw == "" else (int(raw) if raw.lstrip("-").isdigit() else -1)
        if 1 <= n <= len(FLUIDOS):
            nombre, dens, cp = FLUIDOS[n - 1]
            print(f"  → {nombre}  (ρ = {dens} kg/m³, Cp = {cp} J/kg·K)")
            return nombre, dens, cp
        print(f"  ⚠  Ingrese un número entre 1 y {len(FLUIDOS)}.")


# ─────────────────────────────────────────────────────────────
# INGRESO DE PARÁMETROS
# ─────────────────────────────────────────────────────────────

def ingresar_parametros():
    print("\n" + "=" * 64)
    print("  INGRESO DE PARÁMETROS")
    print("=" * 64)
    p = {}

    print("\n  ── Fluido ──────────────────────────────────────────────")
    print("  Fluido a calentar:")
    p["fluido"], p["densidad"], p["cp"] = elegir_fluido()
    p["volumen_l"]  = pedir_float("\n  Volumen del recipiente (litros)", 1.0)
    p["T_inicial"]  = pedir_float("  Temperatura inicial del fluido (°C)", 20.0)
    p["T_objetivo"] = pedir_float("  Temperatura objetivo (°C)", 90.0)
    p["T_ambiente"] = pedir_float("  Temperatura ambiente (°C)", 20.0)
    p["proposito"]  = pedir_str("  Propósito del calentador", "calentar agua para mate")

    print("\n  ── Recipiente ──────────────────────────────────────────")
    p["forma"] = pedir_opcion(
        "  Forma (cubico / cilindrico / esferico)",
        ["cubico", "cilindrico", "esferico"], "cubico"
    )
    if p["forma"] == "cilindrico":
        p["radio"] = pedir_float("  Radio del cilindro (metros)", 0.05)

    print("\n  Material aislante de las paredes:")
    p["material"], p["CCT"] = elegir_material()
    p["espesor"] = pedir_float("\n  Espesor de las paredes (metros)", 0.003)

    print("\n  ── Resistencia eléctrica ───────────────────────────────")
    p["tension"]   = pedir_float("  Tensión de alimentación (Volts)", 12.0)
    p["t_deseado"] = pedir_float("  Tiempo deseado para alcanzar temperatura (segundos)", 300.0)

    print("\n  ── Simulación ──────────────────────────────────────────")
    p["dt"] = pedir_float("  Tiempo por tick Δt (segundos)", 1.0)

    return p


# ─────────────────────────────────────────────────────────────
# GEOMETRÍA
# ─────────────────────────────────────────────────────────────

def calcular_geometria(p):
    vol_m3 = p["volumen_l"] / 1000.0
    geo = {"vol_m3": vol_m3}

    if p["forma"] == "cubico":
        lado = vol_m3 ** (1.0 / 3.0)
        sup  = 6.0 * lado ** 2
        geo.update({
            "lado":       lado,
            "superficie": sup,
            "desc":       f"Cubo — lado = {lado*100:.3f} cm ({lado:.5f} m)",
            "desglose":   (f"6 caras de {lado*100:.3f} × {lado*100:.3f} cm  "
                           f"= {sup*10000:.4f} cm²  ({sup:.6f} m²)"),
        })
    elif p["forma"] == "cilindrico":
        r = p["radio"]
        h = vol_m3 / (math.pi * r ** 2)
        S_bases = 2.0 * math.pi * r ** 2
        S_lat   = 2.0 * math.pi * r * h
        sup     = S_bases + S_lat
        geo.update({
            "radio":      r,
            "altura":     h,
            "superficie": sup,
            "desc":       (f"Cilindro — radio = {r*100:.3f} cm, "
                           f"altura = {h*100:.3f} cm ({h:.5f} m)"),
            "desglose":   (f"2 bases (∅{r*200:.3f} cm): {S_bases*10000:.4f} cm²  +  "
                           f"lateral: {S_lat*10000:.4f} cm²  "
                           f"= {sup*10000:.4f} cm²  ({sup:.6f} m²)"),
        })
    else:  # esferico
        r   = (3.0 * vol_m3 / (4.0 * math.pi)) ** (1.0 / 3.0)
        sup = 4.0 * math.pi * r ** 2
        geo.update({
            "radio":      r,
            "superficie": sup,
            "desc":       f"Esfera — radio = {r*100:.3f} cm ({r:.5f} m)",
            "desglose":   (f"4π × ({r*100:.3f} cm)²  "
                           f"= {sup*10000:.4f} cm²  ({sup:.6f} m²)"),
        })

    return geo


# ─────────────────────────────────────────────────────────────
# RESUMEN
# ─────────────────────────────────────────────────────────────

def mostrar_resumen(p, geo):
    print("\n" + "=" * 64)
    print("  RESUMEN DE PARÁMETROS")
    print("=" * 64)
    masa = geo["vol_m3"] * p["densidad"]
    print(f"  Fluido               : {p['fluido']}  (ρ={p['densidad']} kg/m³, Cp={p['cp']} J/kg·K)")
    print(f"  Propósito            : {p['proposito']}")
    print(f"  Volumen              : {p['volumen_l']} L  →  {geo['vol_m3']*1e6:.1f} cm³")
    print(f"  Masa del fluido      : {masa:.5f} kg  ({masa*1000:.2f} g)")
    print(f"  T inicial / objetivo : {p['T_inicial']} °C  →  {p['T_objetivo']} °C  (ΔT = {p['T_objetivo']-p['T_inicial']:.1f} °C)")
    print(f"  Temperatura ambiente : {p['T_ambiente']} °C")
    print(f"  Recipiente           : {geo['desc']}")
    print(f"  Superficie           : {geo['desglose']}")
    print(f"  Material aislante    : {p['material']}")
    print(f"  CCT                  : {p['CCT']} W/m·K")
    print(f"  Espesor              : {p['espesor']*1000:.2f} mm  ({p['espesor']} m)")
    print(f"  Tensión              : {p['tension']} V")
    print(f"  Tiempo deseado       : {p['t_deseado']:.0f} s  ({p['t_deseado']/60:.2f} min)")
    print(f"  Δt por tick          : {p['dt']} s")


# ─────────────────────────────────────────────────────────────
# TP 1 — PARÁMETROS DE DISEÑO
# ─────────────────────────────────────────────────────────────

def tp1_diseno(p, geo):
    """
    TP1: calcula la potencia y resistencia necesarias para alcanzar
    la temperatura objetivo en el tiempo deseado (sin pérdidas).
    Calcula también el ΔT en el primer segundo.
    """
    print("\n" + "=" * 64)
    print("  TP1 — PARÁMETROS DE DISEÑO")
    print("=" * 64)

    masa  = geo["vol_m3"] * p["densidad"]
    cp    = p["cp"]
    dT    = p["T_objetivo"] - p["T_inicial"]
    t_des = p["t_deseado"]
    V     = p["tension"]
    Q     = masa * cp * dT          # Joules necesarios
    P     = Q / t_des               # Watts
    R     = V ** 2 / P              # Ohms
    dT_1s = P * 1.0 / (masa * cp)  # °C en el primer segundo

    print(f"\n  Datos del diseño:")
    print(f"    Fluido            : {p['fluido']}")
    print(f"    Masa              : {masa:.5f} kg  ({masa*1000:.2f} g)")
    print(f"    Cp                : {cp:.1f} J/kg·K")
    print(f"    ΔT necesario      : {dT:.1f} °C  ({p['T_inicial']}°C → {p['T_objetivo']}°C)")
    print(f"    Tiempo deseado    : {t_des:.0f} s  ({t_des/60:.2f} min)")
    print(f"    Tensión           : {V} V")
    print()
    print(f"  Calor total a entregar al fluido:")
    print(f"    Q = masa × Cp × ΔT")
    print(f"    Q = {masa:.5f} × {cp:.1f} × {dT:.1f}")
    print(f"    Q = {Q:.4f} J  ({Q/1000:.4f} kJ)")
    print()
    print(f"  Potencia de la resistencia necesaria (sin pérdidas):")
    print(f"    P = Q / t_deseado = {Q:.4f} / {t_des:.0f}")
    print(f"    P = {P:.4f} W")
    print()
    print(f"  Resistencia eléctrica a usar:")
    print(f"    R = V² / P = {V}² / {P:.4f} = {V**2:.0f} / {P:.4f}")
    print(f"    R = {R:.4f} Ω  ≈  {R:.2f} Ω")
    print()
    print(f"  ΔT en el primer segundo de funcionamiento (sin pérdidas):")
    print(f"    ΔT = P × Δt / (masa × Cp)")
    print(f"    ΔT = {P:.4f} × 1 / ({masa:.5f} × {cp:.1f})")
    print(f"    ΔT = {dT_1s:.7f} °C")

    p["potencia_W"]  = P
    p["resistencia"] = R
    return P, R


# ─────────────────────────────────────────────────────────────
# TP 2 — PÉRDIDA DE CALOR
# ─────────────────────────────────────────────────────────────

def tp2_perdida_calor(p, geo):
    """
    TP2: calcula la pérdida de calor del recipiente en W/K.
    Fórmula: K [W/K] = CCT × Superficie_total / Espesor
    Retorna (K, T_eq).
    """
    print("\n" + "=" * 64)
    print("  TP2 — CÁLCULO DE PÉRDIDA DE CALOR")
    print("=" * 64)

    CCT = p["CCT"]
    esp = p["espesor"]
    sup = geo["superficie"]
    K   = CCT * sup / esp

    P     = p["potencia_W"]
    T_amb = p["T_ambiente"]
    T_eq  = T_amb + P / K

    print(f"\n  Material aislante    : {p['material']}")
    print(f"  CCT                  : {CCT} W/m·K")
    print(f"  Espesor de pared     : {esp*1000:.2f} mm  ({esp} m)")
    print()
    print(f"  Recipiente           : {geo['desc']}")
    print(f"  Desglose superficie  : {geo['desglose']}")
    print()
    print(f"  Fórmula:")
    print(f"    K [W/K] = CCT × Superficie / Espesor")
    print(f"    K = {CCT} × {sup:.6f} / {esp}")
    print()
    print(f"  ► Pérdida de calor   : K = {K:.5f} W/K")
    print(f"    Interpretación: por cada 1°C de diferencia entre el fluido")
    print(f"    y el ambiente, se pierden {K:.5f} W a través de las paredes.")
    print()
    print(f"  Temperatura de equilibrio (cuando P_entrada = P_perdida):")
    print(f"    P = K × (T_eq − T_amb)")
    print(f"    T_eq = T_amb + P/K = {T_amb} + {P:.4f}/{K:.5f}")
    print(f"    T_eq = {T_eq:.2f} °C")
    print()

    puede = T_eq > p["T_objetivo"]
    if not puede:
        print(f"  *** ADVERTENCIA ***")
        print(f"  T_eq ({T_eq:.2f}°C) ≤ T_objetivo ({p['T_objetivo']}°C).")
        print(f"  Con {P:.2f} W y K = {K:.5f} W/K, el fluido NUNCA")
        print(f"  alcanzará {p['T_objetivo']}°C con estas pérdidas.")
    else:
        margen = T_eq - p["T_objetivo"]
        print(f"  ✔  El sistema puede alcanzar el objetivo ({p['T_objetivo']}°C).")
        print(f"     T_eq = {T_eq:.2f}°C  →  margen sobre el objetivo: {margen:.2f}°C")

    # Caso de referencia del docente
    print("\n" + "─" * 64)
    print("  CASO DE REFERENCIA (enunciado del docente)")
    print("─" * 64)
    CCT_r, vol_r, esp_r = 0.04, 0.001, 0.001
    lado_r = vol_r ** (1.0 / 3.0)
    sup_r  = 6.0 * lado_r ** 2
    K_r    = CCT_r * sup_r / esp_r
    K_r5   = CCT_r * 5.0 * lado_r ** 2 / esp_r
    print(f"  Material  : Telgopor  (CCT = {CCT_r} W/m·K)")
    print(f"  Volumen   : 1 L cúbico  →  lado = {lado_r*100:.4f} cm = {lado_r:.6f} m")
    print(f"  Superficie: 6 × ({lado_r*100:.4f} cm)²")
    print(f"            = 6 × {(lado_r*100)**2:.4f} cm²  =  {sup_r*10000:.4f} cm²  ({sup_r:.6f} m²)")
    print(f"  Espesor   : {esp_r*1000:.0f} mm")
    print()
    print(f"  K = {CCT_r} × {sup_r:.6f} / {esp_r} = {K_r:.4f} W/K  (6 caras)")
    print(f"  K = {CCT_r} × {5*lado_r**2:.6f} / {esp_r} = {K_r5:.4f} W/K  (5 caras, sin base)")
    print(f"  ► Valor del enunciado: ~2.1 W/K")
    print(f"  Nota: la fórmula con 6 caras da {K_r:.2f} W/K; con 5 caras da {K_r5:.2f} W/K.")

    return K, T_eq


# ─────────────────────────────────────────────────────────────
# TP 3 — SIMULACIÓN Y GRÁFICO
# ─────────────────────────────────────────────────────────────

def tp3_simulacion(p, geo, K, T_eq):
    """
    TP3: simula el calentamiento con y sin pérdidas hasta el tiempo
    deseado y grafica ambas curvas.

    Usa las soluciones analíticas exactas de la EDO de calor:
      Sin pérdidas : T(t) = T_ini + (P / masa·cp) · t             (lineal)
      Con pérdidas : T(t) = T_eq + (T_ini − T_eq) · e^(−t/τ)     (exponencial)
    donde τ = masa·cp / K  es la constante de tiempo térmica.
    Esto equivale a usar el método de Euler con Δt → 0.
    """
    print("\n" + "=" * 64)
    print("  TP3 — SIMULACIÓN DE TEMPERATURA")
    print("=" * 64)

    masa  = geo["vol_m3"] * p["densidad"]
    cp    = p["cp"]
    T_ini = p["T_inicial"]
    T_obj = p["T_objetivo"]
    T_amb = p["T_ambiente"]
    P     = p["potencia_W"]
    dt    = p["dt"]
    t_des = p["t_deseado"]
    tau   = masa * cp / K        # constante de tiempo [s]
    puede = T_eq > T_obj

    print(f"\n  Masa              : {masa:.5f} kg  ({masa*1000:.2f} g)")
    print(f"  Cp del fluido     : {cp:.1f} J/kg·K")
    print(f"  Potencia (P)      : {P:.4f} W")
    print(f"  Pérdida (K)       : {K:.5f} W/K")
    print(f"  T de equilibrio   : {T_eq:.2f} °C")
    print(f"  Constante de tiempo: τ = masa·Cp / K = {masa:.5f}·{cp:.1f} / {K:.5f} = {tau:.2f} s")
    print()
    print(f"  ΔT por tick (sin pérdidas):")
    print(f"    ΔT = P·Δt / (masa·Cp) = {P:.4f}·{dt} / ({masa:.5f}·{cp:.1f}) = {P*dt/(masa*cp):.7f} °C/tick")

    # Array de tiempo: al menos 2000 puntos para curvas suaves
    n_pts = max(int(t_des / dt) + 1, 2000)
    t_arr = np.linspace(0.0, t_des, n_pts)

    # Soluciones analíticas exactas
    T_sin = T_ini + (P / (masa * cp)) * t_arr
    T_con = T_eq + (T_ini - T_eq) * np.exp(-t_arr / tau)

    # Tiempos exactos para alcanzar T_obj
    if P > 0:
        t_llega_sin = (T_obj - T_ini) * masa * cp / P
    else:
        t_llega_sin = float("inf")

    if puede:
        arg = (T_obj - T_eq) / (T_ini - T_eq)
        t_llega_con = -tau * math.log(arg) if 0 < arg < 1 else float("inf")
    else:
        t_llega_con = float("inf")

    # ── Resultados numéricos ──────────────────────────────────
    print(f"\n  Simulación de 0 a {t_des:.0f} s (tick = {dt} s)")
    sep = "─" * 56

    print(f"\n  {sep}")
    print(f"  SIN PÉRDIDAS — calentamiento ideal (lineal)")
    print(f"  {sep}")
    print(f"    Temperatura en t = {t_des:.0f} s  :  {T_sin[-1]:.4f} °C")
    if t_llega_sin <= t_des:
        print(f"    ✔  Alcanza {T_obj}°C en  {t_llega_sin:.2f} s  ({t_llega_sin/60:.3f} min)")
    else:
        print(f"    ✗  No llega a {T_obj}°C en {t_des:.0f} s  (faltan {T_obj - T_sin[-1]:.4f}°C)")
        print(f"       Tiempo necesario: {t_llega_sin:.2f} s  ({t_llega_sin/60:.3f} min)")

    print(f"\n  {sep}")
    print(f"  CON PÉRDIDAS — calentamiento real (exponencial)")
    print(f"  {sep}")
    print(f"    Temperatura en t = {t_des:.0f} s  :  {T_con[-1]:.4f} °C")
    if t_llega_con <= t_des:
        extra = t_llega_con - t_llega_sin
        print(f"    ✔  Alcanza {T_obj}°C en  {t_llega_con:.2f} s  ({t_llega_con/60:.3f} min)")
        print(f"       Demora {extra:.2f} s más que sin pérdidas  ({extra/60:.3f} min extra)")
    elif puede:
        print(f"    ✗  No llega a {T_obj}°C en {t_des:.0f} s  (faltan {T_obj - T_con[-1]:.4f}°C)")
        print(f"       Tiempo teórico necesario: {t_llega_con:.2f} s  ({t_llega_con/60:.3f} min)")
    else:
        print(f"    ✗  NUNCA alcanza {T_obj}°C")
        print(f"       Temperatura de equilibrio: {T_eq:.4f}°C  (techo de la curva)")

    # Pérdidas en puntos clave
    print(f"\n  {sep}")
    print(f"  PÉRDIDAS DE CALOR EN DISTINTOS MOMENTOS")
    print(f"  {sep}")
    print(f"  {'Temperatura':>13}  {'ΔT con amb.':>12}  {'Pérdida (W)':>12}  {'P neta (W)':>11}")
    for T_ref in [T_ini, (T_ini + T_obj) / 2, T_obj, T_eq]:
        dT_amb = T_ref - T_amb
        perd   = K * dT_amb
        pneta  = P - perd
        nota   = "  ← equilibrio" if abs(T_ref - T_eq) < 0.01 else ""
        print(f"  {T_ref:>10.2f} °C  {dT_amb:>10.2f} K  {perd:>12.4f}  {pneta:>11.4f}{nota}")

    # Descripción del gráfico
    print(f"\n  {sep}")
    print(f"  QUÉ MUESTRA EL GRÁFICO")
    print(f"  {sep}")
    print(f"  • Curva azul   — Sin pérdidas (ideal):")
    print(f"    La resistencia entrega {P:.2f} W al fluido en forma constante.")
    print(f"    La temperatura sube LINEALMENTE: {P*dt/(masa*cp):.6f}°C por cada tick de {dt}s.")
    print(f"  • Curva naranja — Con pérdidas (real):")
    print(f"    Potencia efectiva = P − K·(T_fluido − T_amb).")
    print(f"    Mientras más caliente está el fluido, más calor se escapa por")
    print(f"    las paredes. La curva se 'dobla' y se acerca asintóticamente")
    print(f"    a la temperatura de equilibrio T_eq = {T_eq:.2f}°C.")
    print(f"  • Línea roja punteada — Temperatura objetivo ({T_obj}°C).")
    print(f"  • Línea gris punteada — Temperatura ambiente ({T_amb}°C).")
    if not puede:
        print(f"  • Línea verde punteada — T de equilibrio ({T_eq:.2f}°C): el fluido")
        print(f"    nunca supera este valor con las pérdidas actuales.")
    print(f"  • Eje X: tiempo en {'minutos' if t_des > 300 else 'segundos'} (de 0 a {t_des:.0f} s).")
    print(f"  • Los puntos marcados indican el instante en que se alcanza T_obj.")

    _graficar(t_arr, T_sin, T_con, T_obj, T_eq, T_ini, T_amb,
              puede, t_llega_sin, t_llega_con, t_des, p, geo, K, tau, masa)


def _graficar(t_arr, T_sin, T_con, T_obj, T_eq, T_ini, T_amb,
              puede, t_llega_sin, t_llega_con, t_des, p, geo, K, tau, masa):
    """Dibuja el gráfico de temperatura vs. tiempo."""
    usar_min = t_des > 300
    escala   = 60.0 if usar_min else 1.0
    unidad   = "min" if usar_min else "s"
    xlabel   = f"Tiempo ({unidad})"
    x = t_arr / escala

    fig, ax = plt.subplots(figsize=(13, 7))

    # Curvas principales
    ax.plot(x, T_sin, label="Sin pérdidas  (ideal — lineal)",
            color="steelblue", linewidth=2.5, zorder=3)
    ax.plot(x, T_con, label="Con pérdidas  (real — exponencial)",
            color="darkorange", linewidth=2.5, zorder=3)

    # Líneas horizontales de referencia
    ax.axhline(y=T_obj, color="crimson", linestyle="--", linewidth=1.8,
               label=f"Temperatura objetivo  {T_obj}°C", zorder=2)
    ax.axhline(y=T_amb, color="gray", linestyle=":", linewidth=1.2,
               label=f"Temperatura ambiente  {T_amb}°C", zorder=2)
    if not puede:
        ax.axhline(y=T_eq, color="olivedrab", linestyle="-.", linewidth=1.6,
                   label=f"T de equilibrio  {T_eq:.2f}°C  (techo con pérdidas)", zorder=2)

    # Marcar los instantes en que se alcanza T_obj
    x_end = x[-1]
    for t_obj_curva, color, dy in [(t_llega_sin, "steelblue", +4),
                                    (t_llega_con,  "darkorange", -7)]:
        if t_obj_curva <= t_des:
            xm  = t_obj_curva / escala
            lbl = f"{t_obj_curva/escala:.1f} {unidad}"
            ax.plot(xm, T_obj, "o", color=color, markersize=8, zorder=5)
            ax.annotate(
                lbl,
                xy=(xm, T_obj),
                xytext=(xm + x_end * 0.02, T_obj + dy),
                fontsize=9, color=color,
                arrowprops=dict(arrowstyle="-", color=color, lw=0.8),
            )

    # Margen visual
    all_T = np.concatenate([T_sin, T_con, [T_obj, T_amb]])
    T_min_plot = min(all_T) - 5
    T_max_plot = max(all_T) + 10
    ax.set_ylim(T_min_plot, T_max_plot)

    # Título y etiquetas
    titulo = f"TP3 — Calentamiento de {p['fluido']}  ({p['proposito']})"
    ax.set_title(titulo, fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel(xlabel, fontsize=12)
    ax.set_ylabel("Temperatura (°C)", fontsize=12)
    ax.legend(fontsize=10, loc="lower right")
    ax.grid(True, linestyle="--", alpha=0.4)

    # Cuadro de datos en el gráfico
    cp = p["cp"]
    dT_tick = p["potencia_W"] * p["dt"] / (masa * cp)
    info = (
        f"Fluido:    {p['fluido']}  —  {p['volumen_l']} L\n"
        f"Recipiente: {geo['desc']}\n"
        f"Material:  {p['material']}\n"
        f"CCT = {p['CCT']} W/m·K  |  e = {p['espesor']*1000:.1f} mm\n"
        f"K = {K:.5f} W/K  |  τ = {tau:.1f} s\n"
        f"V = {p['tension']} V  |  R = {p['resistencia']:.3f} Ω\n"
        f"P = {p['potencia_W']:.4f} W  |  ΔT/tick = {dT_tick:.6f}°C"
    )
    ax.text(0.015, 0.97, info, transform=ax.transAxes,
            fontsize=8.5, va="top", ha="left", family="monospace",
            bbox=dict(boxstyle="round,pad=0.5", facecolor="lightyellow", alpha=0.88))

    plt.tight_layout()
    plt.show()


# ─────────────────────────────────────────────────────────────
# PROGRAMA PRINCIPAL
# ─────────────────────────────────────────────────────────────

def main():
    print("\n" + "=" * 64)
    print("  SIMULADOR DE CALENTAMIENTO DE FLUIDOS")
    print("  Modelos y Simulación — TP1, TP2 y TP3")
    print("=" * 64)

    while True:
        p   = ingresar_parametros()
        geo = calcular_geometria(p)

        mostrar_resumen(p, geo)

        conf = pedir_str("\n¿Confirma los parámetros y desea correr la simulación? (s/n)", "s")
        if conf.lower() not in ("s", "si", "sí", "y", "yes"):
            print("  Simulación cancelada.")
        else:
            tp1_diseno(p, geo)
            K, T_eq = tp2_perdida_calor(p, geo)
            tp3_simulacion(p, geo, K, T_eq)

        otra = pedir_str("\n¿Desea simular con otros parámetros? (s/n)", "n")
        if otra.lower() not in ("s", "si", "sí", "y", "yes"):
            print("\n  Fin del programa. ¡Hasta luego!\n")
            break


if __name__ == "__main__":
    main()
