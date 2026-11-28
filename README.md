# Sistema de Gestión Veterinaria

Trabajo Integrador — Python · FastAPI · SQLite · Tkinter

## 1. Nombre del proyecto

Sistema de Gestión Veterinaria

## 2. Descripción

Sistema de gestión para una clínica veterinaria que permite administrar clientes (propietarios de mascotas), servicios y productos con stock, y registrar consultas veterinarias de forma transacional. El sistema incluye una API REST desarrollada con FastAPI y SQLite, y una interfaz gráfica de escritorio con Tkinter que se comunica con el backend mediante HTTP.

## 3. Tecnologías utilizadas

- Python
- FastAPI
- SQLite
- Tkinter
- Pydantic
- Requests
- Uvicorn

## 4. Estructura del proyecto

```
veterinaria/
├── main.py                 # Servidor FastAPI + Uvicorn
├── run_gui.py              # Punto de entrada del frontend Tkinter
├── requirements.txt        # Dependencias del proyecto
├── .gitignore              # Archivos y carpetas excluidos del control de versiones
├── README.md               # Documentación del proyecto
├── app/
│   ├── database.py         # Conexión SQLite, PRAGMA foreign_keys, init_db()
│   ├── controllers/
│   ├── models/
│   ├── routes/
│   └── views/              # Esquemas Pydantic
└── frontend/
    ├── config.py           # Configuración centralizada
    ├── app.py              # MainWindow + navegación entre vistas
    ├── components/
    ├── services/
    └── views/
```

## 5. Requisitos previos

- Python 3.8 o superior
- Puerto 8000 libre para el backend

## 6. Instalación

```powershell
# 1. Crear entorno virtual
python -m venv .venv

# 2. Activar entorno virtual (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# 3. Instalar dependencias
pip install -r requirements.txt
```

## 7. Ejecución del backend

```powershell
uvicorn main:app --reload
```

La API quedará disponible en `http://127.0.0.1:8000`.

> ⚠️ El backend debe estar corriendo antes de abrir el frontend.

## 8. Ejecución del frontend

```powershell
python run_gui.py
```

## 9. Documentación de API

```
http://127.0.0.1:8000/docs
```

## 10. Funcionalidades principales

### Clientes

- Listar, buscar por DNI, crear, actualizar y eliminar clientes.
- Atributo `estado` (ACTIVO/INACTIVO).

### Servicios / Productos

- Listar, buscar por nombre (LIKE), crear, actualizar y eliminar servicios.
- Control de stock.

### Consultas

- Registro atómico (cabecera + detalles + descuento de stock).
- Validación de stock suficiente, incluyendo servicios repetidos.
- Historial de consultas.

## 11. Base de datos

SQLite nativo mediante `sqlite3`. El archivo `veterinaria.db` se crea automáticamente al iniciar el backend mediante `init_db()`. No se requiere una base inicial previa.

Tablas: `clientes`, `servicios`, `consultas`, `consulta_detalles`.

`PRAGMA foreign_keys = ON` activado en todas las conexiones.



```
























