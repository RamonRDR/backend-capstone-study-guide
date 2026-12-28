# Tu ritmo de trabajo

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Trabajar en pasos pequeños, con rama, prueba, commit y una nota de cada decisión

## Prerrequisitos

[Ejecutar el primer hito](../running-the-first-milestone/README.es.md), con tu cambio deshecho y las nueve pruebas pasando. Si Git todavía no conoce tu nombre, mira [el primer commit](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/getting-started/05-first-commit/README.es.md).

## Conceptos

Un proyecto largo rara vez falla en un mal día. Falla cuando, después de dos semanas, nadie sabe cuál de los 40 archivos cambiados rompió el servicio, o por qué existe una línea extraña. Un ciclo pequeño y aburrido evita ambas cosas:

1. Di en una frase qué será distinto.
2. Crea una rama.
3. Escribe una prueba y mira cómo falla por el motivo que esperas.
4. Haz el cambio más pequeño que la haga pasar y ejecuta todas las pruebas.
5. Si elegiste entre dos caminos, escribe una nota. Después haz el commit.

Si la frase del paso 1 necesita una "y", probablemente son dos ciclos. La nota es para la persona que preguntará "¿por qué?" dentro de tres meses, y puedes ser tú. Bastan tres líneas: qué decidiste, la otra opción y el motivo. M02 muestra un formato más completo para las decisiones grandes.

## Ejemplos

Primero, convierte `my-stockhouse` en un repositorio. Crea un archivo llamado `.gitignore` con lo que debe quedar fuera:

```text
.venv/
__pycache__/
.pytest_cache/
```

```bash
git init -b main
git add .
git status --short
git commit -m "chore: start from Stockhouse 0.1"
```

Ahora un ciclo de verdad. Alguien copió la dirección con un espacio al final. El servicio inició, pero nunca estuvo listo, porque PostgreSQL buscó una base de datos cuyo nombre termina en un espacio. En una frase: se ignoran los espacios alrededor de la dirección.

```bash
git switch -c trim-the-address
```

Añade la prueba al final de `tests/test_settings.py` y ejecútala antes de cambiar el servicio:

```python
def test_spaces_around_the_address_are_ignored():
    url = "postgresql+psycopg://ana:secret@localhost/stock"
    assert load_settings({DATABASE_URL: f" {url}\n"}) == Settings(url)
```

```bash
python -m pytest -q tests/test_settings.py
```

Después cambia una línea en `app/settings.py` y ejecuta todas las pruebas:

```python
    url = environment.get(DATABASE_URL, "").strip()
```

Hubo una elección, así que crea `DECISIONS.md` con una nota:

```markdown
## Spaces around the database address are ignored

- Other option: refuse the address with an error.
- Reason: a space at the end is invisible, and it is never part of a valid address.
```

```bash
git add .
git commit -m "fix: ignore spaces around the database address"
git switch main
git merge trim-the-address
```

## Resultados esperados

`git status --short` debe mostrar 14 archivos y nada de `.venv`. La prueba falla primero, y el motivo es el espacio del principio:

```text
E           RuntimeError: STOCKHOUSE_DATABASE_URL must be set and start with postgresql+psycopg://
1 failed, 5 passed in 0.03s
```

Después del cambio, todo pasa:

```text
10 passed in 0.16s
```

Tu versión ahora es distinta del hito 0.1 de la guía, y está bien. El verificador la sigue aceptando, porque el contrato no cambió.

## Errores comunes

Escribir la prueba después del cambio y no verla fallar nunca: una prueba que no puede fallar también pasa. Un commit llamado "cambios" al final del día: no puedes deshacer la mitad. Una nota que dice lo que el código ya dice: escribe el motivo y la opción que rechazaste.

## Seguridad

Lee `git status` antes de cada commit, sobre todo del primero. Una contraseña que entra en el historial sigue ahí incluso después de borrar el archivo. La dirección de esta guía es pública y ficticia, pero crea el hábito con ella.

## Actividad guiada

1. Borra las palabras `and start with {PREFIX}` del mensaje de error en `app/settings.py` y ejecuta las pruebas. ¿Qué te dice el resultado?
2. Haz un ciclo completo: una rama, una prueba que falla mientras faltan las palabras, el mensaje de vuelta, todas las pruebas pasando y un commit.
3. Alguien planea un solo commit: "crear la tabla de productos, renombrar una variable, corregir la comprobación de salud y actualizar el README". Divídelo en ciclos y di cuál necesita una nota.

Compara con la [respuesta](../answers/README.es.md#tu-ritmo-de-trabajo).

## Resumen

Una frase, una rama, una prueba que falla primero, un cambio pequeño, un commit, y una nota cuando hubo una elección. Tu repositorio está listo para el próximo módulo.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Ejecutar el primer hito](../running-the-first-milestone/README.es.md)
