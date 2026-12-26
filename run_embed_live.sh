#!/bin/bash
# Запуск живе в теці сховища, а не в сталій теці машини, де його писали.
cd "$(dirname "$0")" || exit 1
# Python береться той, що в PATH; інший задають змінною PYTHON.
exec "${PYTHON:-python3}" embed_vault_live.py
