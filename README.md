# Argi Suite: manifiesto de versiones

Este repositorio guarda `suite.json`, el archivo que lee Argi Launcher para saber qué versión de
cada app de la suite hay publicada y desde dónde se descarga.

Una línea por app, más la del lanzador: paquete, versión, versionCode, dirección del APK y su
sha256. El lanzador compara lo que dice este archivo con lo que tiene instalado y ofrece
actualizar lo que esté atrasado.

El archivo lo escriben los workflows que publican cada app, en el mismo momento en que suben el
Release. No se edita a mano: si se edita a mano, deja de coincidir con lo publicado.

Dirección de lectura:

https://raw.githubusercontent.com/argisoft-technology/argi-suite/main/suite.json

Si esa dirección no responde, el lanzador usa la última copia buena que guardó y lo dice; nunca
afirma que todo está al día cuando no lo sabe.
