"""
╔═══════════════════════════════════════╗
║       🔐 Gestor de Contraseñas        ║
║         by [Tu Nombre]                ║
╚═══════════════════════════════════════╝

Herramienta de línea de comandos para generar
y gestionar contraseñas de forma segura.
"""

import os
import json
import string
import secrets
import hashlib
import base64
from datetime import datetime
from pathlib import Path

from colorama import init, Fore, Back, Style
from cryptography.fernet import Fernet

# Inicializar colorama
init(autoreset=True)

# ─── Rutas de archivos ───────────────────────────────────────────
DATA_DIR = Path.home() / ".password_manager"
VAULT_FILE = DATA_DIR / "vault.enc"
MASTER_FILE = DATA_DIR / "master.hash"


# ─── Utilidades de UI ────────────────────────────────────────────
def clear():
    os.system("cls" if os.name == "nt" else "clear")


def header():
    print(Fore.CYAN + Style.BRIGHT + """
╔══════════════════════════════════════════╗
║       🔐  GESTOR DE CONTRASEÑAS          ║
╚══════════════════════════════════════════╝""")


def success(msg):
    print(Fore.GREEN + f"\n  ✔  {msg}")


def error(msg):
    print(Fore.RED + f"\n  ✘  {msg}")


def info(msg):
    print(Fore.YELLOW + f"\n  ℹ  {msg}")


def prompt(msg):
    return input(Fore.WHITE + Style.BRIGHT + f"\n  → {msg}: ").strip()


def divider():
    print(Fore.CYAN + "  " + "─" * 42)


# ─── Seguridad ───────────────────────────────────────────────────
def hash_master(password: str) -> str:
    """Genera un hash SHA-256 de la contraseña maestra."""
    return hashlib.sha256(password.encode()).hexdigest()


def derive_key(password: str) -> bytes:
    """Deriva una clave Fernet a partir de la contraseña maestra."""
    digest = hashlib.sha256(password.encode()).digest()
    return base64.urlsafe_b64encode(digest)


def setup_master_password():
    """Primera ejecución: configura la contraseña maestra."""
    clear()
    header()
    print(Fore.YELLOW + "\n  Primera vez aquí. Configura tu contraseña maestra.\n")
    print(Fore.WHITE + "  Esta contraseña protege todo tu vault. ¡No la olvides!")
    divider()

    while True:
        pw = prompt("Nueva contraseña maestra (oculta)") 
        # Nota: usamos input normal para simplicidad; en producción usar getpass
        if len(pw) < 6:
            error("Debe tener al menos 6 caracteres.")
            continue
        confirm = prompt("Confirma la contraseña maestra")
        if pw != confirm:
            error("Las contraseñas no coinciden.")
            continue
        break

    DATA_DIR.mkdir(exist_ok=True)
    MASTER_FILE.write_text(hash_master(pw))

    # Crear vault vacío encriptado
    fernet = Fernet(derive_key(pw))
    encrypted = fernet.encrypt(json.dumps([]).encode())
    VAULT_FILE.write_bytes(encrypted)

    success("Contraseña maestra configurada. ¡Vault creado!")
    input(Fore.CYAN + "\n  Presiona Enter para continuar...")
    return pw


def login() -> str | None:
    """Solicita la contraseña maestra y la valida."""
    clear()
    header()
    divider()
    pw = prompt("Contraseña maestra")
    if hash_master(pw) != MASTER_FILE.read_text():
        error("Contraseña incorrecta.")
        return None
    return pw


# ─── Vault (lectura/escritura) ───────────────────────────────────
def load_vault(master: str) -> list:
    fernet = Fernet(derive_key(master))
    decrypted = fernet.decrypt(VAULT_FILE.read_bytes())
    return json.loads(decrypted)


def save_vault(master: str, data: list):
    fernet = Fernet(derive_key(master))
    encrypted = fernet.encrypt(json.dumps(data, ensure_ascii=False).encode())
    VAULT_FILE.write_bytes(encrypted)


# ─── Generador de contraseñas ────────────────────────────────────
def generate_password(length=16, use_upper=True, use_digits=True, use_symbols=True) -> str:
    chars = string.ascii_lowercase
    required = []

    if use_upper:
        chars += string.ascii_uppercase
        required.append(secrets.choice(string.ascii_uppercase))
    if use_digits:
        chars += string.digits
        required.append(secrets.choice(string.digits))
    if use_symbols:
        symbols = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        chars += symbols
        required.append(secrets.choice(symbols))

    remaining = [secrets.choice(chars) for _ in range(length - len(required))]
    password = required + remaining
    secrets.SystemRandom().shuffle(password)
    return "".join(password)


def menu_generate(master: str):
    """Menú para generar y opcionalmente guardar una contraseña."""
    clear()
    header()
    print(Fore.CYAN + Style.BRIGHT + "\n  🎲  GENERAR CONTRASEÑA\n")
    divider()

    try:
        length = int(prompt("Longitud (default 16)") or "16")
        length = max(8, min(length, 64))
    except ValueError:
        length = 16

    upper = prompt("¿Incluir mayúsculas? (s/n, default s)").lower() != "n"
    digits = prompt("¿Incluir números? (s/n, default s)").lower() != "n"
    symbols = prompt("¿Incluir símbolos? (s/n, default s)").lower() != "n"

    password = generate_password(length, upper, digits, symbols)

    divider()
    print(Fore.GREEN + Style.BRIGHT + f"\n  🔑  {password}\n")
    divider()

    save = prompt("¿Guardar esta contraseña? (s/n)").lower()
    if save == "s":
        service = prompt("Servicio o nombre (ej: Gmail, Netflix)")
        username = prompt("Usuario o correo (opcional)")
        if service:
            vault = load_vault(master)
            vault.append({
                "service": service,
                "username": username,
                "password": password,
                "created": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
            save_vault(master, vault)
            success(f"Contraseña guardada para '{service}'.")

    input(Fore.CYAN + "\n  Presiona Enter para continuar...")


# ─── Listar contraseñas ──────────────────────────────────────────
def menu_list(master: str):
    clear()
    header()
    print(Fore.CYAN + Style.BRIGHT + "\n  📋  CONTRASEÑAS GUARDADAS\n")
    divider()

    vault = load_vault(master)

    if not vault:
        info("No tienes contraseñas guardadas aún.")
        input(Fore.CYAN + "\n  Presiona Enter para continuar...")
        return

    for i, entry in enumerate(vault, 1):
        print(Fore.YELLOW + f"\n  [{i}] " + Fore.WHITE + Style.BRIGHT + entry["service"])
        if entry.get("username"):
            print(Fore.WHITE + f"      Usuario : {entry['username']}")
        print(Fore.WHITE + f"      Creado  : {entry.get('created', 'N/A')}")
        # Mostrar contraseña oculta por defecto
        print(Fore.GREEN + f"      Clave   : " + Fore.WHITE + "••••••••  " +
              Fore.CYAN + "[escribe el número para revelar]")

    divider()
    reveal = prompt("Número para revelar contraseña (Enter para volver)")
    if reveal.isdigit():
        idx = int(reveal) - 1
        if 0 <= idx < len(vault):
            print(Fore.GREEN + Style.BRIGHT +
                  f"\n  🔑  {vault[idx]['service']}: {vault[idx]['password']}\n")
        else:
            error("Número inválido.")

    input(Fore.CYAN + "\n  Presiona Enter para continuar...")


# ─── Buscar contraseña ───────────────────────────────────────────
def menu_search(master: str):
    clear()
    header()
    print(Fore.CYAN + Style.BRIGHT + "\n  🔍  BUSCAR CONTRASEÑA\n")
    divider()

    query = prompt("Nombre del servicio a buscar").lower()
    vault = load_vault(master)
    results = [e for e in vault if query in e["service"].lower()]

    if not results:
        info(f"No se encontraron resultados para '{query}'.")
    else:
        for entry in results:
            print(Fore.YELLOW + f"\n  • " + Fore.WHITE + Style.BRIGHT + entry["service"])
            if entry.get("username"):
                print(Fore.WHITE + f"    Usuario  : {entry['username']}")
            print(Fore.GREEN + f"    Clave    : {entry['password']}")
            print(Fore.WHITE + f"    Creado   : {entry.get('created', 'N/A')}")

    input(Fore.CYAN + "\n  Presiona Enter para continuar...")


# ─── Agregar contraseña manual ───────────────────────────────────
def menu_add(master: str):
    clear()
    header()
    print(Fore.CYAN + Style.BRIGHT + "\n  ➕  AGREGAR CONTRASEÑA MANUAL\n")
    divider()

    service = prompt("Servicio o nombre")
    if not service:
        error("El nombre del servicio es obligatorio.")
        input(Fore.CYAN + "\n  Presiona Enter para continuar...")
        return

    username = prompt("Usuario o correo (opcional)")
    password = prompt("Contraseña")

    if not password:
        error("La contraseña no puede estar vacía.")
        input(Fore.CYAN + "\n  Presiona Enter para continuar...")
        return

    vault = load_vault(master)
    vault.append({
        "service": service,
        "username": username,
        "password": password,
        "created": datetime.now().strftime("%Y-%m-%d %H:%M")
    })
    save_vault(master, vault)
    success(f"Contraseña guardada para '{service}'.")
    input(Fore.CYAN + "\n  Presiona Enter para continuar...")


# ─── Eliminar contraseña ─────────────────────────────────────────
def menu_delete(master: str):
    clear()
    header()
    print(Fore.CYAN + Style.BRIGHT + "\n  🗑️  ELIMINAR CONTRASEÑA\n")
    divider()

    vault = load_vault(master)
    if not vault:
        info("No hay contraseñas guardadas.")
        input(Fore.CYAN + "\n  Presiona Enter para continuar...")
        return

    for i, entry in enumerate(vault, 1):
        print(Fore.YELLOW + f"  [{i}] " + Fore.WHITE + entry["service"] +
              (f"  ({entry['username']})" if entry.get("username") else ""))

    divider()
    choice = prompt("Número a eliminar (Enter para cancelar)")
    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(vault):
            removed = vault.pop(idx)
            confirm = prompt(f"¿Confirmar eliminar '{removed['service']}'? (s/n)").lower()
            if confirm == "s":
                save_vault(master, vault)
                success(f"'{removed['service']}' eliminada.")
            else:
                info("Operación cancelada.")
        else:
            error("Número inválido.")

    input(Fore.CYAN + "\n  Presiona Enter para continuar...")


# ─── Menú principal ──────────────────────────────────────────────
def main_menu(master: str):
    while True:
        clear()
        header()
        divider()
        print(Fore.WHITE + """
  [1]  🎲  Generar contraseña
  [2]  📋  Ver contraseñas guardadas
  [3]  🔍  Buscar contraseña
  [4]  ➕  Agregar manualmente
  [5]  🗑️   Eliminar contraseña
  [0]  🚪  Salir
""")
        divider()
        option = prompt("Elige una opción")

        if option == "1":
            menu_generate(master)
        elif option == "2":
            menu_list(master)
        elif option == "3":
            menu_search(master)
        elif option == "4":
            menu_add(master)
        elif option == "5":
            menu_delete(master)
        elif option == "0":
            clear()
            print(Fore.CYAN + Style.BRIGHT + "\n  ¡Hasta luego! Tu vault está seguro. 🔐\n")
            break
        else:
            error("Opción inválida.")


# ─── Entry point ─────────────────────────────────────────────────
def main():
    # Primera ejecución: configurar contraseña maestra
    if not MASTER_FILE.exists():
        master = setup_master_password()
    else:
        attempts = 0
        master = None
        while attempts < 3:
            master = login()
            if master:
                break
            attempts += 1
            if attempts < 3:
                info(f"Intento {attempts}/3. Inténtalo de nuevo.")
                input(Fore.CYAN + "  Presiona Enter...")
        if not master:
            error("Demasiados intentos fallidos. Saliendo.")
            return

    success("Acceso concedido. Bienvenido.")
    input(Fore.CYAN + "\n  Presiona Enter para continuar...")
    main_menu(master)


if __name__ == "__main__":
    main()
