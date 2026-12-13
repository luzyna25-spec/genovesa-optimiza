"""Base de datos SQLite de Genovesa Optimiza y datos de partida de los Trabajos N.° 1 a 4."""
import sqlite3, os, random
from datetime import datetime, timedelta

DB = os.environ.get("GENOVESA_DB", os.path.join(os.path.dirname(__file__), "genovesa.db"))

# Parámetros de los Trabajos N.° 3 y 4 (no modificar sin cambiar los trabajos)
PARAM = {
    "costo_min_auxiliar": 0.1349,
    "costo_min_cortador": 0.1700,
    "costo_min_encargado": 0.2742,
    "material_con_bandeja": 0.6646,   # E0
    "material_sin_bandeja": 0.2446,   # E1
    "otros_porcionar": 0.0279,
    "min_encargado_por_despacho": 0.2437,
    "valor_proteger": 0.3795,
    "valor_porcionar": 0.5380,
    "costo_actual_porcionar": 0.7748,
    "tiempo_base_min": 4.0,
    "tiempo_referencia_min": 3.0,
    "despachos_anio": 51220,
}

PERSONAL = [
    ("T01", "Encargado de sección", "Encargado"),
    ("T02", "Cortador 1", "Cortador"),
    ("T03", "Cortador 2", "Cortador"),
    ("T04", "Cortador 3", "Cortador"),
    ("T05", "Auxiliar 1", "Auxiliar"),
    ("T06", "Auxiliar 2", "Auxiliar"),
]

TAREAS = [
    "Porcionar carne con hueso (sierra)",
    "Porcionar carne sin hueso",
    "Tajar embutidos",
    "Moler carne",
    "Pesar y etiquetar",
    "Empacar con método E1",
    "Atender y tomar el pedido",
    "Reponer vitrina",
    "Limpieza y desinfección",
    "Control de temperatura",
]

# Niveles: 0 no sabe, 1 en formación, 2 autónomo, 3 puede enseñar.
# VALORES DE EJEMPLO: reemplazarlos con la evaluación real del encargado.
NIVELES_EJEMPLO = {
    "T01": [3, 3, 3, 3, 3, 2, 3, 2, 3, 3],
    "T02": [3, 3, 2, 2, 2, 1, 1, 1, 2, 1],
    "T03": [1, 2, 3, 2, 2, 1, 1, 1, 2, 1],
    "T04": [1, 2, 2, 1, 2, 1, 1, 1, 2, 1],
    "T05": [0, 0, 1, 1, 3, 2, 3, 3, 2, 2],
    "T06": [0, 0, 1, 0, 2, 1, 2, 2, 2, 1],
}

# Fichas estándar por tipo de producto. Grosor, gramaje y pasos se validan con el encargado.
FICHAS = [
    ("Embutido tajado", "Tajar embutidos", "Por definir con el encargado", "Según pedido",
     "1. Verificar el pedido y el producto en la balanza\n2. Calibrar la tajadora al grosor de la ficha\n3. Tajar sin detener la máquina\n4. Pesar y ajustar\n5. Pasar a empaque", 3.0),
    ("Carne sin hueso", "Porcionar carne sin hueso", "Por definir con el encargado", "Según pedido",
     "1. Retirar la pieza de la cámara\n2. Cortar en la tabla del color asignado\n3. Porcionar al grosor de la ficha\n4. Pesar y ajustar\n5. Devolver la pieza a la cámara", 3.0),
    ("Carne con hueso", "Porcionar carne con hueso (sierra)", "Por definir con el encargado", "Según pedido",
     "1. Verificar la sierra y la guarda\n2. Fijar la pieza\n3. Cortar al grosor de la ficha\n4. Pesar y ajustar\n5. Limpiar residuos de hueso", None),
    ("Carne molida", "Moler carne", "No aplica", "Según pedido",
     "1. Pesar la carne\n2. Moler con el disco indicado\n3. Pesar y ajustar\n4. Pasar a empaque", 3.0),
    ("Corte con jugo", "Porcionar carne sin hueso", "Por definir con el encargado", "Según pedido",
     "1. Escurrir la pieza\n2. Porcionar\n3. Pesar\n4. Pasar a empaque con doble film", None),
]

EMPAQUE = {
    "Embutido tajado": "Papel manteca",
    "Carne sin hueso": "Film",
    "Carne con hueso": "Film",
    "Carne molida": "Doble film",
    "Corte con jugo": "Doble film",
}

EQUIPOS = [  # nombre, mínimo, máximo, norma
    ("Cámara de refrigeración", 0.0, 5.0, "R.M. 1653-2002-SA/DM, art. 17"),
    ("Vitrina 1", 0.0, 5.0, "R.M. 1653-2002-SA/DM, art. 17"),
    ("Vitrina 2", 0.0, 5.0, "R.M. 1653-2002-SA/DM, art. 17"),
    ("Zona de corte", None, 12.0, "R.M. 1653-2002-SA/DM, art. 18 i"),
]


def con():
    c = sqlite3.connect(DB, check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c


def init():
    c = con()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS personal(id TEXT PRIMARY KEY, nombre TEXT, cargo TEXT, activo INTEGER DEFAULT 1);
    CREATE TABLE IF NOT EXISTS tareas(nombre TEXT PRIMARY KEY);
    CREATE TABLE IF NOT EXISTS competencias(trabajador TEXT, tarea TEXT, nivel INTEGER, PRIMARY KEY(trabajador, tarea));
    CREATE TABLE IF NOT EXISTS fichas(tipo TEXT PRIMARY KEY, tarea TEXT, grosor TEXT, gramaje TEXT, pasos TEXT, tiempo_ref REAL);
    CREATE TABLE IF NOT EXISTS cortes(id INTEGER PRIMARY KEY AUTOINCREMENT, inicio TEXT, fin TEXT, duracion REAL,
        trabajador TEXT, tipo TEXT, comparable INTEGER, apoyo_encargado INTEGER, costo REAL, demo INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS empaques(id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, trabajador TEXT, tipo TEXT,
        peso REAL, empaque TEXT, bandeja INTEGER, pidio_bandeja INTEGER, incidencia TEXT, costo REAL, demo INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS temperaturas(id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, equipo TEXT, temp REAL,
        fuera INTEGER, accion TEXT, demo INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS practicas(id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, aprendiz TEXT, instructor TEXT,
        tarea TEXT, nota TEXT);
    """)
    if c.execute("SELECT COUNT(*) FROM personal").fetchone()[0] == 0:
        c.executemany("INSERT INTO personal(id,nombre,cargo) VALUES(?,?,?)", PERSONAL)
        c.executemany("INSERT INTO tareas VALUES(?)", [(t,) for t in TAREAS])
        for w, lv in NIVELES_EJEMPLO.items():
            c.executemany("INSERT INTO competencias VALUES(?,?,?)", [(w, t, n) for t, n in zip(TAREAS, lv)])
        c.executemany("INSERT INTO fichas VALUES(?,?,?,?,?,?)", FICHAS)
    c.commit()
    return c


def costo_corte(dur, apoyo):
    p = PARAM
    return round(dur * p["costo_min_cortador"] + p["otros_porcionar"]
                 + (p["min_encargado_por_despacho"] * p["costo_min_encargado"] if apoyo else 0), 4)


def costo_empaque(bandeja):
    return PARAM["material_con_bandeja"] if bandeja else PARAM["material_sin_bandeja"]


def fuera_rango(equipo, t):
    for n, lo, hi, _ in EQUIPOS:
        if n == equipo:
            return (hi is not None and t > hi) or (lo is not None and t < lo)
    return False


def cargar_demo(c, dias=14):
    """Registros SIMULADOS para mostrar el prototipo. No son datos de la empresa."""
    rnd = random.Random(7)
    hoy = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
    cort = ["T02", "T03", "T04"]
    tipos = list(EMPAQUE)
    for d in range(dias, 0, -1):
        dia = hoy - timedelta(days=d)
        piloto = d <= dias // 2
        for _ in range(10):
            ini = dia + timedelta(minutes=rnd.randint(0, 540))
            dur = round(max(1.8, rnd.gauss(3.1 if piloto else 4.0, 0.5)), 2)
            apoyo = 0 if piloto and rnd.random() > 0.1 else int(rnd.random() < 0.8)
            tipo = rnd.choice(tipos)
            c.execute("INSERT INTO cortes(inicio,fin,duracion,trabajador,tipo,comparable,apoyo_encargado,costo,demo) VALUES(?,?,?,?,?,?,?,?,1)",
                      (ini.isoformat(), (ini + timedelta(minutes=dur)).isoformat(), dur, rnd.choice(cort), tipo,
                       int(tipo != "Carne con hueso"), apoyo, costo_corte(dur, apoyo)))
            pid = int(rnd.random() < 0.12) if piloto else 0
            band = pid if piloto else 1
            c.execute("INSERT INTO empaques(fecha,trabajador,tipo,peso,empaque,bandeja,pidio_bandeja,incidencia,costo,demo) VALUES(?,?,?,?,?,?,?,?,?,1)",
                      (ini.isoformat(), rnd.choice(["T05", "T06"]), tipo, round(rnd.uniform(0.25, 2.5), 2),
                       "Bandeja con film" if band else EMPAQUE[tipo], band, pid,
                       "Ninguna" if rnd.random() > 0.03 else "Goteo", costo_empaque(band)))
        for h in (8, 13, 18):
            for n, lo, hi, _ in EQUIPOS:
                base = 9.5 if n == "Zona de corte" else 3.0
                t = round(rnd.gauss(base, 1.0), 1)
                c.execute("INSERT INTO temperaturas(fecha,equipo,temp,fuera,accion,demo) VALUES(?,?,?,?,?,1)",
                          ((dia + timedelta(hours=h - 9)).isoformat(), n, t, int(fuera_rango(n, t)),
                           "Se revisó la puerta y se reubicó el producto" if fuera_rango(n, t) else ""))
    c.commit()


def borrar_demo(c):
    for t in ("cortes", "empaques", "temperaturas"):
        c.execute(f"DELETE FROM {t} WHERE demo=1")
    c.commit()
