#!/bin/bash
set -eu
cd "$(dirname "$0")"
export ARBO_ORGANICOS=1
bash ../formas/construir.sh
