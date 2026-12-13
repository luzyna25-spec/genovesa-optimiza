"""Genovesa Optimiza: prototipo interno para el mostrador de carnes y embutidos.
Ejecutar con:  streamlit run app.py
"""
from datetime import datetime
import pandas as pd
import plotly.express as px
import streamlit as st
import db

st.set_page_config(page_title="Genovesa Optimiza", page_icon="🥩", layout="wide")
st.markdown("""<style>
div.stButton > button {min-height: 3.2rem; font-size: 1.05rem; font-weight: 600; width: 100%;}
.st-key-menu button {min-height: 6rem;} .st-key-menu button p {font-size: 1.35rem;}
.tarjeta {padding: .8rem 1rem; border-radius: .6rem; border: 1px solid #ddd; margin-bottom: .5rem;}
</style>""", unsafe_allow_html=True)

c = db.init()
P = db.PARAM
NIV = {0: "0 · No sabe", 1: "1 · En formación", 2: "2 · Autónomo", 3: "3 · Puede enseñar"}


def q(sql, *a):
    return pd.read_sql_query(sql, c, params=a)


def personal():
    return q("SELECT * FROM personal WHERE activo=1")


def nombre(tid):
    r = c.execute("SELECT nombre FROM personal WHERE id=?", (tid,)).fetchone()
    return r[0] if r else tid


def matriz():
    m = q("SELECT trabajador, tarea, nivel FROM competencias").pivot(index="tarea", columns="trabajador", values="nivel")
    return m.reindex(db.TAREAS)


def cobertura(m, ausentes=(), meta=2, con_encargado=False):
    # Por defecto no se cuenta al encargado: B3 busca que el área funcione sin su apoyo.
    pres = [w for w in m.columns if w not in ausentes and (con_encargado or w != "T01")]
    rows = []
    for t in m.index:
        aptos = [w for w in pres if m.at[t, w] >= 2]
        n = len(aptos)
        riesgo = "Sin cobertura" if n == 0 else "Crítico (1 persona)" if n == 1 else "Moderado" if n == 2 else "Bajo"
        rows.append({"Tarea": t, "Personas aptas": n, "Quiénes": ", ".join(nombre(w) for w in aptos) or "—",
                     "Riesgo": riesgo, "Cumple meta": "Sí" if n >= meta else "No"})
    df = pd.DataFrame(rows)
    return df, (df["Personas aptas"] >= meta).mean()


def color_riesgo(v):
    return {"Sin cobertura": "background-color:#f8b4b4", "Crítico (1 persona)": "background-color:#fbd38d",
            "Moderado": "background-color:#fef3c7", "Bajo": "background-color:#c6f6d5"}.get(v, "")


# ---------------- navegación ----------------
PAGINAS = ["Inicio", "Porcionado", "Polivalencia", "Empaque E1", "Indicadores"]
if "pag" not in st.session_state:
    st.session_state.pag = "Inicio"
with st.sidebar:
    st.title("🥩 Genovesa Optimiza")
    st.caption("Mostrador de carnes y embutidos · Av. Bolognesi, Tacna · uso interno del personal")
    st.session_state.pag = st.radio("Ir a", PAGINAS, index=PAGINAS.index(st.session_state.pag))
    st.divider()
    st.caption("Datos de demostración (simulados, no son de la empresa)")
    if st.button("Cargar 14 días de ejemplo"):
        db.borrar_demo(c); db.cargar_demo(c); st.rerun()
    if st.button("Borrar datos de ejemplo"):
        db.borrar_demo(c); st.rerun()


def ir(p):
    st.session_state.pag = p


pag = st.session_state.pag

# ---------------- INICIO ----------------
if pag == "Inicio":
    st.title("Genovesa Optimiza")
    st.write("Registro rápido para el personal del mostrador. El cliente no usa la aplicación.")
    a, b = st.container(key="menu").columns(2)
    a.button("🔪  Porcionado\n(cronómetro y fichas)", on_click=ir, args=("Porcionado",))
    b.button("👥  Polivalencia\n(quién cubre cada tarea)", on_click=ir, args=("Polivalencia",))
    a.button("📦  Empaque E1\n(empaque mínimo)", on_click=ir, args=("Empaque E1",))
    b.button("📊  Indicadores\n(y temperatura)", on_click=ir, args=("Indicadores",))
    m = matriz(); cob, idx = cobertura(m)
    k1, k2, k3 = st.columns(3)
    k1.metric("Tareas cubiertas por 2 o más trabajadores (sin el encargado)", f"{idx:.0%}")
    k2.metric("Tareas que dependen de 1 persona", int((cob["Personas aptas"] <= 1).sum()))
    hoy = datetime.now().date().isoformat()
    k3.metric("Cortes registrados hoy", c.execute("SELECT COUNT(*) FROM cortes WHERE substr(inicio,1,10)=?", (hoy,)).fetchone()[0])

# ---------------- PORCIONADO ----------------
elif pag == "Porcionado":
    st.header("🔪 Porcionado estandarizado")
    st.caption("Función B · Porcionar producto · alternativa B3: método estándar sin apoyo del encargado. "
               "Los 3 minutos son la referencia para pedidos comparables, no un límite obligatorio.")
    fichas = q("SELECT * FROM fichas")
    tipo = st.selectbox("Tipo de producto", fichas["tipo"])
    f = fichas[fichas.tipo == tipo].iloc[0]
    ref = f["tiempo_ref"] if pd.notna(f["tiempo_ref"]) else None
    hist = q("SELECT duracion FROM cortes WHERE tipo=?", tipo)
    if ref is None and len(hist) >= 10:
        ref_txt = f"{hist.duracion.median():.1f} min (mediana de {len(hist)} registros)"
    elif ref is None:
        ref_txt = "Se calculará con los primeros 10 registros"
    else:
        ref_txt = f"{ref:.0f} min"
    izq, der = st.columns([1, 1])
    with izq:
        st.subheader("Ficha estándar")
        st.markdown(f"**Tarea:** {f['tarea']}  \n**Grosor:** {f['grosor']}  \n**Gramaje:** {f['gramaje']}  \n**Tiempo de referencia:** {ref_txt}")
        st.text(f["pasos"])
        with st.expander("Editar ficha (encargado)"):
            g = st.text_input("Grosor", f["grosor"]); gr = st.text_input("Gramaje", f["gramaje"])
            ps = st.text_area("Pasos", f["pasos"], height=150)
            tr = st.number_input("Tiempo de referencia (min, 0 = calcular con registros)", 0.0, 15.0, float(ref or 0), 0.5)
            if st.button("Guardar ficha"):
                c.execute("UPDATE fichas SET grosor=?, gramaje=?, pasos=?, tiempo_ref=? WHERE tipo=?",
                          (g, gr, ps, tr or None, tipo)); c.commit(); st.success("Ficha guardada"); st.rerun()
    with der:
        st.subheader("Cronómetro")
        m = matriz()
        aptos = [w for w in m.columns if m.at[f["tarea"], w] >= 2 and w != "T01"]
        if len(aptos) < 2:
            st.warning(f"Solo {len(aptos)} persona(s) apta(s) para esta tarea. Revisa el plan en Polivalencia.")
        quien = st.selectbox("¿Quién corta?", aptos, format_func=nombre)
        act = st.session_state.get("corte")
        if not act:
            if st.button("▶  Iniciar corte", type="primary"):
                st.session_state.corte = {"inicio": datetime.now(), "tipo": tipo, "quien": quien}; st.rerun()
        else:
            @st.fragment(run_every="1s")
            def reloj():
                s = (datetime.now() - act["inicio"]).total_seconds()
                lim = ref or 99
                st.metric(f"{act['tipo']} · {nombre(act['quien'])}", f"{int(s // 60)}:{int(s % 60):02d}",
                          "dentro de la referencia" if s / 60 <= lim else "sobre la referencia",
                          delta_color="normal" if s / 60 <= lim else "inverse")
            reloj()
            apoyo = st.checkbox("Necesité apoyo del encargado")
            comp = st.checkbox("Pedido comparable (cantidad y corte habituales)", value=True)
            x, y = st.columns(2)
            if x.button("■  Terminar corte", type="primary"):
                fin = datetime.now(); dur = round((fin - act["inicio"]).total_seconds() / 60, 2)
                c.execute("INSERT INTO cortes(inicio,fin,duracion,trabajador,tipo,comparable,apoyo_encargado,costo) VALUES(?,?,?,?,?,?,?,?)",
                          (act["inicio"].isoformat(), fin.isoformat(), dur, act["quien"], act["tipo"], int(comp), int(apoyo),
                           db.costo_corte(dur, apoyo)))
                c.commit(); del st.session_state["corte"]
                st.success(f"Guardado: {dur:.2f} min · costo S/ {db.costo_corte(dur, apoyo):.4f}"); st.rerun()
            if y.button("Cancelar"):
                del st.session_state["corte"]; st.rerun()
    st.subheader("Últimos cortes")
    ult = q("SELECT replace(substr(inicio,1,16),'T',' ') AS Inicio, tipo AS Tipo, trabajador, duracion AS 'Minutos', apoyo_encargado AS Apoyo, costo AS 'Costo S/' FROM cortes ORDER BY inicio DESC LIMIT 15")
    if len(ult):
        ult["Trabajador"] = ult.pop("trabajador").map(nombre)
        ult["Apoyo"] = ult["Apoyo"].map({1: "Sí", 0: "No"})
        st.dataframe(ult, hide_index=True, width="stretch")
    else:
        st.info("Aún no hay cortes registrados.")

# ---------------- POLIVALENCIA ----------------
elif pag == "Polivalencia":
    st.header("👥 Polivalencia y riesgo de ausencia")
    st.caption("Evita que una tarea dependa de una sola persona: si alguien se enferma o se accidenta, el área sigue atendiendo.")
    st.warning("Los niveles iniciales son de EJEMPLO. El encargado debe reemplazarlos con su evaluación real.")
    x, y = st.columns(2)
    meta = x.radio("Meta de personas aptas por tarea", [2, 3], horizontal=True)
    ce = y.toggle("Contar al encargado como cobertura", False,
                  help="Desactivado por defecto: con B3 el encargado deja de apoyar el corte y se dedica a supervisar.")
    m = matriz()
    t1, t2, t3, t4 = st.tabs(["Matriz de competencias", "Riesgo de cobertura", "Simular ausencia", "Plan de entrenamiento"])
    with t1:
        st.write("Niveles: 0 no sabe · 1 en formación · 2 autónomo · 3 puede enseñar. **Apto = nivel 2 o 3.**")
        ed = m.rename(columns=nombre)
        nuevo = st.data_editor(ed, width="stretch", column_config={
            col: st.column_config.NumberColumn(col, min_value=0, max_value=3, step=1) for col in ed.columns})
        if st.button("Guardar matriz"):
            inv = {nombre(w): w for w in m.columns}
            for t in nuevo.index:
                for col in nuevo.columns:
                    c.execute("UPDATE competencias SET nivel=? WHERE trabajador=? AND tarea=?", (int(nuevo.at[t, col]), inv[col], t))
            c.commit(); st.success("Matriz guardada"); st.rerun()
    with t2:
        cob, idx = cobertura(m, meta=meta, con_encargado=ce)
        a, b = st.columns(2)
        a.metric("Índice de cobertura", f"{idx:.0%}", help=f"% de tareas con al menos {meta} personas aptas")
        b.metric("Tareas críticas (0 o 1 persona)", int((cob["Personas aptas"] <= 1).sum()))
        st.dataframe(cob.style.map(color_riesgo, subset=["Riesgo"]), hide_index=True, width="stretch")
    with t3:
        aus = st.multiselect("¿Quién falta?", list(m.columns), format_func=nombre)
        cob, idx = cobertura(m, aus, meta, ce)
        sin = cob[cob["Personas aptas"] == 0]
        if not aus:
            st.info("Elige uno o más trabajadores para ver qué tareas quedan sin cubrir.")
        elif len(sin):
            st.error("Sin cobertura: " + "; ".join(sin["Tarea"]))
        else:
            st.success("Todas las tareas siguen cubiertas.")
        st.dataframe(cob.style.map(color_riesgo, subset=["Riesgo"]), hide_index=True, width="stretch")
        st.caption("Prueba primero con el cortador más experto: así se ve el riesgo de especializar a una sola persona.")
    with t4:
        st.write(f"Propuesta automática para que cada tarea tenga al menos {meta} personas aptas. "
                 "Se practica en horas de menor demanda, acompañado por un instructor de nivel 3, y cada persona aprende una tarea a la vez.")
        cargas, plan = {}, []
        for t in m.index:
            faltan = meta - int((m.loc[t].drop("T01", errors="ignore") >= 2).sum())
            if faltan <= 0:
                continue
            inst = sorted([w for w in m.columns if m.at[t, w] >= 2], key=lambda w: (-m.at[t, w], w == "T01"))
            cand = sorted([w for w in m.columns if w != "T01" and m.at[t, w] < 2], key=lambda w: (-m.at[t, w], cargas.get(w, 0)))
            for w in cand[:faltan]:
                sem = cargas.get(w, 0) + 1; cargas[w] = sem
                plan.append({"Semana": sem, "Tarea": t, "Aprendiz": nombre(w), "Nivel actual": int(m.at[t, w]),
                             "Instructor": (f"{nombre(inst[0])} (nivel {int(m.at[t, inst[0]])})" if inst else "Capacitación externa")})
        if plan:
            st.dataframe(pd.DataFrame(plan).sort_values(["Semana", "Tarea"]), hide_index=True, width="stretch")
        else:
            st.success("Todas las tareas ya cumplen la meta.")
        st.subheader("Registrar práctica o evaluación")
        x, y, z = st.columns(3)
        ap = x.selectbox("Aprendiz", list(m.columns), format_func=nombre, index=1)
        ins = y.selectbox("Instructor", list(m.columns), format_func=nombre)
        ta = z.selectbox("Tarea", list(m.index))
        nv = st.select_slider("Nuevo nivel tras la evaluación", options=[0, 1, 2, 3], value=int(m.at[ta, ap]), format_func=NIV.get)
        nota = st.text_input("Observación")
        if st.button("Guardar práctica"):
            c.execute("INSERT INTO practicas(fecha,aprendiz,instructor,tarea,nota) VALUES(?,?,?,?,?)",
                      (datetime.now().isoformat(), ap, ins, ta, nota))
            c.execute("UPDATE competencias SET nivel=? WHERE trabajador=? AND tarea=?", (nv, ap, ta)); c.commit()
            st.success("Práctica registrada"); st.rerun()

# ---------------- EMPAQUE ----------------
elif pag == "Empaque E1":
    st.header("📦 Empaque E1: envoltura única sin bandeja")
    st.caption("Función E · Proteger producto. Material: S/ 0,6646 con bandeja (E0) frente a S/ 0,2446 sin bandeja (E1).")
    a, b = st.columns([1, 1])
    with a:
        tipo = st.selectbox("Producto", list(db.EMPAQUE))
        peso = st.number_input("Peso (kg)", 0.05, 20.0, 0.5, 0.05)
        pidio = st.toggle("El cliente pidió bandeja")
        rec = db.EMPAQUE[tipo]
        if peso > st.session_state.get("peso_doble", 2.0) and rec == "Film":
            rec = "Doble film"
        emp = "Bandeja con film" if pidio else rec
        st.markdown(f"<div class='tarjeta' style='background:{'#fef3c7' if pidio else '#c6f6d5'}'>"
                    f"<h3 style='margin:0'>Usar: {emp}</h3>"
                    f"<p style='margin:0'>{'Excepción a E1 por pedido del cliente' if pidio else 'Empaque mínimo recomendado'}"
                    f" · material S/ {db.costo_empaque(pidio):.4f}</p></div>", unsafe_allow_html=True)
        inc = st.radio("Incidencia", ["Ninguna", "Goteo", "Rotura", "Reclamo"], horizontal=True)
        quien = st.selectbox("Quién empaca", personal()["id"], format_func=nombre, index=4)
        if st.button("Guardar despacho", type="primary"):
            c.execute("INSERT INTO empaques(fecha,trabajador,tipo,peso,empaque,bandeja,pidio_bandeja,incidencia,costo) VALUES(?,?,?,?,?,?,?,?,?)",
                      (datetime.now().isoformat(), quien, tipo, peso, emp, int(pidio), int(pidio), inc, db.costo_empaque(pidio)))
            c.commit(); st.success("Despacho guardado"); st.rerun()
        with st.expander("Ajuste (encargado)"):
            st.session_state.peso_doble = st.number_input(
                "Peso a partir del cual se usa doble film (kg) · valor de ejemplo, validar en el área", 0.5, 10.0,
                st.session_state.get("peso_doble", 2.0), 0.5)
    with b:
        e = q("SELECT * FROM empaques")
        if len(e):
            n = len(e); sinb = int((e.bandeja == 0).sum())
            ahorro = sinb * (P["material_con_bandeja"] - P["material_sin_bandeja"])
            prom = e.costo.mean()
            st.metric("Despachos registrados", n)
            st.metric("% sin bandeja", f"{sinb / n:.0%}")
            st.metric("Costo de material promedio", f"S/ {prom:.4f}", f"{prom - P['material_con_bandeja']:+.4f} frente a E0", delta_color="inverse")
            st.metric("Ahorro acumulado en material", f"S/ {ahorro:,.2f}")
            st.metric("Ahorro anual proyectado", f"S/ {(P['material_con_bandeja'] - prom) * P['despachos_anio']:,.0f}",
                      help="(0,6646 − costo promedio) × 51 220 despachos al año. Con 100 % sin bandeja da S/ 21 512.")
            st.metric("Incidencias por cada 100 despachos", f"{(e.incidencia != 'Ninguna').mean() * 100:.1f}")
        else:
            st.info("Aún no hay despachos registrados.")

# ---------------- INDICADORES ----------------
elif pag == "Indicadores":
    st.header("📊 Panel de indicadores")
    st.caption("Indicadores de seguimiento de la Tabla 17 del Trabajo N.° 4 y registro de la cadena de frío.")
    with st.expander("🌡️ Registrar temperatura", expanded=True):
        x, y, z = st.columns([2, 1, 2])
        eq = x.selectbox("Equipo", [e[0] for e in db.EQUIPOS])
        t = y.number_input("°C", -10.0, 30.0, 3.0, 0.1)
        fuera = db.fuera_rango(eq, t)
        acc = z.text_input("Acción correctiva (obligatoria si está fuera de rango)", disabled=not fuera)
        if fuera:
            st.error(f"Fuera de rango para {eq}. Avisar al encargado.")
        if st.button("Guardar lectura", disabled=fuera and not acc):
            c.execute("INSERT INTO temperaturas(fecha,equipo,temp,fuera,accion) VALUES(?,?,?,?,?)",
                      (datetime.now().isoformat(), eq, t, int(fuera), acc)); c.commit(); st.success("Lectura guardada"); st.rerun()
    co = q("SELECT * FROM cortes"); em = q("SELECT * FROM empaques"); te = q("SELECT * FROM temperaturas")
    cob, idx = cobertura(matriz())
    def val(df, f):
        return f(df) if len(df) else None
    filas = [
        ("Costo de material de empaque por despacho (S/)", 0.6646, 0.2446, val(em, lambda d: d.costo.mean()), "{:.4f}"),
        ("% despachos sin bandeja", 0.0, 1.0, val(em, lambda d: (d.bandeja == 0).mean()), "{:.0%}"),
        ("% clientes que piden bandeja", None, None, val(em, lambda d: d.pidio_bandeja.mean()), "{:.0%}"),
        ("Índice costo-valor de Proteger producto", 2.11, 1.00, val(em, lambda d: (P["costo_min_auxiliar"] + d.costo.mean()) / P["valor_proteger"]), "{:.2f}"),
        ("Tiempo de porcionado, pedidos comparables (min)", 4.0, 3.0, val(co[co.comparable == 1], lambda d: d.duracion.mean()), "{:.2f}"),
        ("% cortes con apoyo del encargado", None, 0.0, val(co, lambda d: d.apoyo_encargado.mean()), "{:.0%}"),
        ("Costo de porcionar por despacho (S/)", 0.7748, 0.5380, val(co, lambda d: d.costo.mean()), "{:.4f}"),
        ("Índice costo-valor de Porcionar producto", 1.44, 1.00, val(co, lambda d: d.costo.mean() / P["valor_porcionar"]), "{:.2f}"),
        ("% lecturas de temperatura en rango", None, 1.0, val(te, lambda d: 1 - d.fuera.mean()), "{:.0%}"),
        ("Índice de cobertura del personal (≥ 2 aptos por tarea)", None, 1.0, idx, "{:.0%}"),
    ]
    tab = pd.DataFrame([{"Indicador": n, "Línea base": fmt.format(b) if b is not None else "Sin registro",
                         "Meta": fmt.format(m) if m is not None else "Se mide",
                         "Valor actual": fmt.format(v) if v is not None else "—"} for n, b, m, v, fmt in filas])
    st.dataframe(tab, hide_index=True, width="stretch")
    g1, g2 = st.columns(2)
    if len(co):
        co["Día"] = co.inicio.str[:10]
        d = co.groupby("Día", as_index=False).duracion.mean()
        fig = px.line(d, x="Día", y="duracion", markers=True, title="Tiempo medio de porcionado por día (min)")
        fig.add_hline(y=3, line_dash="dash", annotation_text="Referencia 3 min")
        g1.plotly_chart(fig, width="stretch")
    if len(em):
        em["Día"] = em.fecha.str[:10]
        d = em.groupby("Día", as_index=False).costo.mean()
        fig = px.bar(d, x="Día", y="costo", title="Costo de material de empaque por despacho (S/)")
        fig.add_hline(y=0.2446, line_dash="dash", annotation_text="Meta E1")
        g2.plotly_chart(fig, width="stretch")
    if len(te):
        fig = px.line(te, x="fecha", y="temp", color="equipo", title="Temperatura por equipo (°C)")
        fig.add_hline(y=5, line_dash="dot", annotation_text="Máx. refrigeración 5 °C")
        fig.add_hline(y=12, line_dash="dot", annotation_text="Máx. zona de corte 12 °C")
        st.plotly_chart(fig, width="stretch")
    st.download_button("Descargar registros (CSV)", pd.concat([co.assign(registro="corte"), em.assign(registro="empaque"),
                       te.assign(registro="temperatura")]).to_csv(index=False).encode("utf-8-sig"), "genovesa_registros.csv")
