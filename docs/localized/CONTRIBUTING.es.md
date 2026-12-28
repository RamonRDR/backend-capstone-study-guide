# Cómo contribuir

[English](../../CONTRIBUTING.md) · [Português](CONTRIBUTING.pt-BR.md) · [Español](CONTRIBUTING.es.md)

Todo PR pasa por los mismos gates: alcance aprobado, base verificada, rama enfocada, implementación con pruebas, logs de Actions leídos en el HEAD exacto, Codex Review en el HEAD exacto, hallazgos corregidos y revalidados, auditoría final separada, autorización explícita del squash y verificación de `main` después del merge. Sin push directo a `main`, auto-merge, bypass, force push ni conversaciones de revisión sin resolver. Una señal verde no es autorización, y ningún check se desactiva para hacer merge. Los commits usan Conventional Commits en inglés y el correo noreply del mantenedor.

Un PR puede reunir los módulos de un mismo sprint, con al menos un commit por módulo. Quienes colaboran pueden escribir en paralelo, cada uno en su carpeta; un solo integrador cambia los archivos comunes, revisa el conjunto y responde por el PR.

## Verificaciones

Necesitas Python 3.12 y Git. Estas usan solo la biblioteca estándar:

```bash
python scripts/validate.py
python -m scripts.validate_curriculum
python -m unittest discover -s tests -v
```

Para probar y ejecutar Stockhouse, instala los paquetes bloqueados en un entorno virtual y elige de dónde viene PostgreSQL: `compose` usa Docker, y `native` usa el PostgreSQL instalado en tu equipo (define `PGBIN` con su carpeta `bin` si no se encuentra).

```bash
python -m pip install --require-hashes -r stockhouse/requirements/dev.txt
python -m scripts.project_smoke compose
```

El mismo comando demuestra el verificador de los hitos, `practice/check.py`, contra los defectos de `practice/defects`.
