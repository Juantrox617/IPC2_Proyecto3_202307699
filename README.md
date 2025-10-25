# Sistema de Gestión de Infraestructura en la Nube

## Información del Proyecto

**Estudiante:** Juan Carlos Humberto Reyes Chavarria  
**Carné:** 202307699  
**Curso:** Introducción a la Programación y Computación 2  
**Proyecto:** Proyecto 3 - API REST con comunicación XML

## Descripción

Sistema integral para la gestión de infraestructura en la nube desarrollado para **Tecnologías Chapinas S.A.** El sistema implementa una API REST basada en el protocolo HTTP con comunicación XML, siguiendo el paradigma de Programación Orientada a Objetos (POO).

## Arquitectura del Sistema

El proyecto está compuesto por dos componentes principales:

### Backend (Flask)
- **Puerto:** 5000
- **Framework:** Flask 3.0.0
- **Función:** Proporciona servicios API REST para todas las operaciones del sistema
- **Almacenamiento:** Datos en memoria (listas de Python)
- **Formato de datos:** XML

### Frontend (Django)
- **Puerto:** 8000
- **Framework:** Django 5.2.7
- **Función:** Interfaz web para usuarios
- **Comunicación:** Consume API del backend mediante HTTP

## Tecnologías Utilizadas

- **Python 3.x**
- **Flask 3.0.0** - Backend API REST
- **Django 5.2.7** - Frontend web
- **ReportLab 4.2.5** - Generación de reportes PDF
- **Requests 2.31.0** - Cliente HTTP
- **XML** - Formato de intercambio de datos
- **HTML5/CSS3** - Interfaces de usuario
- **JavaScript** - Interactividad en el frontend

## Estructura del Proyecto

```
IPC2_Proyecto3_202307699/
├── backend/
│   ├── app.py              # API Flask con todos los endpoints
│   └── requirements.txt    # Dependencias del backend
├── frontend/
│   ├── core/
│   │   ├── views.py        # Vistas Django
│   │   └── urls.py         # Rutas de la aplicación
│   ├── templates/          # Plantillas HTML
│   │   ├── index.html
│   │   ├── cargar_configuracion.html
│   │   ├── cargar_consumo.html
│   │   ├── consultar_datos.html
│   │   ├── crear_datos.html
│   │   ├── generar_factura.html
│   │   ├── factura_resultado.html
│   │   ├── reset_database.html
│   │   └── ayuda.html
│   ├── frontend/
│   │   ├── settings.py     # Configuración Django
│   │   └── urls.py         # URLs principales
│   ├── manage.py
│   └── requirements.txt    # Dependencias del frontend
├── documentacion/
│   ├── configuraciones2.xml
│   └── consumos2.xml
└── README.md
```

## Funcionalidades Principales

### 1. Carga de Configuraciones
- Permite cargar archivos XML con configuraciones de recursos para instancias
- Valida el formato XML y las reglas de negocio
- Endpoint: `POST /cargarConfiguraciones`

### 2. Carga de Consumos
- Registra el consumo de recursos por parte de los clientes
- Actualiza el estado de las instancias
- Endpoint: `POST /cargarConsumos`

### 3. Consulta de Datos
- Visualiza todos los datos del sistema:
  - Recursos disponibles
  - Categorías de configuraciones
  - Configuraciones creadas
  - Clientes registrados
  - Instancias activas/inactivas
- Endpoint: `GET /consultarDatos`

### 4. Creación de Datos
- Interfaz con pestañas para crear:
  - **Recursos:** Nombre, abreviatura, métrica, valor por hora
  - **Categorías:** Nombre, descripción, carga de trabajo
  - **Clientes:** NIT, nombre, usuario, clave, correo
- Endpoints: `POST /crearRecurso`, `/crearCategoria`, `/crearCliente`

### 5. Generación de Facturas
- Calcula facturas por cliente y rango de fechas
- Muestra detalle por instancia y recurso consumido
- Genera reportes PDF descargables
- Incluye cálculo de subtotales y total a pagar

### 6. Reset del Sistema
- Reinicia el sistema eliminando todos los datos
- Requiere confirmación del usuario
- Endpoint: `POST /reset`

## Modelos de Datos

### Recurso
- `id`: Identificador único
- `nombre`: Nombre del recurso
- `abreviatura`: Abreviatura
- `metrica`: Unidad de medida (GB, CPU, etc.)
- `valorXhora`: Costo por hora

### Categoria
- `id`: Identificador único
- `nombre`: Nombre de la categoría
- `descripcion`: Descripción
- `cargaTrabajo`: Tipo de carga (alta, media, baja)

### Configuracion
- `id`: Identificador único
- `nombre`: Nombre de la configuración
- `descripcion`: Descripción
- `categoria_id`: ID de la categoría
- `recursos`: Lista de recursos con cantidades

### Cliente
- `nit`: NIT del cliente (formato: 1234567-8)
- `nombre`: Nombre completo
- `usuario`: Usuario de acceso
- `clave`: Contraseña
- `correo`: Correo electrónico

### Instancia
- `id`: Identificador único
- `cliente_nit`: NIT del cliente propietario
- `nombre`: Nombre de la instancia
- `descripcion`: Descripción
- `configuracion_id`: ID de la configuración
- `fechaInicio`: Fecha de inicio (dd/mm/aaaa hh:mm)
- `fechaFinal`: Fecha de finalización (opcional)
- `estado`: activa/inactiva

## Validaciones Implementadas

El sistema implementa validaciones mediante expresiones regulares:

- **NIT:** `^\d{1,9}-[0-9K]$` - De 1 a 9 dígitos, guión, dígito verificador (0-9 o K)
- **Fecha:** `^\d{2}/\d{2}/\d{4}$` - Formato dd/mm/aaaa
- **Fecha y Hora:** `^\d{2}/\d{2}/\d{4} \d{2}:\d{2}$` - Formato dd/mm/aaaa hh:mm

## Instalación y Configuración

### Requisitos Previos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### 1. Instalar dependencias del Backend

```bash
cd backend
pip install -r requirements.txt
```

### 2. Instalar dependencias del Frontend

```bash
cd frontend
pip install -r requirements.txt
```

### 3. Ejecutar el Backend

```bash
cd backend
python app.py
```

El servidor Flask iniciará en `http://127.0.0.1:5000`

### 4. Ejecutar el Frontend

En otra terminal:

```bash
cd frontend
python manage.py runserver
```

El servidor Django iniciará en `http://127.0.0.1:8000`

## Endpoints de la API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/consultarDatos` | Consulta todos los datos del sistema |
| POST | `/cargarConfiguraciones` | Carga configuraciones desde XML |
| POST | `/cargarConsumos` | Carga consumos desde XML |
| POST | `/crearRecurso` | Crea un nuevo recurso |
| POST | `/crearCategoria` | Crea una nueva categoría |
| POST | `/crearCliente` | Crea un nuevo cliente |
| POST | `/crearInstancia` | Crea una nueva instancia |
| POST | `/reset` | Reinicia el sistema |

## Formato de Archivos XML

### Configuraciones XML
```xml
<configuraciones>
    <configuracion nombre="..." descripcion="..." categoria="...">
        <recursos>
            <recurso nombre="..." cantidad="..."/>
        </recursos>
    </configuracion>
</configuraciones>
```

### Consumos XML
```xml
<consumos>
    <consumo nitCliente="..." nombreInstancia="..." descripcion="..." configuracion="..." fechaInicio="..."/>
    <consumo nitCliente="..." nombreInstancia="..." fechaFinal="..."/>
</consumos>
```

## Uso del Sistema

1. **Iniciar ambos servidores** (backend y frontend)
2. **Acceder** a `http://127.0.0.1:8000`
3. **Cargar configuraciones** mediante archivo XML
4. **Cargar consumos** para registrar uso de instancias
5. **Consultar datos** para ver toda la información
6. **Crear datos** manualmente si es necesario
7. **Generar facturas** por cliente y rango de fechas
8. **Descargar PDF** de la factura generada

## Características Técnicas

### Seguridad
- Validación de datos en backend
- Protección CSRF en Django
- Validación de formatos mediante regex

### Rendimiento
- Almacenamiento en memoria para acceso rápido
- Procesamiento eficiente de XML
- Generación optimizada de PDFs

### Escalabilidad
- Arquitectura modular y desacoplada
- Fácil migración a base de datos persistente
- API REST preparada para múltiples clientes

## Desarrollo del Proyecto

El proyecto fue desarrollado en 4 fases:

1. **Fase 1:** Estructura básica del proyecto, modelos OOP, templates iniciales
2. **Fase 2:** Implementación completa del backend API y frontend básico
3. **Fase 3:** Frontend extendido con creación de datos y facturación
4. **Fase 4:** Generación de reportes PDF y documentación final

## Notas Importantes

- Los datos se almacenan en memoria, se pierden al reiniciar el servidor
- El sistema valida todos los datos antes de procesarlos
- Las facturas solo incluyen instancias activas
- Los archivos XML deben seguir el formato especificado

## Contacto

**Estudiante:** Juan Carlos Humberto Reyes Chavarria  
**Carné:** 202307699  
**Proyecto:** IPC2 - Proyecto 3

---

© 2025 Tecnologías Chapinas S.A. - Sistema de Gestión de Infraestructura en la Nube
