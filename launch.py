#!/usr/bin/env python3
"""
Lanzador de HorseAI
-------------------
Pequeño lanzador basado en terminal: detecta los archivos .html de la carpeta,
te permite elegir cuál ejecutar y lo abre en tu navegador.

Uso:
    python3 serve.py                # menú interactivo
    python3 serve.py archivo.html   # iniciar directamente, sin preguntar
    python3 serve.py --port 8000
"""

import argparse
import http.server
import socketserver
import webbrowser
import os
import sys

BANNER = r"""
 _   _                    _    ___
| | | | ___  _ __ ___  ___/ \  |_ _|
| |_| |/ _ \| '__/ __|/ _ \ _ \ | |
|  _  | (_) | |  \__ \  __/ ___ \| |
|_| |_|\___/|_|  |___/\___\_/ \_\___|

        HorseAI · Lanzador Local
"""

def find_html_files(directory):
    return sorted(f for f in os.listdir(directory) if f.lower().endswith(".html"))

def choose_file(files):
    # Se mantiene por compatibilidad, aunque ya no se utiliza
    print(BANNER)

    if not files:
        print("No se encontraron archivos .html en esta carpeta.")
        sys.exit(1)

    print("¿Qué archivo deseas ejecutar?\n")

    for i, f in enumerate(files, start=1):
        print(f"  [{i}] {f}")

    print()

    while True:
        choice = input("Elige un número (Enter = 1): ").strip()

        if choice == "":
            return files[0]

        if choice.isdigit() and 1 <= int(choice) <= len(files):
            return files[int(choice) - 1]

        print("Opción no válida. Inténtalo nuevamente.")

def main():
    parser = argparse.ArgumentParser(
        description="Lanzador de HorseAI: sirve un archivo HTML local"
    )

    parser.add_argument(
        "file",
        nargs="?",
        help="Archivo HTML que se abrirá (si se omite, se utilizará el primero encontrado)"
    )

    parser.add_argument(
        "--port",
        type=int,
        default=5500,
        help="Puerto (predeterminado: 5500)"
    )

    parser.add_argument(
        "--dir",
        default=".",
        help="Directorio que se servirá (predeterminado: el directorio actual)"
    )

    args = parser.parse_args()

    os.chdir(args.dir)

    # Siempre mostrar el banner para confirmar que el lanzador inició
    print(BANNER)

    target = args.file

    if not target:
        # Si no se especifica un archivo, usar automáticamente el primer .html encontrado
        files = find_html_files(".")

        if not files:
            print("❌ No se encontraron archivos .html en esta carpeta.")
            sys.exit(1)

        target = files[0]
        print(f"▶ Sirviendo automáticamente: {target}")

    elif not os.path.isfile(target):
        print(f"❌ '{target}' no se encontró en esta carpeta.")
        sys.exit(1)

    else:
        print(f"▶ Sirviendo: {target}")

    class Handler(http.server.SimpleHTTPRequestHandler):

        def end_headers(self):
            self.send_header(
                "Cache-Control",
                "no-store, no-cache, must-revalidate"
            )
            super().end_headers()

        def log_message(self, fmt, *a):
            pass  # Oculta los registros de solicitudes para mantener la salida limpia

    try:
        with socketserver.TCPServer(("127.0.0.1", args.port), Handler) as httpd:

            url = f"http://127.0.0.1:{args.port}/{target}"

            print(f"\n🐴 HorseAI ejecutándose en {url}")
            print("   (Presiona Ctrl+C para detenerlo)\n")

            webbrowser.open(url)

            httpd.serve_forever()

    except OSError as e:

        if "Address already in use" in str(e):
            print(
                f"❌ El puerto {args.port} ya está en uso. Prueba otro con --port <número>."
            )
        else:
            print(f"❌ No se pudo iniciar el servidor: {e}")

        sys.exit(1)

    except KeyboardInterrupt:
        print("\nServidor detenido. ¡Hasta la próxima! 👋")


if __name__ == "__main__":
    main()
