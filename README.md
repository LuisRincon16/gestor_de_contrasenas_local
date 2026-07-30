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

## Instalación

```bash
cd gestor_contrasenas
python -m venv entorno
source entorno/bin/activate      # En Windows: entorno\Scripts\activate
pip install -r requisitos.txt
```

## Ejecución

```bash
python principal.py
```

- La **primera vez** que se ejecuta (no existe `datos/info.enc`), el
  programa pedirá crear una contraseña maestra y generará la bóveda
  vacía.
- En ejecuciones **posteriores**, pedirá la contraseña maestra para
  desbloquear la bóveda existente.

## Estructura del proyecto

```
gestor_contrasenas/
├── principal.py                 # Punto de entrada
├── nucleo/
│   ├── criptografia.py           # Argon2id (derivar llave) + AES-GCM (cifrar)
│   ├── archivo_boveda.py         # Armar/leer los bytes de info.enc
│   ├── boveda.py                 # Coordina todo: sesión + operaciones CRUD
│   ├── modelos.py                # Clase Credencial
│   └── generador_contrasenas.py  # Generador de contraseñas seguras
├── interfaz/
│   ├── aplicacion.py             # Ventana principal
│   ├── vista_inicio.py           # Crear bóveda / iniciar sesión
│   ├── vista_boveda.py           # Lista + CRUD de credenciales
│   └── dialogos.py               # Ventana de credencial + generador
├── datos/
│   └── info.enc                  # Se genera al ejecutar el programa
├── pruebas/                      # Reservado para pruebas automatizadas
└── requisitos.txt
```

**Cómo se comunican los módulos:** la interfaz nunca cifra, descifra, ni
toca el archivo directamente. Siempre pasa por `nucleo/boveda.py`, que a
su vez usa `nucleo/criptografia.py` para la parte criptográfica y
`nucleo/archivo_boveda.py` para leer/escribir los bytes del archivo. Así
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
`info.enc` junto con la sal, porque son necesarios para volver a calcular
exactamente la misma llave con la misma contraseña maestra. Guardarlos
explícitamente (en vez de dejarlos fijos en el código) permite también
endurecerlos en el futuro sin dañar bóvedas que ya existan.

### Formato del archivo `info.enc`

| Campo | Tamaño |
|:---:|:---:|
| `encabezado` (`b"PMV1"`) | 4 bytes |
| `sal` | 16 bytes |
| `costo_tiempo` | 4 bytes |
| `costo_memoria` | 4 bytes |
| `paralelismo` | 1 byte |
| `nonce` | 12 bytes |
| `etiqueta` | 16 bytes |
| `texto_cifrado` | el resto del archivo |

El `nonce` de AES-GCM se genera de nuevo (con un generador aleatorio
seguro) cada vez que se guarda la bóveda; la `sal` de Argon2id se genera
una única vez, al crear la bóveda, y se queda igual mientras esa
contraseña maestra siga siendo la misma.

## Flujo de ejecución (resumen)

1. **Primera vez:** el usuario define su contraseña maestra → se genera
   una sal aleatoria → se deriva la llave con Argon2id → se cifra una
   bóveda vacía con AES-GCM → se guarda `info.enc`.
2. **Inicio de sesión:** se lee `info.enc`, se deriva la llave con la
   contraseña ingresada más la sal guardada → se intenta descifrar. Si
   falla (contraseña incorrecta o archivo alterado), se rechaza el
   acceso.
3. **Uso del gestor:** todas las operaciones de agregar/editar/eliminar
   ocurren en memoria mientras la sesión está abierta.
4. **Guardado:** se convierten las credenciales a JSON, se genera un
   nonce nuevo, se cifra con AES-GCM y se sobrescribe `info.enc`
   (conservando la misma sal y los mismos parámetros de Argon2id).

## Estado actual

Este proyecto contiene toda la lógica funcional (criptografía, formato
del archivo, operaciones CRUD e interfaz gráfica). La carpeta `pruebas/`
está reservada para pruebas automatizadas, que se agregarán en una
siguiente etapa.
