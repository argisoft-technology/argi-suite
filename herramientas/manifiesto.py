#!/usr/bin/env python3
"""Reescribe suite.json a partir de los Releases publicados.

Para cada repositorio de la suite lee su ultimo Release y saca del cuerpo la linea
    <!-- argi-suite: paquete=... version=... versionCode=... sha256=... -->
que escriben los workflows al publicar. Con eso arma el manifiesto.

No inventa nada: si un Release no trae esa linea, esa app no entra y se avisa. Si no se puede
leer ningun Release, el archivo no se toca.
"""

import json
import re
import sys
import urllib.request
from datetime import datetime, timezone

ORG = "argisoft-technology"

# El orden es el que se ve en el telefono. El lanzador va aparte, al final.
APPS = [
    ("phone", "argi-phone"),
    ("sms", "argi-sms"),
    ("notifications", "argi-notifications"),
    ("alarm", "argi-alarm"),
]
LANZADOR = "argi-launcher"

PATRON = re.compile(
    r"<!--\s*argi-suite:\s*paquete=(\S+)\s+version=(\S+)\s+versionCode=(\d+)\s+sha256=([0-9a-fA-F]{64})\s*-->"
)


def ultimo_release(repo):
    url = "https://api.github.com/repos/%s/%s/releases/latest" % (ORG, repo)
    peticion = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                                    "User-Agent": "argi-suite-manifiesto"})
    token = __import__("os").environ.get("GH_TOKEN")
    if token:
        peticion.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(peticion, timeout=30) as respuesta:
            return json.load(respuesta)
    except Exception as error:
        print("No se pudo leer el Release de %s: %s" % (repo, error), file=sys.stderr)
        return None


def entrada(repo):
    release = ultimo_release(repo)
    if not release:
        return None
    cuerpo = release.get("body") or ""
    encontrado = PATRON.search(cuerpo)
    if not encontrado:
        print("%s: el Release %s no trae la linea argi-suite" % (repo, release.get("tag_name")),
              file=sys.stderr)
        return None
    paquete, version, version_code, sha = encontrado.groups()
    adjuntos = [a for a in release.get("assets") or [] if a.get("name", "").endswith(".apk")]
    if not adjuntos:
        print("%s: el Release %s no tiene APK adjunto" % (repo, release.get("tag_name")), file=sys.stderr)
        return None
    return {
        "paquete": paquete,
        "version": version,
        "versionCode": int(version_code),
        "url": adjuntos[0]["browser_download_url"],
        "sha256": sha.lower(),
    }


def main():
    apps = []
    for ident, repo in APPS:
        datos = entrada(repo)
        if not datos:
            continue
        apps.append(dict(id=ident, **datos))
    lanzador = entrada(LANZADOR)
    if not apps and not lanzador:
        print("No se pudo leer ningun Release: no se toca el manifiesto.", file=sys.stderr)
        return 1
    manifiesto = {
        "esquema": 1,
        "actualizado": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "apps": apps,
    }
    if lanzador:
        manifiesto["lanzador"] = lanzador
    with open("suite.json", "w", encoding="utf-8") as archivo:
        json.dump(manifiesto, archivo, ensure_ascii=False, indent=2)
        archivo.write("\n")
    print("Manifiesto escrito: %d apps y lanzador %s" %
          (len(apps), (lanzador or {}).get("version", "sin datos")))
    return 0


if __name__ == "__main__":
    sys.exit(main())

# Refresco pedido a mano el 2026-12-31.






