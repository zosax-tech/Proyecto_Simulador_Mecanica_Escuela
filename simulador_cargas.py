"""
SIMULADOR DE CARGAS ELÉCTRICAS PUNTUALES
Mecánica y Electromagnetismo - Proyecto final

El archivo está dividido en 4 partes:
  PARTE 1: constantes y validación de datos
  PARTE 2: física (ley de Coulomb y superposición)  -> NO usa interfaz
  PARTE 3: dibujo con matplotlib                    -> NO usa botones
  PARTE 4: interfaz gráfica con tkinter             -> botones, listas, etc.


"""

import math
import tkinter as tk
from tkinter import ttk, messagebox

import numpy as np
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk


# =====================================================================
# PARTE 1: CONSTANTES Y VALIDACIÓN
# =====================================================================

K = 8.99e9      # constante de Coulomb en N·m²/C² (la que pide el proyecto)
EPS = 1e-12     # si dos puntos están a menos de esta distancia (m), los
                # consideramos "en la misma posición"

# Factores para convertir lo que escribe el usuario a unidades del SI.
# Por qué: la fórmula de Coulomb con K = 8.99e9 solo funciona con
# coulombs (C) y metros (m). Todo se convierte ANTES de calcular.
UNIDADES_CARGA = {"C": 1.0, "mC": 1e-3, "µC": 1e-6, "nC": 1e-9}
UNIDADES_LONG = {"m": 1.0, "cm": 1e-2, "mm": 1e-3}


def leer_numero(texto, nombre):
    """Convierte un texto a número. Si no es un número válido, lanza ValueError
    con un mensaje claro (la interfaz lo muestra en una ventana de error)."""
    try:
        valor = float(texto.strip())
    except ValueError:
        raise ValueError(f"'{nombre}' debe ser un número (escribiste: '{texto}').")
    # float("nan") e float("inf") sí se pueden convertir, pero no sirven.
    if not math.isfinite(valor):
        raise ValueError(f"'{nombre}' debe ser un número finito.")
    return valor


# =====================================================================
# PARTE 2: FÍSICA
# Una carga se guarda como una tupla (q, x, y) en unidades del SI.
# En 1D siempre y = 0.
# =====================================================================

def fuerza_de_j_sobre_i(ci, cj):
    """Fuerza que la carga j ejerce sobre la carga i (ley de Coulomb).

        |F| = K·|qi·qj| / r²

    La DIRECCIÓN sale del signo de las cargas:
        mismo signo      -> repulsión : F apunta de j hacia i (se alejan)
        signos opuestos  -> atracción : F apunta de i hacia j (se acercan)

    Devuelve (Fx, Fy, r)."""
    qi, xi, yi = ci
    qj, xj, yj = cj
    dx, dy = xi - xj, yi - yj          # vector que va de j hacia i
    r = math.hypot(dx, dy)             # distancia entre las cargas
    magnitud = K * abs(qi * qj) / r**2
    if qi * qj < 0:                    # signos opuestos -> atracción
        magnitud = -magnitud           # invierte el sentido del vector
    # (dx/r, dy/r) es el vector unitario (longitud 1) de j hacia i.
    return magnitud * dx / r, magnitud * dy / r, r


def campo_de_carga(carga, px, py):
    """Campo eléctrico que crea UNA carga en el punto (px, py).

        E = K·q / r²   (con el signo de q)

    Si q > 0 el campo SALE de la carga; si q < 0 el campo ENTRA a ella.
    Usar q con signo hace que esto salga solo, sin ifs."""
    q, x, y = carga
    dx, dy = px - x, py - y            # vector que va de la carga al punto
    r = math.hypot(dx, dy)
    E = K * q / r**2
    return E * dx / r, E * dy / r


def campo_total(px, py, cargas):
    """PRINCIPIO DE SUPERPOSICIÓN: el campo total es la suma vectorial de
    los campos de todas las cargas (se suman componente x con x, y con y)."""
    Ex = Ey = 0.0
    for carga in cargas:
        ex, ey = campo_de_carga(carga, px, py)
        Ex += ex
        Ey += ey
    return Ex, Ey


def texto_vector(nombre, vx, vy, es_2d, unidad, escala):
    """Arma el texto de un vector: componentes y magnitud (2D),
    o valor y sentido (1D). 'escala' sirve para decidir si el resultado es
    "cero" (por ejemplo, cuando dos fuerzas se cancelan, el redondeo de la
    computadora deja un número diminuto, no un 0 exacto)."""
    vx, vy = vx + 0.0, vy + 0.0     # evita que salga "-0.0000" (cero negativo)
    mag = math.hypot(vx, vy)
    if es_2d:
        return (f"{nombre}x = {vx:+.4e} {unidad}   {nombre}y = {vy:+.4e} {unidad}"
                f"   |{nombre}| = {mag:.4e} {unidad}")
    if mag <= 1e-9 * escala:
        sentido = "nulo (se cancela)"
    elif vx > 0:
        sentido = "hacia la DERECHA (+x)"
    else:
        sentido = "hacia la IZQUIERDA (-x)"
    return (f"{nombre}x = {vx:+.4e} {unidad}   |{nombre}| = {mag:.4e} {unidad}"
            f"   -> {sentido}")


def calcular_todo(i, cargas, puntos, es_2d):
    """Hace TODOS los cálculos y arma el texto de resultados.

    i       : índice de la carga sobre la que se calcula la fuerza
    cargas  : lista de (q, x, y)
    puntos  : lista de (x, y) donde se calcula el campo
    Devuelve: (texto, fuerzas, fuerza_neta, campos)"""
    lineas = []
    qi = cargas[i][0]
    lineas.append(f"===== FUERZAS SOBRE q{i+1} (q = {qi:+.3e} C) =====")

    # --- Fuerza individual de cada carga j sobre la carga i ---
    fuerzas = []                       # lista de (j, Fx, Fy)
    Fx_neta = Fy_neta = 0.0
    suma_magnitudes = 0.0
    for j, cj in enumerate(cargas):
        if j == i:
            continue                   # una carga NO se hace fuerza a sí misma
        fx, fy, r = fuerza_de_j_sobre_i(cargas[i], cj)
        tipo = "REPULSIVA" if qi * cj[0] > 0 else "ATRACTIVA"
        lineas.append(f"\nFuerza de q{j+1} sobre q{i+1}  ({tipo})")
        lineas.append(f"  distancia r = {r:.4f} m")
        lineas.append("  " + texto_vector("F", fx, fy, es_2d, "N", 0.0))
        fuerzas.append((j, fx, fy))
        # SUPERPOSICIÓN: la fuerza neta es la suma vectorial.
        Fx_neta += fx
        Fy_neta += fy
        suma_magnitudes += math.hypot(fx, fy)

    # --- Fuerza neta ---
    lineas.append(f"\n--- FUERZA NETA sobre q{i+1} ---")
    lineas.append("  " + texto_vector("F", Fx_neta, Fy_neta, es_2d, "N",
                                      suma_magnitudes))
    if es_2d and math.hypot(Fx_neta, Fy_neta) > 1e-9 * suma_magnitudes:
        # atan2 da el ángulo correcto en los 4 cuadrantes (a diferencia de atan)
        angulo = math.degrees(math.atan2(Fy_neta, Fx_neta)) % 360
        lineas.append(f"  dirección = {angulo:.2f}° medidos desde +x (antihorario)")

    # --- Campo eléctrico en cada punto ---
    campos = []                        # lista de (px, py, Ex, Ey)
    if puntos:
        lineas.append("\n===== CAMPO ELÉCTRICO TOTAL =====")
    for n, (px, py) in enumerate(puntos, start=1):
        Ex, Ey = campo_total(px, py, cargas)
        # suma de los tamaños de cada aporte: sirve de referencia para saber
        # si el campo total es "cero" (aportes que se cancelan)
        ref = sum(math.hypot(*campo_de_carga(c, px, py)) for c in cargas)
        lineas.append(f"\nPunto P{n} = ({px:.3f}, {py:.3f}) m")
        lineas.append("  " + texto_vector("E", Ex, Ey, es_2d, "N/C", ref))
        campos.append((px, py, Ex, Ey))

    return "\n".join(lineas), fuerzas, (Fx_neta, Fy_neta), campos


# =====================================================================
# PARTE 3: DIBUJO (matplotlib)
# =====================================================================

def dibujar(fig, i, cargas, puntos, fuerzas, neta, campos, es_2d, con_lineas):
    """Dibuja todo en la figura 'fig'."""
    fig.clear()                         # borra el dibujo anterior
    ax = fig.add_subplot(111)
    handles = []                        # elementos que saldrán en la leyenda

    # ---- 1. Límites de la gráfica: que quepan todas las cargas y puntos ----
    xs = [c[1] for c in cargas] + [p[0] for p in puntos]
    ys = [c[2] for c in cargas] + [p[1] for p in puntos]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    if span < 1e-9:
        span = 1.0
    medio = span / 2 * 1.5              # mitad del ancho de la ventana + margen
    ax.set_xlim(cx - medio, cx + medio)
    if es_2d:
        ax.set_ylim(cy - medio, cy + medio)
        ax.set_aspect("equal")          # 1 m en x se ve igual que 1 m en y
    else:
        ax.set_ylim(-0.6 * medio, 0.6 * medio)
        ax.axhline(0, color="gray", lw=1)   # el "eje" donde viven las cargas
        ax.set_yticks([])

    # ---- 2. Líneas de campo (solo 2D) ----
    if es_2d and con_lineas:
        n = 60
        gx = np.linspace(cx - medio, cx + medio, n)
        gy = np.linspace(cy - medio, cy + medio, n)
        X, Y = np.meshgrid(gx, gy)      # malla de puntos donde se evalúa E
        Ex = np.zeros_like(X)
        Ey = np.zeros_like(Y)
        for q, x, y in cargas:          # superposición, pero con arreglos de numpy
            dx, dy = X - x, Y - y
            # max(...) evita dividir entre ~0 justo encima de una carga
            r2 = np.maximum(dx**2 + dy**2, (0.03 * span) ** 2)
            Ex += K * q * dx / r2**1.5
            Ey += K * q * dy / r2**1.5
        intensidad = np.log10(np.hypot(Ex, Ey) + 1e-30)  # log: E varía muchísimo
        flujo = ax.streamplot(gx, gy, Ex, Ey, color=intensidad, cmap="viridis",
                              density=1.3, linewidth=1, arrowsize=1)
        fig.colorbar(flujo.lines, ax=ax, fraction=0.046,
                     label="log10 de |E|  (E en N/C)")

    # ---- 3. Cargas: rojo = positiva, azul = negativa ----
    for signo, color, texto in ((1, "red", "Carga positiva (+)"),
                                (-1, "blue", "Carga negativa (−)")):
        grupo = [c for c in cargas if c[0] * signo > 0]
        if grupo:
            h = ax.scatter([c[1] for c in grupo], [c[2] for c in grupo], s=300,
                           color=color, edgecolor="black", zorder=5, label=texto)
            handles.append(h)
    for n, (q, x, y) in enumerate(cargas, start=1):
        ax.text(x, y, "+" if q > 0 else "−", color="white", ha="center",
                va="center", fontweight="bold", zorder=6)
        ax.annotate(f"q{n}={q:+.2e} C", (x, y), textcoords="offset points",
                    xytext=(0, 16), ha="center", fontsize=8, zorder=7,
                    bbox=dict(boxstyle="round", fc="white", alpha=0.8, lw=0))
    # aro dorado alrededor de la carga elegida
    qi, xi, yi = cargas[i]
    handles.append(ax.scatter([xi], [yi], s=600, facecolors="none",
                              edgecolors="gold", linewidths=3, zorder=4,
                              label=f"Carga elegida (q{i+1})"))

    # ---- 4. Flechas de fuerza (naranja = individuales, negro = neta) ----
    # Todas las flechas de fuerza usan la MISMA escala para poder compararlas.
    # La más grande mide 30 % del tamaño de la gráfica.
    mags = [math.hypot(fx, fy) for _, fx, fy in fuerzas] + [math.hypot(*neta)]
    Fmax = max(mags)
    f = 0.3 * span / Fmax if Fmax > 0 else 0.0
    for k, (j, fx, fy) in enumerate(fuerzas):
        # En 1D todas las fuerzas están sobre el mismo eje y se encimarían,
        # así que las subimos un poco, cada una a distinta altura.
        yoff = 0.0 if es_2d else 0.08 * span * (k + 1)
        ax.quiver(xi, yi + yoff, fx * f, fy * f, angles="xy", scale_units="xy",
                  scale=1, color="orange", width=0.006, zorder=8)
        ax.text(xi + fx * f, yi + yoff + fy * f, f"F de q{j+1}", fontsize=8,
                color="darkorange", zorder=9)
    ax.quiver(xi, yi, neta[0] * f, neta[1] * f, angles="xy", scale_units="xy",
              scale=1, color="black", width=0.009, zorder=9)
    ax.text(xi + neta[0] * f, yi + neta[1] * f, "F neta", fontsize=9,
            fontweight="bold", zorder=9)
    handles.append(Line2D([0], [0], color="orange", lw=3, label="Fuerza individual"))
    handles.append(Line2D([0], [0], color="black", lw=4, label="Fuerza neta"))

    # ---- 5. Puntos de campo y vectores E (magenta) ----
    if campos:
        Emax = max(math.hypot(Ex_, Ey_) for _, _, Ex_, Ey_ in campos)
        g = 0.18 * span / Emax if Emax > 0 else 0.0   # escala de las flechas E
        handles.append(ax.scatter([c[0] for c in campos], [c[1] for c in campos],
                                  marker="s", s=60, color="limegreen",
                                  edgecolor="black", zorder=7,
                                  label="Puntos de campo (P)"))
        for n, (px, py, Ex_, Ey_) in enumerate(campos, start=1):
            ax.quiver(px, py, Ex_ * g, Ey_ * g, angles="xy", scale_units="xy",
                      scale=1, color="magenta", width=0.006, zorder=8)
            ax.annotate(f"P{n}", (px, py), textcoords="offset points",
                        xytext=(6, -12), fontsize=8, zorder=9)
        handles.append(Line2D([0], [0], color="magenta", lw=3,
                              label="Campo E (largo relativo)"))

    # ---- 6. Título, ejes y unidades ----
    ax.set_title(f"Cargas, fuerzas y campo eléctrico ({'2D' if es_2d else '1D'})")
    ax.set_xlabel("x (m)")
    if es_2d:
        ax.set_ylabel("y (m)")
    ax.grid(True, alpha=0.3)
    ax.legend(handles=handles, loc="upper right", fontsize=7, framealpha=0.9,
              markerscale=0.5)
    fig.tight_layout()


# =====================================================================
# PARTE 4: INTERFAZ GRÁFICA (tkinter)
# =====================================================================

# Casos de ejemplo: (dimensión, cargas (q[C], x[m], y[m]), índice de la carga
# elegida (0 = q1), puntos de campo (x[m], y[m]))
EJEMPLOS = {
    "caso1": (1, [(2e-6, 0, 0), (-3e-6, 0.5, 0), (1e-6, 1.0, 0)], 1,
              [(0.25, 0), (0.75, 0), (1.5, 0)]),
    "caso2": (2, [(2e-6, 0, 0), (-3e-6, 0.4, 0), (1e-6, 0, 0.3)], 0,
              [(0.2, 0.2), (-0.3, 0.1), (0.5, 0.4)]),
    "caso3": (2, [(1e-6, -0.5, 0), (-1e-6, 0.5, 0)], 0,
              [(0, 0), (0, 0.5), (1.5, 0)]),
}


class App:
    def __init__(self, root):
        self.root = root
        root.title("Simulador de cargas eléctricas - Ley de Coulomb")
        root.geometry("1280x800")

        # Aquí se GUARDAN los datos del usuario (siempre ya convertidos al SI)
        self.cargas = []                 # lista de (q, x, y)
        self.puntos = []                 # lista de (x, y)

        # Variables ligadas a widgets (cambian solas cuando el usuario hace clic)
        self.dim = tk.IntVar(value=2)    # 1 o 2
        self.con_lineas = tk.BooleanVar(value=True)

        self.construir_interfaz()
        self.cambio_dimension()

    # ---------- Construcción de la ventana ----------
    def construir_interfaz(self):
        # Dos columnas: izquierda = controles, derecha = gráfica + resultados
        panel = ttk.Frame(self.root, padding=8)
        panel.grid(row=0, column=0, sticky="ns")
        derecha = ttk.Frame(self.root)
        derecha.grid(row=0, column=1, sticky="nsew")
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)

        # --- Paso 1: dimensión ---
        f1 = ttk.LabelFrame(panel, text="1. Dimensión", padding=5)
        f1.pack(fill="x", pady=2)
        ttk.Radiobutton(f1, text="1D (eje x)", variable=self.dim, value=1,
                        command=self.cambio_dimension).pack(side="left", padx=5)
        ttk.Radiobutton(f1, text="2D (plano x-y)", variable=self.dim, value=2,
                        command=self.cambio_dimension).pack(side="left", padx=5)

        # --- Paso 2: unidades ---
        f2 = ttk.LabelFrame(panel, text="2. Unidades de lo que vas a escribir",
                            padding=5)
        f2.pack(fill="x", pady=2)
        ttk.Label(f2, text="Carga:").pack(side="left")
        self.u_q = ttk.Combobox(f2, values=list(UNIDADES_CARGA), width=4,
                                state="readonly")
        self.u_q.set("µC")
        self.u_q.pack(side="left", padx=4)
        ttk.Label(f2, text="Posición:").pack(side="left")
        self.u_l = ttk.Combobox(f2, values=list(UNIDADES_LONG), width=4,
                                state="readonly")
        self.u_l.set("m")
        self.u_l.pack(side="left", padx=4)

        # --- Paso 3: cargas ---
        f3 = ttk.LabelFrame(panel, text="3. Cargas (valor con signo y posición)",
                            padding=5)
        f3.pack(fill="x", pady=2)
        fila = ttk.Frame(f3)
        fila.pack(fill="x")
        self.e_q = self.campo(fila, "q:")
        self.e_x = self.campo(fila, "x:")
        self.e_y = self.campo(fila, "y:")
        ttk.Button(fila, text="Agregar", command=self.agregar_carga).pack(
            side="left", padx=4)
        self.lista_cargas = tk.Listbox(f3, height=5, width=48, exportselection=False)
        self.lista_cargas.pack(fill="x", pady=3)
        ttk.Button(f3, text="Quitar la seleccionada",
                   command=self.quitar_carga).pack(anchor="e")

        # --- Paso 4: carga para la fuerza ---
        f4 = ttk.LabelFrame(panel, text="4. ¿Sobre qué carga calcular la fuerza?",
                            padding=5)
        f4.pack(fill="x", pady=2)
        self.combo_fuerza = ttk.Combobox(f4, width=8, state="readonly")
        self.combo_fuerza.pack(side="left")

        # --- Paso 5: puntos de campo ---
        f5 = ttk.LabelFrame(panel, text="5. Puntos donde calcular el campo E "
                            "(mínimo 3)", padding=5)
        f5.pack(fill="x", pady=2)
        fila = ttk.Frame(f5)
        fila.pack(fill="x")
        self.p_x = self.campo(fila, "x:")
        self.p_y = self.campo(fila, "y:")
        ttk.Button(fila, text="Agregar", command=self.agregar_punto).pack(
            side="left", padx=4)
        self.lista_puntos = tk.Listbox(f5, height=4, width=48, exportselection=False)
        self.lista_puntos.pack(fill="x", pady=3)
        ttk.Button(f5, text="Quitar el seleccionado",
                   command=self.quitar_punto).pack(anchor="e")

        # --- Paso 6: calcular ---
        f6 = ttk.LabelFrame(panel, text="6. Calcular", padding=5)
        f6.pack(fill="x", pady=2)
        ttk.Checkbutton(f6, text="Dibujar líneas de campo (solo 2D)",
                        variable=self.con_lineas).pack(anchor="w")
        ttk.Button(f6, text="CALCULAR Y DIBUJAR", command=self.calcular).pack(
            fill="x", pady=4)

        # --- Ejemplos listos ---
        f7 = ttk.LabelFrame(panel, text="Ejemplos (cargan datos y calculan)",
                            padding=5)
        f7.pack(fill="x", pady=2)
        for texto, clave in (("Caso 1 (1D)", "caso1"), ("Caso 2 (2D)", "caso2"),
                             ("Caso 3 (campo)", "caso3")):
            ttk.Button(f7, text=texto,
                       command=lambda c=clave: self.cargar_ejemplo(c)).pack(
                side="left", padx=2)

        # --- Derecha arriba: gráfica de matplotlib dentro de tkinter ---
        marco_graf = ttk.Frame(derecha)
        marco_graf.pack(fill="both", expand=True)
        self.fig = Figure(figsize=(7, 5), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=marco_graf)
        # La barra permite hacer zoom y GUARDAR la imagen (útil para el reporte)
        NavigationToolbar2Tk(self.canvas, marco_graf).update()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # --- Derecha abajo: cuadro de texto con los resultados ---
        marco_txt = ttk.Frame(derecha)
        marco_txt.pack(fill="x")
        self.salida = tk.Text(marco_txt, height=14, font=("Courier", 9))
        barra = ttk.Scrollbar(marco_txt, command=self.salida.yview)
        self.salida.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self.salida.pack(side="left", fill="x", expand=True)

    def campo(self, padre, etiqueta):
        """Crea una etiqueta + una caja de texto y devuelve la caja."""
        ttk.Label(padre, text=etiqueta).pack(side="left")
        entrada = ttk.Entry(padre, width=8)
        entrada.pack(side="left", padx=2)
        return entrada

    # ---------- Cambio de dimensión ----------
    def cambio_dimension(self):
        """Al cambiar entre 1D y 2D se borran los datos (para no mezclarlos)
        y se activa/desactiva la caja de 'y'."""
        self.cargas.clear()
        self.puntos.clear()
        estado = "normal" if self.dim.get() == 2 else "disabled"
        self.e_y.configure(state=estado)
        self.p_y.configure(state=estado)
        self.actualizar_listas()

    # ---------- Agregar / quitar datos ----------
    def agregar_carga(self):
        es_2d = self.dim.get() == 2
        try:
            q = leer_numero(self.e_q.get(), "q") * UNIDADES_CARGA[self.u_q.get()]
            x = leer_numero(self.e_x.get(), "x") * UNIDADES_LONG[self.u_l.get()]
            y = 0.0
            if es_2d:
                y = leer_numero(self.e_y.get(), "y") * UNIDADES_LONG[self.u_l.get()]
        except ValueError as error:
            messagebox.showerror("Dato no válido", str(error))
            return
        if q == 0:
            messagebox.showerror("Dato no válido", "La carga no puede ser 0.")
            return
        # Prohibido poner dos cargas en el mismo lugar (r = 0 -> división entre 0)
        for _, cx, cy in self.cargas:
            if math.hypot(x - cx, y - cy) < EPS:
                messagebox.showerror("Posición repetida",
                                     "Ya existe una carga en esa posición.")
                return
        self.cargas.append((q, x, y))
        self.actualizar_listas()

    def quitar_carga(self):
        seleccion = self.lista_cargas.curselection()
        if seleccion:
            del self.cargas[seleccion[0]]
            self.actualizar_listas()

    def agregar_punto(self):
        es_2d = self.dim.get() == 2
        try:
            x = leer_numero(self.p_x.get(), "x") * UNIDADES_LONG[self.u_l.get()]
            y = 0.0
            if es_2d:
                y = leer_numero(self.p_y.get(), "y") * UNIDADES_LONG[self.u_l.get()]
        except ValueError as error:
            messagebox.showerror("Dato no válido", str(error))
            return
        # No se puede calcular el campo justo sobre una carga (r = 0)
        for _, cx, cy in self.cargas:
            if math.hypot(x - cx, y - cy) < EPS:
                messagebox.showerror("Punto no válido",
                                     "No se puede calcular el campo en la "
                                     "posición de una carga.")
                return
        self.puntos.append((x, y))
        self.actualizar_listas()

    def quitar_punto(self):
        seleccion = self.lista_puntos.curselection()
        if seleccion:
            del self.puntos[seleccion[0]]
            self.actualizar_listas()

    def actualizar_listas(self):
        """Redibuja las dos listas y el menú de 'carga elegida' con los datos
        guardados. Se llama cada vez que algo cambia."""
        es_2d = self.dim.get() == 2

        def pos(x, y):
            return f"({x:.3g}, {y:.3g})" if es_2d else f"x = {x:.3g}"

        self.lista_cargas.delete(0, "end")
        for n, (q, x, y) in enumerate(self.cargas, start=1):
            self.lista_cargas.insert("end", f"q{n} = {q:+.3e} C  en {pos(x, y)} m")
        self.lista_puntos.delete(0, "end")
        for n, (x, y) in enumerate(self.puntos, start=1):
            self.lista_puntos.insert("end", f"P{n}  en {pos(x, y)} m")

        # El menú desplegable ofrece q1, q2, ... según cuántas cargas haya
        actual = self.combo_fuerza.current()
        nombres = [f"q{n}" for n in range(1, len(self.cargas) + 1)]
        self.combo_fuerza["values"] = nombres
        if nombres:
            self.combo_fuerza.current(actual if 0 <= actual < len(nombres) else 0)
        else:
            self.combo_fuerza.set("")

    # ---------- Ejemplos ----------
    def cargar_ejemplo(self, clave):
        dim, cargas, elegida, puntos = EJEMPLOS[clave]
        self.dim.set(dim)
        self.cambio_dimension()          # limpia y ajusta 1D/2D
        self.cargas = list(cargas)
        self.puntos = list(puntos)
        self.actualizar_listas()
        self.combo_fuerza.current(elegida)
        self.calcular()

    # ---------- Botón principal ----------
    def calcular(self):
        if len(self.cargas) < 2:
            messagebox.showerror("Faltan datos",
                                 "Agrega al menos 2 cargas (3 si trabajas en 2D).")
            return
        i = self.combo_fuerza.current()
        if i < 0:
            messagebox.showerror("Faltan datos", "Elige la carga para la fuerza.")
            return
        es_2d = self.dim.get() == 2

        # 1) Física: calcula y arma el texto
        texto, fuerzas, neta, campos = calcular_todo(i, self.cargas, self.puntos,
                                                     es_2d)
        if len(self.puntos) < 3:
            texto += ("\n\n(Aviso: el proyecto pide calcular el campo en al "
                      "menos 3 puntos.)")
        self.salida.delete("1.0", "end")
        self.salida.insert("1.0", texto)

        # 2) Dibujo
        dibujar(self.fig, i, self.cargas, self.puntos, fuerzas, neta, campos,
                es_2d, self.con_lineas.get())
        self.canvas.draw()


if __name__ == "__main__":
    ventana = tk.Tk()
    App(ventana)
    ventana.mainloop()
