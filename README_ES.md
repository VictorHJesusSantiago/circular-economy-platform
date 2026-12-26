<div align="center">

**🌐 Choose Language / Selecione o Idioma / Elija el Idioma**

[![English](https://img.shields.io/badge/🇺🇸%20English-README.md-005CA5?style=for-the-badge)](README.md)&nbsp;&nbsp;&nbsp;[![Português](https://img.shields.io/badge/🇧🇷%20Português-README__PT.md-009C3B?style=for-the-badge)](README_PT.md)&nbsp;&nbsp;&nbsp;[![Español](https://img.shields.io/badge/🇪🇸%20Español-Actual-C60B1E?style=for-the-badge)](README_ES.md)

</div>

---

<div align="center">

<pre>
████ ███ ████ ████ █  █ █     ██  ████
█     █  █  █ █    █  █ █    █  █ █  █
█     █  ███  █    █  █ █    ████ ███ 
█     █  █ █  █    █  █ █    █  █ █ █ 
████ ███ █  █ ████ ████ ████ █  █ █  █
████ ████ ████ █  █ ████ █   █ █  █
█    █    █  █ ██ █ █  █ ██ ██  █ █
███  █    █  █ █ ██ █  █ █ █ █   █ 
█    █    █  █ █  █ █  █ █   █   █ 
████ ████ ████ █  █ ████ █   █   █ 
███  █     ██  █████ ████ ████ ████ █   █
█  █ █    █  █   █   █    █  █ █  █ ██ ██
███  █    ████   █   ███  █  █ ███  █ █ █
█    █    █  █   █   █    █  █ █ █  █   █
█    ████ █  █   █   █    ████ █  █ █   █
</pre>

**Inventario local de sostenibilidad, escenarios e informes trazables**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge)](https://www.python.org/)&nbsp;[![SQLite](https://img.shields.io/badge/SQLite-Local-003B57?style=for-the-badge)](https://sqlite.org/)&nbsp;[![Interfaz](https://img.shields.io/badge/Interfaz-HTML%20CSS%20JS-E34F26?style=for-the-badge)](#-stack-tecnol%C3%B3gico)

[![Pruebas](https://img.shields.io/badge/Pruebas-95%20aprobadas-2E7D32?style=for-the-badge)](#-pruebas-automatizadas)&nbsp;[![Paquetes](https://img.shields.io/badge/Paquetes%20de%20ejecuci%C3%B3n-Ninguno-4A5568?style=for-the-badge)](#-stack-tecnol%C3%B3gico)&nbsp;[![Red](https://img.shields.io/badge/Red-Solo%20loopback-1565C0?style=for-the-badge)](#-seguridad)

![Archivos propios](https://img.shields.io/badge/Archivos%20fuente-24-607D8B?style=flat-square)&nbsp;![L%C3%ADneas efectivas](https://img.shields.io/badge/L%C3%ADneas%20efectivas-4844-607D8B?style=flat-square)&nbsp;![Archivos sobre el m%C3%ADnimo](https://img.shields.io/badge/Archivos%20%3E%3D101%20l%C3%ADneas-24-2E7D32?style=flat-square)&nbsp;![Escala](https://img.shields.io/badge/Objetivo-24%2F1001%20no%20alcanzado-C62828?style=flat-square)

<br/>

> **Registre valores con contexto y calcule solo desde fuentes documentadas.**
> Mantenga diferenciados mediciones, estimaciones, simulaciones y datos ausentes.

</div>

---
## 📑 Tabla de Contenidos

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

<table>
<tr><td><strong>🏗️ Sistema</strong><br/><a href="#-visión-general">Visión general</a> ? <a href="#️-arquitectura-del-sistema">Arquitectura</a> ? <a href="#️-modelo-de-datos">Modelo de datos</a> ? <a href="#-flujos-del-sistema">Flujos</a></td><td><strong>💼 Negocio</strong><br/><a href="#-reglas-de-negocio">Reglas</a> ? <a href="#-requisitos-funcionales">Requisitos funcionales</a> ? <a href="#-requisitos-no-funcionales">Requisitos no funcionales</a></td></tr>
<tr><td><strong>📦 Módulos</strong><br/><a href="#-módulos-del-sistema">Módulos del sistema</a> ? <a href="#-estructura-del-proyecto">Estructura del proyecto</a></td><td><strong>📐 Diseño</strong><br/><a href="#️-stack-tecnológico">Stack tecnológico</a> ? <a href="#-patrones-de-diseño-aplicados">Patrones</a></td></tr>
<tr><td></td><td><strong>🔐 Seguridad &amp; Operaciones</strong><br/><a href="#-seguridad">Seguridad</a> &middot; <a href="#-instalación--ejecución">Instalación</a> &middot; <a href="#-pruebas-automatizadas">Pruebas</a> &middot; <a href="#-métricas--monitoreo">Métricas</a> &middot; <a href="#️-limitaciones-conocidas">Limitaciones</a> &middot; <a href="docs/FACTOR_REGISTER.md">Registro de factores</a> &middot; <a href="docs/DATA_DICTIONARY.md">Diccionario de datos</a></td></tr>
</table>

---

</details>

## 🌟 Visión General

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

Plataforma de Economía Circular es una aplicación local para registros de productos, proveedores, materiales, indicadores operativos, evidencias y metas. Combina una API HTTP JSON con una interfaz web en portugués y una base de datos SQLite persistente.

El informe JSON del producto incluye composición de materiales por unidad y análisis de calidad de indicadores. La interfaz compara escenarios simulados compatibles; la vigencia del factor se comprueba para el periodo de actividad.

La demostración recorre la configuración del producto, la atribución de materiales y proveedores, los indicadores de actividad, una cola de revisión de evidencias, un factor de emisiones versionado, un escenario y un informe JSON o CSV. Los elementos del escenario conservan la procedencia del factor y de la actividad para que se pueda inspeccionar la base de cada cálculo.

La aplicación no afirma ofrecer una evaluación completa del ciclo de vida del producto. Incluye un factor documentado para gas natural y no carga factores para electricidad, materiales, agua, transporte, residuos, uso del producto o fin de vida. Esas etapas sin cobertura aparecen como datos ausentes, en vez de emisiones supuestas iguales a cero. Los productos, proveedores, materiales, evidencias y cuentas son datos explícitamente sintéticos; una evidencia sintética inicial no puede respaldar una afirmación de medición.


### 🎯 Objetivos del Sistema

| Objetivo | Descripción |
|---|---|
| 🏢 Límite organizativo | Persistir organizaciones y centros operativos. |
| 📦 Composición del producto | Vincular materiales, cantidades, proveedores y origen declarado. |
| 🧾 Actividad trazable | Exigir periodo, unidad, origen, método, versión y calidad. |
| 🔎 Revisión de evidencias | Permitir una revisión independiente de la referencia enviada. |
| 🧮 Cálculo con fuente | Multiplicar solo actividades compatibles por factores documentados. |
| 📤 Informe exportable | Conservar procedencia y brechas en JSON y CSV seguro. |
| 📏 Transparencia de auditoría | Informar 24 archivos válidos y que no se alcanzaron 1.001. |


---

</details>
## 🏗️ Arquitectura del Sistema

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

El servidor utiliza la biblioteca estándar de Python. Solo se enlaza a loopback, sirve archivos estáticos, aplica controles de sesión y CSRF, valida cuerpos JSON, delega operaciones en la capa de servicios y persiste escrituras mediante transacciones SQLite.

### Diagrama de módulos

```mermaid
flowchart TB
  subgraph Browser[Navegador en la misma máquina]
    UI["HTML CSS JavaScript\nInterfaz adaptable"]
    FORMS["Formularios validados\nDescargas de informes"]
  end
  subgraph LocalApp[Aplicación Python local]
    HTTP["Servidor HTTP con hilos\nLímites y cabeceras"]
    AUTH["Sesión y CSRF\nAutorización por rol"]
    API["Rutas JSON\nDatos validados"]
    DOMAIN["domain.py y services.py\nReglas y cálculos"]
    REPORT["reporting.py\nSerializadores JSON y CSV"]
  end
  subgraph LocalData[Datos locales persistentes]
    DB[(Base SQLite)]
    LOG["change_log\nActor y cambio"]
    FACTOR["emission_factors\nVersión y fuente"]
  end
  UI --> HTTP
  FORMS --> API
  HTTP --> AUTH --> API
  API --> DOMAIN
  DOMAIN --> DB
  DOMAIN --> FACTOR
  API --> REPORT
  DB --> LOG
  REPORT --> UI
  style Browser fill:#1e3a5f,stroke:#1e3a5f,color:#fff
  style LocalApp fill:#1a3a1a,stroke:#1a3a1a,color:#fff
  style LocalData fill:#3a1a1a,stroke:#3a1a1a,color:#fff
  style DOMAIN fill:#3a2a1a,stroke:#3a2a1a,color:#fff
  style REPORT fill:#2a1a3a,stroke:#2a1a3a,color:#fff
```

### Capas de arquitectura

```mermaid
flowchart LR
  subgraph Presentation[Presentación]
    P1[Formularios HTML]
    P3[Cliente API del navegador]
  end
  subgraph Application[Aplicación]
    A1[Rutas HTTP]
    A2[Autenticación y permisos]
  end
  subgraph Domain[Dominio]
    A3[Servicios de dominio]
    A4[Exportación de informes]
  end
  subgraph Storage[Persistencia]
    S1[Esquema SQLite]
  end
  P1 --> P3 --> A1 --> A2 --> A3 --> S1
  A3 --> S2
  A3 --> S3
  A4 --> P3
  style Presentation fill:#1565C0,stroke:#1565C0,color:#fff
  style Application fill:#2E7D32,stroke:#2E7D32,color:#fff
  style Domain fill:#6A1B9A,stroke:#6A1B9A,color:#fff
  style Storage fill:#BF360C,stroke:#BF360C,color:#fff
```

---

</details>
## 🛠️ Stack Tecnológico

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

<table>
<thead><tr><th>Capa</th><th>Tecnología</th><th>Versión</th><th>Uso</th></tr></thead>
<tbody>
<tr><td rowspan="3">Servidor</td><td>Python</td><td>3.10+ (probado en 3.14.4)</td><td>HTTP, validación y servicios de dominio</td></tr>
<tr><td>SQLite</td><td>3.50.4 (probado)</td><td>Persistencia local transaccional</td></tr>
<tr><td>Biblioteca estándar Python</td><td>Incluida</td><td>Sesiones, hashes, JSON, CSV y HTTP</td></tr>
<tr><td rowspan="2">Interfaz</td><td>HTML5 y CSS</td><td>Estándar web</td><td>Interfaz adaptable y formularios accesibles</td></tr>
<tr><td>JavaScript sin framework</td><td>Módulos ES</td><td>Cliente API, representación y descargas</td></tr>
<tr><td rowspan="2">Verificación</td><td>Python unittest</td><td>132 pruebas</td><td>Dominio, persistencia, HTTP e informes</td></tr>
<tr><td>Node.js</td><td>24.15.0 (sintaxis)</td><td>Comprobación sintáctica del script web</td></tr>
<tr><td>Datos ambientales</td><td>Factor de conversión del Reino Unido</td><td>Edición 2026</td><td>Un ejemplo documentado de gas natural</td></tr>
</tbody>
</table>

No se requieren paquetes Python o JavaScript de terceros en ejecución. Los archivos web se sirven directamente, sin bundler, transpilador ni fuente remota.

---

</details>
## 🎨 Patrones de Diseño Aplicados

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

| Patrón | Dónde | Justificación |
|---|---|---|
| Servicios por capas | Mantener HTTP fuera de las reglas de negocio | `app.py`, `services.py`, `domain.py` |
| Repositorio mediante frontera SQL | Concentrar el estado persistente en un adaptador local | `database.py` y consultas de servicio |
| Unidad de trabajo | Confirmar juntos un cambio de negocio y su historial | `database.transaction` |
| Política explícita de roles | Centralizar autorización por ruta | Controles de `app.py` y resolución en `auth.py` |
| Snapshot de procedencia | Preservar entradas de actividad y factor para informes futuros | Elementos de escenario en `services.py` |
| Datos de referencia versionados | Mantener localizables las publicaciones de factores | `emission_factors` y `seed.py` |
| Revisión independiente | Impedir que quien envió apruebe su propia evidencia | Regla de revisión del servicio |
| Serialización por estrategia | Exportar el mismo informe como JSON o CSV | `reporting.py` |
| Validación fail-closed | Rechazar unidades, fechas y roles no admitidos | Validadores de `domain.py` |
| Mejora progresiva | Usar formularios y botones estándar sin framework | `static/index.html`, `static/app.js` |

---

</details>
## 📁 Estructura del Proyecto

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

```text
📂 circular-economy-platform/ # Aplicación local completa
├── 📄 app.py # API HTTP y recursos estáticos en loopback
├── 📄 auth.py # Contraseñas, sesiones, roles y CSRF
├── 📄 database.py # Esquema SQLite, conexiones y transacciones
├── 📄 domain.py # Validación y errores de dominio
├── 📄 reporting.py # Exportaciones JSON y CSV con procedencia
├── 📄 seed.py # Datos sintéticos y factor documentado
├── 📄 services.py # Productos, indicadores, evidencias y escenarios
├── 📄 PLAN_PROGRESS.md # Etapas, verificaciones y cifras de escala
├── 📄 .gitignore # Base local, caché y salida de auditoría
├── 📂 docs/ # Referencias de datos y factores
│   ├── 📄 DATA_DICTIONARY.md # Entidades, procedencia y retención
│   └── 📄 FACTOR_REGISTER.md # Fuente, alcance, incertidumbre y versiones
├── 📂 reports/ # Salida reproducible generada
│   └── 📄 SCALE_AUDIT.tsv # Clasificación de líneas por archivo
├── 📂 static/ # Interfaz sin etapa de build
│   ├── 📄 app.js # Solicitudes, formularios y renderizado seguro
│   ├── 📄 index.html # Navegación, formularios e informes
│   └── 📄 styles.css # Diseño adaptable y foco visible
├── 📂 tests/ # Pruebas unitarias y de flujo HTTP
│   ├── 📄 test_auth.py # Contraseñas y sesiones
│   ├── 📄 test_domain.py # Validación de entradas y políticas
│   ├── 📄 test_http_flow.py # Autorización y descargas locales
│   ├── 📄 test_persistence.py # Esquema, seed y transacciones
│   ├── 📄 test_reporting.py # Procedencia y exportación
│   ├── 📄 test_scale_audit.py # Lexer e inventario de escala
│   └── 📄 test_services.py # Operaciones de servicios de dominio
├── 📂 tools/ # Utilidades propias de desarrollo
│   └── 📄 audit_scale.py # Auditoría de líneas efectivas
├── 📄 README.md # Guía del proyecto en inglés
├── 📄 README_PT.md # Guía del proyecto en portugués
└── 📄 README_ES.md # Guía del proyecto en español
```

---

</details>
## 📦 Módulos del Sistema

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

### Servidor HTTP e interfaz web

app.py publica la API local; static/ contiene la interfaz utilizable.

| Responsabilidades | API o parámetros |
|---|---|
| Servir archivos, rutas JSON, inicio de sesión y descargas | HTTP local en el puerto 8000; cuerpo limitado a 1 MiB |

---

### Autenticación y autorización

auth.py deriva contraseñas y resuelve sesiones breves del navegador.

| Responsabilidades | API o parámetros |
|---|---|
| Hash PBKDF2, digests de token, CSRF, roles y revocación | Cinco roles; sesión de ocho horas; revisión independiente |

---

### Persistencia SQLite

database.py mantiene el esquema, las conexiones y las transacciones.

| Responsabilidades | API o parámetros |
|---|---|
| Restringir claves y guardar eventos de dominio atómicamente | user_version; WAL; ruta local configurable |

---

### Validación de dominio

domain.py valida valores antes de las operaciones de negocio.

| Responsabilidades | API o parámetros |
|---|---|
| Comprobar unidades, fechas, calidad, texto, roles y booleanos | Valores incompatibles devuelven errores de dominio |

---

### Servicios de datos de sostenibilidad

services.py implementa flujos de organización, centro, producto, proveedor, material, indicador, meta y certificado.

| Responsabilidades | API o parámetros |
|---|---|
| Guardar relaciones, validar propiedad y registrar historial | Cada indicador requiere valor, unidad, periodo, origen, método, versión y calidad |

---

### Registro de factores y datos de demostración

seed.py carga registros sintéticos y una versión de factor citada.

| Responsabilidades | API o parámetros |
|---|---|
| Crear cuentas, organización, proveedores, materiales, evidencia y factor | Gas natural británico 2026; alcance en docs/FACTOR_REGISTER.md |

---

### Revisión de evidencias

La revisión de evidencias y el estado de certificados se implementan en services.py.

| Responsabilidades | API o parámetros |
|---|---|
| Enviar referencias, revisar con otra persona y derivar estado | Rol revisor, decisión, nota, vigencia y evidencia no demo |

---

### Cálculo de escenarios

services.py guarda un snapshot de procedencia por actividad seleccionada.

| Responsabilidades | API o parámetros |
|---|---|
| Multiplicar actividad compatible por el factor y enumerar brechas | IDs explícitos; mismo producto y periodo; unidades compatibles |

---

### Generación de informes

reporting.py serializa productos y escenarios para descarga local.

| Responsabilidades | API o parámetros |
|---|---|
| Conservar procedencia y generar JSON o CSV seguro | format=json o format=csv; etapas ausentes siguen visibles |

---

### Auditoría de escala y pruebas

tools/audit_scale.py enumera fuentes propias; tests/ verifica los flujos.

| Responsabilidades | API o parámetros |
|---|---|
| Contar líneas efectivas y enumerar archivos cortos | 101 líneas por archivo y 1.001 archivos válidos |

---

</details>

## 💼 Reglas de Negocio

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

### Reglas de organización y producto

| # | Regla | Aplicación |
|---|---|---|
| RN-01 | Cada producto pertenece a una organización | Clave foránea y validación del servicio |
| RN-02 | Cada instalación pertenece a una organización | Clave foránea y validación del servicio |
| RN-03 | Cada fila de material vincula producto, material y proveedor | Identificadores obligatorios y restricciones relacionales |
| RN-04 | El proveedor pertenece a la organización del producto | Comprobación de propiedad del servicio |
| RN-05 | La declaración de origen es explícita y está vinculada a la fila de material | Creación transaccional |
| RN-06 | El contenido reciclado debe estar entre 0 y 100 por ciento | Comprobaciones de dominio y base |

### Reglas de indicadores y factores

| # | Regla | Aplicación |
|---|---|---|
| RN-07 | Cada indicador informa valor, unidad, periodo, origen, método, versión y calidad | Campos obligatorios del dominio |
| RN-08 | La fecha inicial no puede ser posterior a la fecha final | Validación de fecha ISO |
| RN-09 | El factor vinculado requiere categoría de actividad y unidad de denominador compatibles | Validación del servicio |
| RN-10 | La versión del factor se conserva en el indicador y en el escenario | Clave foránea y snapshot de procedencia |
| RN-11 | Un factor ausente no se sustituye por uno supuesto | Recopilación de brechas del escenario |
| RN-12 | Una etapa del ciclo de vida ausente no se convierte en cero | Lista de datos ausentes del informe |
| RN-13 | No se combinan periodos distintos en un mismo escenario | Validación del periodo del escenario |
| RN-14 | El escenario es simulado independientemente de la calidad de las entradas | Contrato de salida del escenario |

### Reglas de evidencia y certificación

| # | Regla | Aplicación |
|---|---|---|
| RN-15 | Quien envió una evidencia no puede decidir sobre ella | Comprobación de identidad del revisor |
| RN-16 | Solo los roles de gerente y revisor pueden decidir la revisión | Política de roles |
| RN-17 | Una evidencia sintética de demostración no respalda un indicador medido | Tipo de evidencia y control de referencia |
| RN-18 | Un certificado es válido solo con evidencia aprobada no demo y fecha vigente | Derivación del estado |
| RN-19 | Una referencia o hash declarado no equivale a un archivo verificado de forma independiente | Texto del informe y modelo de datos |

---

</details>

## ✅ Requisitos Funcionales

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

| ID | Requisito | Prioridad | Estado |
|---|---|---|---|
| RF-01 | Crear y listar organizaciones | 🔴 Alta | ✅ Implementado |
| RF-02 | Crear y listar instalaciones asociadas a una organización | 🔴 Alta | ✅ Implementado |
| RF-03 | Crear producto con límite declarado | 🔴 Alta | ✅ Implementado |
| RF-04 | Crear proveedores y materiales | 🔴 Alta | ✅ Implementado |
| RF-05 | Asociar materiales y proveedores a un producto | 🔴 Alta | ✅ Implementado |
| RF-06 | Registrar la declaración de origen y país del proveedor | 🔴 Alta | ✅ Implementado |
| RF-07 | Listar factores versionados con metadatos de fuente | 🔴 Alta | ✅ Implementado |
| RF-08 | Crear indicadores en las categorías disponibles | 🔴 Alta | ✅ Implementado |
| RF-09 | Exigir unidad, periodo, origen, método, versión y calidad del indicador | 🟡 Media | ✅ Implementado |
| RF-10 | Exigir evidencia independiente aprobada para una afirmación medida | 🟡 Media | ✅ Implementado |
| RF-11 | Enviar referencias de evidencia a revisión | 🟡 Media | ✅ Implementado |
| RF-12 | Aprobar o rechazar evidencias con nota y actor | 🟡 Media | ✅ Implementado |
| RF-13 | Registrar certificaciones con alcance, fechas y evidencia | 🟡 Media | ✅ Implementado |
| RF-14 | Registrar metas organizativas o de producto | 🟡 Media | ✅ Implementado |
| RF-15 | Seleccionar actividades del escenario de forma explícita | 🟡 Media | ✅ Implementado |
| RF-16 | Rechazar unidades incompatibles o mezcla de periodos | 🟡 Media | ✅ Implementado |
| RF-17 | Marcar como brechas etapas del ciclo de vida no cubiertas | 🟡 Media | ✅ Implementado |
| RF-18 | Generar informes JSON de producto y escenario | 🟡 Media | ✅ Implementado |
| RF-19 | Generar CSV seguro para hojas de cálculo | 🟢 Baja | ✅ Implementado |
| RF-20 | Aplicar inicio de sesión, roles, sesión, CSRF y cierre | 🟢 Baja | ✅ Implementado |
| RF-21 | Guardar cambios de dominio e historial en SQLite | 🟢 Baja | ✅ Implementado |
| RF-22 | Reproducir auditoría del umbral de archivos fuente | 🟢 Baja | ⚠️ Parcial |

---

</details>
## ⚡ Requisitos No Funcionales

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

| ID | Categoría | Requisito | Objetivo |
|---|---|---|---|
| RNF-01 | 📍 Operación | Operación local | No se requiere servicio externo para ejecutar la aplicación |
| RNF-02 | 💾 Fiabilidad | Registros duraderos | SQLite con claves foráneas y versión de esquema |
| RNF-03 | 🔒 Integridad | Actualizaciones atómicas | Las escrituras relacionadas usan transacciones |
| RNF-04 | 🔒 Seguridad | Almacenamiento de contraseñas | PBKDF2-HMAC-SHA256 con salt aleatorio por usuario |
| RNF-05 | 🔒 Seguridad | Almacenamiento de tokens | Sesión y CSRF se guardan como digests SHA-256 |
| RNF-06 | 🔒 Seguridad | Integridad de solicitudes | Las rutas de cambio requieren token CSRF coincidente |
| RNF-07 | 🔒 Seguridad | Autorización por rol | Las rutas del servidor verifican el rol autenticado |
| RNF-08 | 🛡 Seguridad | Límite de entrada | El cuerpo JSON está limitado a 1 MiB |
| RNF-09 | 🌐 Red | Exposición local | Servidor en loopback con control de origen y host |
| RNF-10 | 🔒 Seguridad | Salida del navegador | Las cadenas se representan como texto, no como HTML |
| RNF-11 | 📤 Exportación | Seguridad de exportación | CSV escapa valores que empiezan con marcadores de fórmula y emite BOM UTF-8 |
| RNF-12 | ♿ Accesibilidad | Accesibilidad | Etiquetas, formularios semánticos, foco visible y regiones de estado |
| RNF-13 | 📱 Usabilidad | Diseño adaptable | CSS ajusta formularios, tablas y navegación a pantallas estrechas |
| RNF-14 | 🧪 Pruebas | Reproducibilidad | Pruebas estándar usan bases temporales aisladas |
| RNF-15 | 🔎 Trazabilidad | Trazabilidad | Los elementos conservan snapshots de factor, actividad, método, periodo y fuente |

---

</details>
## 🗄️ Modelo de Datos

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

### Arquitectura de Pruebas

```mermaid
erDiagram
  ORGANIZATIONS {
    int id PK "Clave primaria"
    string name "Organizacion registrada"
    string country_code "Pais ISO"
  }
  PRODUCTS {
    int id PK "Clave primaria"
    int organization_id FK "Organizacion propietaria"
    string lifecycle_boundary "Alcance declarado"
  }
  EMISSION_FACTORS {
    int id PK "Clave primaria"
    string factor_key "Identificador estable"
    string version "Edicion publicada"
    float value "Valor numerico publicado"
    string source_url "Referencia de fuente publica"
  }
  INDICATORS {
    int id PK "Clave primaria"
    float value "Actividad o valor comunicado"
    string unit "Unidad explicita"
    string period_start "Fecha inicial inclusiva"
    string period_end "Fecha final inclusiva"
    string quality "Medido estimado simulado"
  }
  EVIDENCE {
    int id PK "Clave primaria"
    string reference "Ubicacion indicada por el usuario"
    string status "Pendiente aprobada o rechazada"
    int submitted_by FK "Usuario remitente"
  }
  SCENARIOS {
    int id PK "Clave primaria"
    int product_id FK "Limite del producto"
    float total_value "Resultado simulado"
    string missing_data_json "Etapas sin cobertura"
  }
  SCENARIO_ITEMS {
    int id PK "Clave primaria"
    int scenario_id FK "Escenario principal"
    int indicator_id FK "Actividad seleccionada"
    int factor_id FK "Factor versionado"
    string provenance_json "Snapshot del calculo"
  }
  ORGANIZATIONS ||--o{ FACILITIES : incluye
  ORGANIZATIONS ||--o{ PRODUCTS : posee
  ORGANIZATIONS ||--o{ SUPPLIERS : registra
  PRODUCTS ||--o{ PRODUCT_MATERIALS : contiene
  MATERIALS ||--o{ PRODUCT_MATERIALS : describe
  SUPPLIERS ||--o{ PRODUCT_MATERIALS : suministra
  PRODUCT_MATERIALS ||--|| ORIGIN_DECLARATIONS : declara
  PRODUCTS ||--o{ INDICATORS : delimita
  FACILITIES ||--o{ INDICATORS : mide
  EMISSION_FACTORS ||--o{ INDICATORS : contextualiza
  EVIDENCE ||--o{ INDICATORS : respalda
  PRODUCTS ||--o{ SCENARIOS : simula
  SCENARIOS ||--o{ SCENARIO_ITEMS : contiene
  INDICATORS ||--o{ SCENARIO_ITEMS : alimenta
  EMISSION_FACTORS ||--o{ SCENARIO_ITEMS : registra
  USERS ||--o{ SESSIONS : inicia
  USERS ||--o{ CHANGE_LOG : modifica
  EVIDENCE ||--o{ CERTIFICATIONS : respalda
  ORGANIZATIONS ||--o{ GOALS : define
```

| Entidad | Responsabilidad principal | Vínculos importantes |
|---|---|---|
| `organizations` | Nombre y límite nacional de la organización | Instalaciones, productos, proveedores, metas |
| `facilities` | Centro operativo y región | Organización, indicadores |
| `products` | Identidad y límite del producto | Organización, materiales, indicadores, escenarios |
| `materials` | Categoría, unidad base y proporción reciclada | Asociaciones de material del producto |
| `suppliers` | Identidad y país del proveedor | Organización y filas de material |
| `origin_declarations` | País, proveedor, material, estado y origen | Asociación de material y evidencia |
| `emission_factors` | Valor publicado y metadatos completos de versión | Indicadores y snapshots de escenarios |
| `indicators` | Actividad o valor ambiental con periodo | Organización, producto, centro, factor, evidencia |
| `evidence` | Referencia, checksum opcional, autor y decisión | Indicadores, orígenes y certificaciones |
| `certifications` | Emisor, alcance, fechas y estado según evidencia | Producto o proveedor |
| `goals` | Base, objetivo, unidad, método y fecha | Organización y producto opcional |
| `scenarios` | Total simulado, integridad y datos ausentes | Producto y elementos del escenario |
| `scenario_items` | Cálculo de actividad con snapshot de origen | Escenario, indicador y factor |
| `users` y `sessions` | Rol, digest de contraseña y sesión opaca con caducidad | Eventos y sesiones web activas |
| `change_log` | Actor e historial duradero de cambios | Usuario y referencia de entidad |

### Campos de procedencia del indicador

El contrato del indicador incluye `value`, `unit`, `period_start`, `period_end`, `origin`, `method`, `factor_version`, `quality` e identificadores opcionales de organización, centro, producto, factor y evidencia. `quality` puede ser `measured`, `estimated` o `simulated`.

Cuando un factor no aplica, la versión se indica explícitamente como `not-applicable` o `unknown`. El sistema no infiere conversiones de unidades. La explicación completa de las tablas y columnas está en [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).

---

</details>

## 🔄 Flujos del Sistema

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

### Alta del producto y origen

```mermaid
sequenceDiagram
  autonumber
  actor Analista as 👤 Analista
  participant UI as Interfaz web
  participant API as API local
  participant DB as SQLite
  Analista->>UI: Envía producto y límite
  UI->>API: POST autenticado con CSRF
  API->>API: Valida rol, campos y organización
  API->>DB: Guarda producto y evento de cambio
  DB-->>API: Confirma identificador del registro
  Analista->>UI: Selecciona proveedor y cantidad
  UI->>API: Envía asociación de material
  API->>DB: Guarda asociación y declaración de origen
  API-->>UI: Devuelve composición vinculada
```

### Revisión de evidencia

```mermaid
sequenceDiagram
  autonumber
  actor Autor as 👤 Autor
  actor Revisor as 🧾 Revisor
  participant API as Servicio de evidencias
  participant DB as SQLite
  Autor->>API: Envía referencia de la fuente
  API->>DB: Guarda evidencia pendiente y evento
  Revisor->>API: Aprueba o rechaza con una nota
  API->>API: Comprueba rol y autor diferente
  API->>DB: Guarda decisión e historial de revisión
  API-->>Revisor: Devuelve estado de revisión
  Autor->>API: Crea indicador medido
  API->>API: Exige evidencia aprobada no demo
```

### Escenario con factor e informe

```mermaid
flowchart TD
  ACTIVITY[Actividad seleccionada del mismo periodo]
  FACTOR[Factor versionado compatible]
  CALC[Actividad multiplicada por el factor]
  TRACE[Snapshot de fuente y calidad guardados]
  GAP[Etapas sin soporte listadas como ausentes]
  EXPORT[Informe JSON o CSV seguro]
  ACTIVITY --> CALC
  FACTOR --> CALC
  CALC --> TRACE --> EXPORT
  GAP --> EXPORT
```

### Ciclo de estado del escenario

```mermaid
stateDiagram-v2
  [*] --> Borrador: IDs de actividad seleccionados
  Borrador --> Validado: mismo periodo y unidades compatibles
  Validado --> Calculado: factor documentado encontrado
  Calculado --> Guardado: snapshot de procedencia confirmado
  Borrador --> Incompleto: falta factor o actividad
  Incompleto --> Guardado: las brechas siguen explícitas
  Guardado --> [*]: informe exportado
```

---

</details>
## 🔐 Seguridad

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

### Controles Implementados

| Control | Implementación | Efecto |
|---|---|---|
| Hash de contraseña | PBKDF2-HMAC-SHA256 con 310.000 iteraciones y salt aleatorio | Contraseñas demo son fixtures públicas |
| Sesión opaca | Token aleatorio del navegador; solo se guarda su digest | La sesión dura ocho horas |
| CSRF | Las rutas de cambio comparan el digest del token | El navegador envía el token en una cabecera |
| Autorización por rol | Las listas permitidas se verifican en el servidor | La visibilidad de la interfaz no autoriza acciones |
| Evidencia independiente | El remitente no puede decidir su propia evidencia | Se requiere rol de gerente o revisor |
| Protección sintética | La evidencia demo no respalda valores medidos | Aprobar no cambia esta regla |
| Protección de solicitudes | Límite de 1 MiB y controles de origen y host | Servidor limitado a loopback |
| Salida del navegador | Los valores dinámicos se insertan como texto | No hay librerías JavaScript externas |
| Seguridad CSV | Se escapan celdas que empiezan con marcadores de fórmula | CSV sigue siendo una exportación de datos |
| Historial de cambios | Se registran actor y operación | Se excluyen evidencia y secretos |

### Limitaciones de Seguridad Conocidas

> [!WARNING]
> Este servidor es una demostración limitada a loopback. No lo exponga a redes no confiables ni cargue evidencias reguladas reales en la base de ejemplo.

| Limitación | Riesgo | Mitigación |
|---|---|---|
| Sin cifrado en reposo | Una copia de la base puede revelar registros locales | Restrinja el acceso al archivo y cifre el disco del host. |
| Sin aislamiento por organización | Las cuentas locales comparten un espacio | Use bases aisladas hasta implementar autorización organizativa. |
| Contraseñas demo públicas | El código permite acceder a las cuentas sembradas | Elimine o cambie las cuentas demo antes de usar datos reales. |
| Sin MFA ni recuperación de contraseña | El ciclo de cuenta no está listo para producción | Integre un proveedor de identidad revisado antes del despliegue. |
| Evidencias no se abren ni verifican por hash | Referencias y digests declarados no tienen verificación independiente | Verifique archivos en un repositorio externo confiable. |
| Sin TLS remoto | El transporte no está protegido para uso por red | Mantenga loopback o use TLS en un despliegue revisado. |
| Historial sin archivo a prueba de manipulación | Un administrador local puede alterar la base | Exporte y proteja el historial mediante un control externo. |

---

</details>
## 🚀 Instalación & Ejecución

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

### Prerrequisitos

- Python 3.10 o posterior.
- Navegador actual con JavaScript habilitado.
- Node.js solo para la comprobación sintáctica opcional.
- No se requiere conexión de red ni descarga de paquetes en ejecución.

### Build

No hay compilación web separada ni instalación de paquetes de terceros. Estos comandos compilan Python y revisan la sintaxis del cliente del navegador:

```powershell
# Compilar la aplicación y los módulos de pruebas
python -m compileall -q app.py auth.py database.py domain.py reporting.py seed.py services.py tests tools
# Revisar la sintaxis JavaScript si Node.js está instalado
node --check static/app.js
```

### Ejecución

### Iniciar en Windows PowerShell

```powershell
cd C:\Users\victo\Documents\projects_github\circular-economy-platform
python --version
python app.py
```

Abra `http://127.0.0.1:8000/` en un navegador de la misma máquina. En el primer inicio, la aplicación crea `data/circular_economy.sqlite3` e inserta cuentas sintéticas, organización de ejemplo, evidencia sintética pendiente y el factor documentado. Detenga el servidor con `Ctrl+C` en la terminal.

### Iniciar en macOS o Linux

```sh
cd /path/to/projects_github/circular-economy-platform
python3 --version
python3 app.py
```

El servidor se enlaza a `127.0.0.1:8000`. Para cambiar el puerto local, revise las constantes de `app.py` y modifíquelas de forma deliberada. No cambie el host a `0.0.0.0` para una publicación sin revisión.

### Cuentas de demostración

| Usuario | Rol | Contraseña sintética |
|---|---|---|
| `demo.admin` | Administrador | `CircularDemo!2026` |
| `demo.manager` | Gerente de sostenibilidad | `ManagerDemo!2026` |
| `demo.reviewer` | Revisor de evidencias | `ReviewerDemo!2026` |
| `demo.analyst` | Analista | `AnalystDemo!2026` |
| `demo.viewer` | Solo lectura | `ViewerDemo!2026` |

Estas credenciales son públicas y sintéticas, no secretos. No las reutilice ni almacene datos empresariales reales en esta base de ejemplo.

| Destino o script | Comando | Propósito |
|---|---|---|
| Aplicación local | `python app.py` | Iniciar la interfaz y API JSON en loopback. |
| Pruebas unitarias y HTTP | `python -m unittest discover -s tests -v` | Ejecutar todas las pruebas aisladas. |
| Inventario de escala | `python tools/audit_scale.py --output reports/SCALE_AUDIT.tsv` | Escribir una auditoría reproducible por archivo. |
| Ruta de base | `CIRCULAR_ECONOMY_DB=<path>` | Seleccionar una base SQLite local. |

| Configuración de build | Valor |
|---|---|
| Bundler web | Ninguno |
| Dependencias Python en ejecución | Solo biblioteca estándar |
| Directorio de recursos estáticos | `static/` |
| Dirección predeterminada | `127.0.0.1:8000` |

---

</details>
## 🧪 Pruebas Automatizadas

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

```mermaid
flowchart TB
  T1[Pruebas de validación de dominio]
  T2[Pruebas de autenticación y autorización]
  T3[Pruebas de persistencia SQLite]
  T4[Pruebas de flujos de servicio]
  T5[Pruebas HTTP de extremo a extremo]
  T6[Pruebas de informes JSON y CSV]
  T7[Pruebas del auditor de escala]
  RUN[Descubrimiento de pruebas Python]
  T1 --> RUN
  T2 --> RUN
  T3 --> RUN
  T4 --> RUN
  T5 --> RUN
  T6 --> RUN
  T7 --> RUN
```

| Módulo de prueba | Cobertura principal |
|---|---|
| `tests/test_domain.py` | Valores, unidades, periodos, roles, calidad y rechazo de entradas |
| `tests/test_auth.py` | Hash de contraseña, caducidad, CSRF, cierre y revocación de sesión |
| `tests/test_persistence.py` | Esquema, repetición del seed, relaciones y transacciones |
| `tests/test_services.py` | Productos, materiales, revisión, indicadores, metas y escenarios |
| `tests/test_http_flow.py` | Inicio de sesión, autorización, CSRF, validación, descargas y errores |
| `tests/test_reporting.py` | Procedencia, snapshots, datos ausentes, JSON y CSV seguro |
| `tests/test_scale_audit.py` | Reglas de líneas efectivas, exclusiones e inventario del informe |

### Ejecutar las Pruebas

```powershell
python -m unittest discover -s tests -v
python -m compileall -q app.py auth.py database.py domain.py reporting.py seed.py services.py tests tools
node --check static/app.js
python tools/audit_scale.py --output reports/SCALE_AUDIT.tsv
```

Node es opcional; si no está instalado, omita su comprobación. La aplicación no tiene una etapa de build separada. La compilación de bytecode Python verifica la sintaxis y solo escribe caché ignorada.

| Comprobación manual | Resultado esperado |
|---|---|
| Iniciar sesión como analista sintético | El espacio abre con permisos de analista. |
| Crear producto, proveedor y material | La composición y el origen se guardan. |
| Enviar evidencia y revisar desde otra cuenta | La decisión y el actor aparecen en el historial. |
| Añadir actividad compatible con un factor | El indicador muestra periodo, método, versión y calidad. |
| Guardar escenario con etapas sin cobertura | El resultado sigue simulado y las brechas siguen visibles. |
| Exportar JSON y CSV | Los informes conservan procedencia y seguridad de celdas. |

---

</details>
## 📊 Métricas & Monitoreo

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

No hay un recolector externo de telemetría. La revisión operativa utiliza la base, las respuestas de la aplicación, la salida de pruebas, los registros de escenarios y la auditoría reproducible del código fuente.

### Señales en ejecución

| Señal | Fuente | Interpretación |
|---|---|---|
| Estado HTTP y error estructurado | Respuesta de la API | Resultado de solicitud y fallo de validación |
| Número de eventos | Tabla `change_log` | Actividad de cambios registrada |
| Estado de revisión | `evidence.status` | Situación pendiente, aprobada o rechazada |
| Calidad del indicador | `indicators.quality` | Etiqueta medida, estimada o simulada |
| Integridad del escenario | Campos guardados del escenario | Indica si siguen existiendo brechas conocidas |
| Procedencia del elemento | `scenario_items` | Factor, actividad y método utilizados |
| Metadatos de versión del factor | `emission_factors` | Fuente, fecha, periodo, geografía y unidad |
| Revisión del esquema | `PRAGMA user_version` | Revisión de la base instalada |
| Resumen de pruebas | Salida de `unittest` | Verificación automática del comportamiento |
| Auditoría de archivos fuente | `tools/audit_scale.py` | Umbrales de líneas y total del proyecto |

### Métricas del código

| Medida de auditoría | Valor verificado |
|---|---:|
| Archivos propios de código, pruebas y scripts examinados | 24 |
| Líneas efectivas de código en esos archivos | 4.844 |
| Archivos con al menos 101 líneas efectivas | 24 |
| Archivos con menos de 101 líneas efectivas | 0 |
| Número solicitado de archivos válidos | 1.001 |
| Umbral solicitado | No alcanzado |

Las líneas efectivas excluyen líneas vacías y comentarios; la herramienta también excluye docstrings Python y elementos que no son ejecutables. La documentación, configuración, bases, salidas generadas, cachés, dependencias y artefactos de build no se incluyen.

### Comandos de diagnóstico

```powershell
# Consultar la sesión y el estado de autenticación
Invoke-RestMethod http://127.0.0.1:8000/api/session
# Regenerar auditoría después de cambios de código
python tools/audit_scale.py --output reports/SCALE_AUDIT.tsv
```

| Respuesta o salida | Significado |
|---|---|
| HTTP 200 | Consulta o cambio completado. |
| HTTP 400 | Cuerpo o valor de dominio no válido. |
| HTTP 401 | Falta autenticación o ha caducado. |
| HTTP 403 | Rol, CSRF, origen o host no autorizado. |
| HTTP 404 | No existe la ruta o el registro. |
| HTTP 409 | Solicitud válida en conflicto con una regla del flujo. |
| Auditoría salida 0 | Inventario ejecutado; consulte `file_target_met`. |
| Auditoría salida 1 con `--strict` | No se alcanzó uno de los límites de escala. |

---

</details>
## ⚠️ Limitaciones Conocidas

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

> [!IMPORTANT]
> Este repositorio es una demostración local. No es una huella verificada, una evaluación completa del ciclo de vida ni un servicio contable de producción.

| Categoría | Problema | Estado |
|---|---|---|
| Cobertura de factores | Solo se carga el factor británico de combustión de gas natural | ➕ Intencional |
| Impacto de materiales | No hay factores de producción ni beneficios del reciclaje | ⚠️ Abierto |
| Límite del ciclo de vida | Uso y fin de vida no se modelan por completo | ⚠️ Abierto |
| Incertidumbre | La fuente consultada no publica un intervalo cuantitativo | ➕ Intencional |
| Evidencia | La aplicación guarda referencia y checksum declarado, no el archivo | ➕ Intencional |
| Asignación | No existe motor por volumen de producto | ⚠️ Abierto |
| Acceso multiinquilino | Las cuentas locales comparten una base | ⚠️ Abierto |
| Protección de datos | SQLite no se cifra en reposo | ⚠️ Abierto |
| Despliegue | No se proporciona configuración remota ni TLS | ➕ Intencional |
| Umbral de escala | La auditoría confirma 24 archivos, menos que 1.001 | ⚠️ Abierto |

> [!TIP]
> El siguiente paso más valioso es añadir un factor solo después de revisar y documentar su valor publicado, alcance, unidades, incertidumbre y fuente.

---

</details>
