# 🔐 Password Manager CLI

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey?style=flat-square)

Gestor de contraseñas de línea de comandos desarrollado en Python. Genera contraseñas seguras y las almacena en un vault encriptado, protegido por una contraseña maestra.

---

## ✨ Características

- 🎲 **Generador de contraseñas** — longitud y caracteres configurables
- 🔒 **Vault encriptado** — cifrado Fernet (AES-128) con `cryptography`
- 🔑 **Contraseña maestra** — protegida con hash SHA-256
- 📋 **Listar entradas** — con contraseñas ocultas por defecto
- 🔍 **Buscar** — filtra por nombre de servicio
- ➕ **Agregar manualmente** — guarda contraseñas existentes
- 🗑️ **Eliminar** — con confirmación antes de borrar
- 🎨 **Interfaz en terminal** — menú interactivo con colores

---

## 🛠️ Tecnologías

| Librería | Uso |
|---|---|
| `cryptography` | Encriptación Fernet del vault |
| `colorama` | Colores e interfaz en terminal |
| `secrets` | Generación criptográficamente segura |
| `hashlib` | Hash SHA-256 de la contraseña maestra |
| `json` | Almacenamiento de datos |

---

## 🚀 Instalación

**1. Clona el repositorio:**
```bash
git clone https://github.com/tu-usuario/password-manager-cli.git
cd password-manager-cli
```

**2. Instala las dependencias:**
```bash
pip install colorama cryptography
```

**3. Ejecuta el programa:**
```bash
python password_manager.py
```

---

## 📖 Uso

Al ejecutarlo por primera vez, se te pedirá crear una **contraseña maestra**. Esta contraseña protege todo tu vault — no la olvides.

```
╔══════════════════════════════════════════╗
║       🔐  GESTOR DE CONTRASEÑAS          ║
╚══════════════════════════════════════════╝

  [1]  🎲  Generar contraseña
  [2]  📋  Ver contraseñas guardadas
  [3]  🔍  Buscar contraseña
  [4]  ➕  Agregar manualmente
  [5]  🗑️   Eliminar contraseña
  [0]  🚪  Salir
```

---

## 🔒 Seguridad

- El vault se guarda encriptado en `~/.password_manager/vault.enc`
- La contraseña maestra **nunca se almacena** — solo su hash SHA-256
- Las contraseñas se generan con el módulo `secrets` (criptográficamente seguro)
- Máximo 3 intentos de login antes de bloquear el acceso

---

## 📁 Estructura del proyecto

```
password-manager-cli/
│
├── password_manager.py   # Código principal
└── README.md             # Este archivo
```

---

## 📸 Capturas de pantalla
<img width="1475" height="750" alt="image" src="https://github.com/user-attachments/assets/52e36062-8f12-46d9-a115-fd3426882ff7" />

<img width="1466" height="747" alt="image" src="https://github.com/user-attachments/assets/589165c5-a5d0-4914-a4a7-ebb295430847" />

<img width="1473" height="737" alt="image" src="https://github.com/user-attachments/assets/764c8408-594b-4fe8-9bf6-2aafcd655120" />




---

## 📄 Licencia

Este proyecto está bajo la licencia MIT. Puedes usarlo, modificarlo y distribuirlo libremente.

---

## 👤 Autor

**Samuel**  
[GitHub](https://github.com/samuk-hash) · [LinkedIn](www.linkedin.com/in/samumg-lopez-1a7716214)
