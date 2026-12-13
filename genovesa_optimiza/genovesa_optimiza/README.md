# Genovesa Optimiza

Prototipo de aplicación web interna para el mostrador de carnes y embutidos de La Genovesa Agroindustrias S.A. (Av. Bolognesi, Tacna). Lo usa el personal; el cliente no interviene.

Resuelve los dos problemas del Trabajo N.° 4 y reduce el riesgo de depender de una sola persona:

| Módulo | Función del FAST | Qué hace |
|---|---|---|
| Porcionado | B. Porcionar producto (B3) | Ficha estándar por producto y cronómetro de inicio y fin. Los 3 min son la referencia para pedidos comparables, no un límite. Calcula el costo de cada corte con las tarifas del Trabajo N.° 3. |
| Polivalencia | Riesgo de ausencia | Matriz de competencias (0 a 3), índice de cobertura, alerta de tareas que dependen de 1 persona, simulación de ausencias y plan de entrenamiento cruzado. |
| Empaque E1 | E. Proteger producto (E1) | Recomienda el empaque mínimo, registra las excepciones con bandeja y calcula el costo de material y el ahorro (S/ 0,6646 → S/ 0,2446). |
| Indicadores | Tabla 17 del Trabajo N.° 4 + Mantener temperatura | Línea base, meta y valor actual; registro de temperatura con rango de la R.M. 1653-2002-SA/DM. |

## Cómo ejecutarlo

Necesitas Python 3.10 o superior.

```bash
cd genovesa_optimiza
pip install -r requirements.txt
streamlit run app.py
```

Se abre en el navegador en http://localhost:8501. Para usarlo en el celular dentro de la misma red wifi, abre la dirección "Network URL" que muestra la terminal.

La base de datos `genovesa.db` (SQLite) se crea sola la primera vez.

## Datos

- Costos por minuto, costo de material, valores de las funciones y metas: Trabajos N.° 1, 3 y 4 (archivo `db.py`, diccionario `PARAM`).
- **Niveles de la matriz de competencias: son de EJEMPLO.** El encargado debe reemplazarlos con su evaluación real (pestaña Matriz de competencias).
- Grosor y gramaje de las fichas: "Por definir con el encargado".
- El botón "Cargar 14 días de ejemplo" crea registros **simulados** (7 días antes y 7 días con la mejora) para mostrar el prototipo. Se borran con "Borrar datos de ejemplo".

## Publicarlo gratis (opcional)

Sube la carpeta a un repositorio de GitHub y despliégala en Streamlit Community Cloud (share.streamlit.io) eligiendo `app.py`. En la nube gratuita la base SQLite se reinicia cuando la app se reinicia, así que sirve para la demostración; para el piloto real conviene ejecutarla en una computadora del área o conectar una hoja de Google Sheets.
