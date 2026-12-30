#!/bin/bash
set -eu
cd "$(dirname "$0")"
B="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
"$B" -b --factory-startup --python-exit-code 1 --python criar.py
"$B" -b --factory-startup --python-exit-code 1 --python validar.py -- --only-geometry
"$B" -b --factory-startup --python-exit-code 1 --python render.py
"${PYTHON:-python3}" desenhos.py
"${PYTHON:-python3}" bim_formas.py
"${PYTHON:-python3}" catalogo.py
"$B" -b --factory-startup --python-exit-code 1 --python validar.py
