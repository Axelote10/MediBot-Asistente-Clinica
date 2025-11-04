# Chatbot MediBot (Proyecto Full-Stack v1.5)

Un asistente virtual inteligente (IA) diseñado para una clínica pediátrica, capaz de agendar citas y responder preguntas, junto con un panel de administración completo para la gestión interna.

## 🌟 Características Principales

* **Chatbot con IA:** Integración con la API de **Google Gemini 2.5 Flash** para responder preguntas de salud infantil y entender lenguaje natural.
* **Gestión de Citas por Chat:** El chatbot puede agendar, editar y cancelar citas. Envía correos de confirmación usando la API de Gmail.
* **Registro Inteligente:** Detecta automáticamente si un paciente es nuevo (basado en el correo) y solicita los datos de registro necesarios durante el flujo de la conversación.
* **Panel de Administración (Full-Stack):**
    * Login seguro con **restricción de roles** (solo 'Médico' y 'Administrador' pueden entrar).
    * **Gestión de Citas (CRUD):** Ver, editar (ID Médico, fecha, hora, estado) y eliminar citas.
    * **Gestión de Pacientes (CRUD):** Ver, editar (nombre, apellido, teléfono, etc.) y eliminar pacientes.
    * **Gestión de Médicos (CRUD):** Ver, editar y eliminar médicos.
    * **Gestión de Usuarios (CRUD):** Ver, editar (nombre, correo, teléfono) y eliminar cualquier tipo de usuario.
    * **Alta de Usuarios Unificada:** Un solo formulario para crear Pacientes, Médicos o Administradores, con campos dinámicos.
* **Código Limpio y Estructurado:**
    * **Blueprints de Flask:** El backend está organizado en módulos (`main_routes`, `admin_routes`, `chatbot_routes`).
    * **Capa de Base de Datos:** Toda la lógica de MySQL está separada en un archivo `database.py`.
    * **Seguridad:** Las claves API y contraseñas están fuera del código en `config.py` y aseguradas con `.gitignore`.

## 🛠️ Tecnologías Utilizadas

* **Backend:** Python, Flask, Flask-Cors
* **Frontend:** HTML5, CSS3, JavaScript (Fetch API)
* **Base de Datos:** MySQL
* **APIs:** Google Gemini (IA), Google Gmail (SMTP para correos)
* **Control de Versiones:** Git, GitHub, GitHub Desktop

## 🚀 Instalación y Ejecución Local

Sigue estos pasos para ejecutar el proyecto en tu máquina local.

### 1. Prerrequisitos

* Python 3.10+
* Git
* MySQL Workbench (o un servidor MySQL)

### 2. Instalación

1.  **Clonar el repositorio:**
    ```bash
    git clone [https://github.com/Axelote10/Chatbot-MediBot-Versi-n-Final-1.5.git](https://github.com/Axelote10/Chatbot-MediBot-Versi-n-Final-1.5.git)
    cd Chatbot-MediBot-Versi-n-Final-1.5
    ```

2.  **Configurar la Base de Datos:**
    * Abre MySQL Workbench.
    * Crea una nueva base de datos (schema) llamada `asistentevirtual`.
    * Importa y ejecuta el script `Asistente Virtual DB.sql` para crear todas las tablas y relaciones.

3.  **Crear el Entorno Virtual:**
    ```bash
    python -m venv .venv
    ```

4.  **Activar el Entorno Virtual:**
    * En Windows (PowerShell): `.\.venv\Scripts\Activate.ps1`
    * En macOS/Linux: `source .venv/bin/activate`

5.  **Instalar Dependencias:**
    ```bash
    pip install -r requirements.txt
    ```

6.  **Configurar Secretos:**
    * En la raíz del proyecto, crea un archivo llamado `config.py`.
    * Copia y pega el siguiente contenido, reemplazando los valores con tus propias claves:
    ```python
    # config.py
    
    # Clave secreta de Flask (puede ser cualquier cosa)
    APP_SECRET_KEY = 'clave-secreta-super-segura'
    
    # Clave de App de Gmail (generada en tu cuenta de Google)
    GMAIL_PASSWORD = 'tu_contraseña_de_aplicacion_gmail'
    
    # Clave de API de Google Gemini
    GEMINI_API_KEY = 'AIzaSy... (tu clave de Gemini)'
    
    # Configuración de tu Base de Datos MySQL
    DB_CONFIG = {
        'host': 'localhost',
        'user': 'root',
        'password': 'tu_contraseña_de_mysql',
        'database': 'asistentevirtual'
    }
    ```

### 3. Ejecutar la Aplicación

1.  Asegúrate de que tu entorno virtual (`.venv`) esté activado.
2.  Ejecuta la aplicación Flask:
    ```bash
    python app.py
    ```
3.  Abre tu navegador y ve a `http://127.0.0.1:5000` para ver el proyecto.