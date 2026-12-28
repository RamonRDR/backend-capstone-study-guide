# Cómo contribuir

[English](../../CONTRIBUTING.md) · [Português](CONTRIBUTING.pt-BR.md) · [Español](CONTRIBUTING.es.md)

Todo PR pasa por los mismos gates: alcance aprobado, base verificada, rama enfocada, implementación con pruebas, logs de Actions leídos en el HEAD exacto, Codex Review en el HEAD exacto, hallazgos corregidos y revalidados, auditoría final separada, autorización explícita del squash y verificación de `main` después del merge. Sin push directo a `main`, auto-merge, bypass, force push ni conversaciones de revisión sin resolver. Una señal verde no es autorización, y ningún check se desactiva para hacer merge. Los commits usan Conventional Commits en inglés y el correo noreply del mantenedor.

Un PR puede reunir los módulos de un mismo sprint, con al menos un commit por módulo. Quienes colaboran pueden escribir en paralelo, cada uno en su carpeta; un solo integrador cambia los archivos comunes, revisa el conjunto y responde por el PR.

## Verificaciones

Necesitas Python 3.12 y Git. Estas usan solo la biblioteca estándar:

```bash
python scripts/validate.py
python -m scripts.validate_curriculum
python -m scripts.presentation
python -m scripts.validate_assets
python -m unittest discover -s tests -v
```

Para probar y ejecutar Stockhouse, instala los paquetes bloqueados en un entorno virtual y elige de dónde viene PostgreSQL: `compose` usa Docker, y `native` usa el PostgreSQL instalado en tu equipo (define `PGBIN` con su carpeta `bin` si no se encuentra).

```bash
python -m pip install --require-hashes -r stockhouse/requirements/dev.txt
python -m scripts.project_smoke compose
```

El mismo comando demuestra el verificador de los hitos, `practice/check.py`, contra los defectos de `practice/defects`.

Los proyectos de M09 y los desafíos de M11 están en `practice/m09` y `practice/m11`, cada uno con un inicio, una respuesta, pruebas fijas y defectos plantados. Las páginas de los quizzes, desafíos y entrevistas vienen de los archivos de `assessments`: edita esos archivos y crea las páginas de nuevo. Con `STOCKHOUSE_DATABASE_URL` y `STOCKHOUSE_ENVIRONMENT=practice`, demuestra un ejercicio y los quizzes que tienen una comprobación:

```bash
python -m scripts.practice_contract m09/supplier-registry
python -m scripts.assessments --write
python -m scripts.assessments --run
```
