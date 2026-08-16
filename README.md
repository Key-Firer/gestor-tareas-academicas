# Gestor de Tareas Academicas

Proyecto final de Programacion III desarrollado en Python con Flask. El sistema permite registrar, consultar, editar, completar y eliminar tareas academicas por materia, fecha limite, prioridad y estado.

## Requisitos

- Python 3.11 o superior
- pip

## Instalacion

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

En macOS o Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Ejecutar el sistema

```bash
flask --app app run --debug
```

Abrir en el navegador:

```text
http://127.0.0.1:5000
```

## Ejecutar pruebas automatizadas

```bash
pytest
```

## Funcionalidades del Release 1

- Registrar tareas academicas.
- Consultar listado de tareas.
- Filtrar tareas por estado.
- Editar informacion de una tarea.
- Marcar tarea como completada.
- Eliminar tareas.
- Ver resumen de tareas por estado.

## Estructura

```text
app.py
templates/
static/
tests/
docs/
```
