# Gestor de Contraseñas Local

Proyecto final de la materia **Criptografía**. Gestor de contraseñas de
escritorio (similar en su idea básica a KeePass) que guarda las
credenciales cifradas localmente en un único archivo (`datos/info.enc`),
protegido con una contraseña maestra.

## Requisitos

- Python 3.10 o superior
- Tkinter (viene incluido con la instalación estándar de Python en
  Windows/Mac; en Linux puede requerir instalar el paquete del sistema,
  por ejemplo `sudo apt install python3-tk` en Ubuntu/Debian)
- Las siguientes librerías de Python (se instalan con `pip`), listadas en `requiremets.txt`:
  - `argon2-cffi>=23.1.0` — deriva la llave a partir de la contraseña
    maestra (Argon2id).
  - `pycryptodome>=3.20.0` — cifra y descifra el contenido de la bóveda
    (AES-256-GCM).
  - `customtkinter>=5.2.2` — componentes de interfaz usados en la vista
    principal.

## Instalación

```bash
cd gestor_contrasenas
python -m venv entorno
source entorno/bin/activate      # En Windows: entorno\Scripts\activate
pip install -r requiremets.txt
```

## Ejecución

```bash
python main.py
```

- La **primera vez** que se ejecuta (no existe `datos/info.enc`), el
  programa pedirá crear una contraseña maestra y generará la bóveda
  vacía.
- En ejecuciones **posteriores**, pedirá la contraseña maestra para
  desbloquear la bóveda existente.

## Estructura del proyecto

```
gestor_contrasenas/
├── main.py                       # Punto de entrada
├── back/
│   ├── cripto.py                 # Argon2id (derivar llave) + AES-GCM (cifrar)
│   ├── archivo_boveda.py         # Armar/leer los bytes de info.enc
│   ├── boveda.py                 # Coordina todo: sesión + operaciones CRUD
│   ├── models.py                 # Clase Credencial
│   └── generador_contrasenas.py  # Generador de contraseñas seguras
├── interfaz/
│   ├── app.py                    # Ventana principal
│   ├── view_inicio.py            # Crear bóveda / iniciar sesión
│   ├── view_boveda.py            # Lista + CRUD de credenciales
│   ├── dialogos.py               # Ventana de credencial + generador
│   └── estilos.py                # Colores, fuentes y estilos ttk (modo claro/oscuro)
├── datos/
│   ├── info.enc                  # Se genera al ejecutar el programa
│   └── preferencias.json         # Guarda si el modo oscuro está activo
└── requiremets.txt
```

**Cómo se comunican los módulos:** la interfaz nunca cifra, descifra, ni
toca el archivo directamente. Siempre pasa por `back/boveda.py`, que a
su vez usa `back/cripto.py` para la parte criptográfica y
`back/archivo_boveda.py` para leer/escribir los bytes del archivo. Así
toda la criptografía queda concentrada en un solo lugar, fácil de revisar
y explicar.

## Diseño criptográfico

| Elemento | Elección | Motivo |
|---|---|---|
| Derivación de la llave | **Argon2id** | Ganador del *Password Hashing Competition*. A diferencia de PBKDF2, tiene un costo de memoria configurable, lo que lo hace mucho más resistente a ataques de fuerza bruta con GPU/ASIC. |
| Cifrado del contenido | **AES-256-GCM** | Cifrado autenticado: da confidencialidad, integridad y autenticidad al mismo tiempo. Si el archivo es modificado, el descifrado falla y se detecta la manipulación (a diferencia de AES-CBC o AES-CTR). |
| Generación de contraseñas | `secrets` (generador seguro del sistema operativo) | Nunca se usa el módulo `random`, que no es seguro para fines criptográficos. |

### Parámetros de Argon2id usados

| Parámetro | Valor por defecto | Qué significa |
|---|---|---|
| `costo_tiempo` | 3 | Número de iteraciones |
| `costo_memoria` | 65536 KiB (64 MB) | Memoria requerida para hacer el cálculo |
| `paralelismo` | 4 | Hilos en paralelo |

Estos parámetros **no son secretos**: se guardan en texto plano dentro de
`info.enc` junto con el salt, porque son necesarios para volver a calcular
exactamente la misma llave con la misma contraseña maestra. Guardarlos
explícitamente (en vez de dejarlos fijos en el código) permite también
endurecerlos en el futuro sin dañar bóvedas que ya existan.

### Formato del archivo `info.enc`

| Campo | Tamaño |
|:---:|:---:|
| `encabezado` (`b"PMV1"`) | 4 bytes |
| `salt` | 16 bytes |
| `costo_tiempo` | 4 bytes |
| `costo_memoria` | 4 bytes |
| `paralelismo` | 1 byte |
| `nonce` | 12 bytes |
| `etiqueta` | 16 bytes |
| `texto_cifrado` | el resto del archivo |

El `nonce` de AES-GCM se genera de nuevo (con un generador aleatorio
seguro) cada vez que se guarda la bóveda; el `salt` de Argon2id se genera
una única vez, al crear la bóveda, y se queda igual mientras esa
contraseña maestra siga siendo la misma.

## Funcionalidades de la interfaz

Además del flujo básico de crear/desbloquear la bóveda y el CRUD de
credenciales, el programa incluye:

- **Modo claro / oscuro**, con la preferencia guardada en
  `datos/preferencias.json` para recordarla entre ejecuciones.
- **Búsqueda** de credenciales por sitio o usuario, tanto en la barra
  superior de la vista principal como al buscar mediante `back/boveda.py`.
- **Generador de contraseñas seguras** integrado en el formulario de
  credencial (longitud y tipos de caracteres configurables).
- **Mostrar/ocultar contraseñas** en la tabla, y copiar la contraseña de
  una credencial al portapapeles con doble clic o con el botón
  correspondiente; el portapapeles se limpia solo a los 20 segundos.
- **Bloqueo automático por inactividad**: si pasan 5 minutos sin
  actividad del mouse o el teclado, la sesión se guarda y se bloquea
  sola.
- **Bloqueo temporal tras intentos fallidos**: después de 3 intentos
  seguidos con la contraseña maestra incorrecta, el formulario de
  inicio de sesión se deshabilita durante 20 segundos.

## Resumen del flujo de ejecución

1. **Primera vez:** el usuario define su contraseña maestra → se genera
   un salt aleatorio → se deriva la llave con Argon2id → se cifra una
   bóveda vacía con AES-GCM → se guarda `info.enc`.
2. **Inicio de sesión:** se lee `info.enc`, se deriva la llave con la
   contraseña ingresada más el salt guardado → se intenta descifrar. Si
   falla (contraseña incorrecta o archivo alterado), se rechaza el
   acceso.
3. **Uso del gestor:** todas las operaciones de agregar/editar/eliminar
   ocurren en memoria mientras la sesión está abierta.
4. **Guardado:** se convierten las credenciales a JSON, se genera un
   nonce nuevo, se cifra con AES-GCM y se sobrescribe `info.enc`
   (conservando el mismo salt y los mismos parámetros de Argon2id). Esto
   ocurre al hacer clic en "Guardar ahora", al cerrar sesión, al cerrar
   la ventana, y automáticamente al bloquearse por inactividad.