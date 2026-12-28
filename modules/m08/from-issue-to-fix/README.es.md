# De una issue a la corrección

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Reproducir un defecto a partir de una issue, corregirlo con una prueba de regresión y explicarlo en el pull request

## Prerrequisitos

[Diagnosticar un fallo](../diagnosing-a-failure/README.es.md), con los cambios deshechos y el servicio activo con la dirección correcta.

## Conceptos

Los usuarios no informan causas. Cuentan lo que vieron, con sus palabras, muchas veces con una suposición equivocada. El camino hasta la entrega tiene seis pasos, y saltarse uno siempre cuesta después:

1. Leer la issue y separar lo que se vio de lo que se supuso.
2. Repetir el fallo con los menos pasos posibles.
3. Escribir una prueba que falla por ese motivo.
4. Corregir la causa, con el cambio más pequeño.
5. Preguntar por los datos que el defecto ya dejó atrás.
6. Explicarlo a quien revisa y a quien se quejó.

El quinto es el más olvidado. El código nuevo protege las filas nuevas. Las viejas quedan como están hasta que alguien decida.

## Ejemplos

Llegó esta issue:

```markdown
# Bruno cannot log in

Bruno started at the counter today. I added the account myself and it said "Done."
The password is right, we typed it five times. I think the server is blocking new people.

Marina
```

Visto: la cuenta se creó, el comando dijo "Done.", el inicio de sesión falla. Supuesto: el servidor bloquea a la gente nueva. Repítelo. El comando pide una contraseña: escribe `practice-only`, solo porque esto es práctica:

```bash
python -m app.users add Bruno seller
python call.py nobody POST /login username=Bruno password=practice-only
python call.py nobody POST /login username=bruno password=practice-only
```

Las respuestas, acortadas, en Linux con PostgreSQL 17 en Docker:

```text
Done.
422 ... "errors":[{"field":"username","message":"String should match pattern '^[a-z0-9]+([.-][a-z0-9]+)*$'"}]} ca54e676e9c3c094
401 ... "detail":"The user or the password is wrong."} 6088d756a65dd92f
```

El 422 es la pista: la contraseña ni se comparó. El inicio de sesión rechaza las mayúsculas, y el comando las acepta. Dos lugares tienen una regla para el mismo nombre, y solo una está escrita. Tu revisión de M05 quizá ya lo tenga como un punto abierto pequeño. Ahora alguien pagó por él.

Escribe la prueba de regresión en `tests/test_access.py`, antes de `test_without_the_database_nobody_enters`. Dice que los dos lugares están de acuerdo, y no solo que "Bruno" se rechaza:

```python
@pytest.mark.parametrize("name", ["Bruno", "bruno silva", "bruno.", "a" * 41, ""])
def test_a_name_that_could_never_log_in_is_refused(session, shop, engine, name):
    """The command and the login must agree. Bruno was added, and could not enter."""
    assert log_in(shop, name, "a long enough one").status_code == 422
    with pytest.raises(SystemExit, match="small letters"):
        users.add(engine, name, "seller", "a long enough one")
```

## Resultados esperados

`python -m pytest -q tests/test_access.py` falla por el motivo correcto. Acortado:

```text
E       Failed: DID NOT RAISE SystemExit
FAILED tests/test_access.py::test_a_name_that_could_never_log_in_is_refused[Bruno]
5 failed, 17 passed in 5.22s
```

El primer `assert` pasó: el inicio de sesión ya rechaza los cinco. Solo el comando está mal. Ahora la regla va a un solo lugar. En `app/rules.py`, debajo de `SELLER, MANAGER`:

```python
USERNAME, LONGEST_NAME = r"^[a-z0-9]+([.-][a-z0-9]+)*$", 40  # who adds a person and who logs in follow the same rule
```

En `app/schemas.py`, importa los dos nombres de `app.rules` y úsalos en `Login`:

```python
    username: Annotated[str, Field(max_length=LONGEST_NAME, pattern=USERNAME, examples=["ana"])]
```

En `app/users.py`, importa `re` y los mismos dos nombres, y empieza `add` con la comprobación:

```python
    if len(username) > LONGEST_NAME or not re.fullmatch(USERNAME, username):
        raise SystemExit(f"A name has small letters and numbers, with . or - between them, up to {LONGEST_NAME}.")
```

## Errores comunes

Corregir el síntoma: cambiar "Bruno" por "bruno" a mano cierra la issue, y Carla tiene el mismo problema mañana. Escribir la prueba después de la corrección: nunca la viste fallar. Copiar el patrón en `users.py`: dos copias coinciden hasta que alguien cambia una. Traer una mejora sin relación en el mismo cambio: quien revisa no puede ver la corrección.

## Seguridad

Para repetir un fallo, nunca pidas la contraseña de una persona. Usa una cuenta tuya, en la base de datos de práctica. Una issue también queda legible durante años, así que lleva el número de la petición, y no un token ni un nombre real.

## Actividad guiada

1. Ejecuta la suite completa. La prueba nueva pasa y una antigua, `test_the_command_adds_and_disables`, falla. ¿Es un defecto nuevo? Lee sus últimas líneas, di qué protegen de verdad y corrige la prueba sin perderla.
2. Bruno todavía existe en tu base de datos. Guarda esto como `names.sql`, ejecútalo con `python tools/sql.py names.sql` y decide qué pasa con la fila: renombrarla, desactivarla o dejar que una migración pase todas a minúsculas. Después hazlo e inicia sesión:

```sql
-- People whose name the login can never accept, and what each one already did.
SELECT u.id, u.username, u.active, lower(u.username) AS suggestion,
       (SELECT count(*) FROM movements AS m WHERE m.user_id = u.id) AS movements,
       EXISTS (SELECT 1 FROM users AS other WHERE other.username = lower(u.username)) AS taken
FROM users AS u
WHERE u.username !~ '^[a-z0-9]+([.-][a-z0-9]+)*$'
ORDER BY u.id;
```

3. Añade el defecto a `tools/defects.json` y ejecuta `python tools/judge.py "never log in"`:

```json
{"name": "a name that can never log in is accepted", "file": "app/users.py", "old": " or not re.fullmatch(USERNAME, username)", "new": ""}
```

4. Escribe el texto del pull request, con lo que pasó, la causa, el cambio, la prueba y lo que debe hacer quien cuida el servicio. Después escribe dos frases para Marina. Guárdalas en un archivo si no usas GitHub.

Compara con la [respuesta](../answers/README.es.md#de-una-issue-a-la-corrección). Para practicar más, mira [reproducir un defecto](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m06/reproducing-a-defect/README.es.md).

## Resumen

Separa lo visto de lo supuesto, repítelo, mira fallar una prueba, corrige la causa en un solo lugar, cuida las filas viejas y explícalo. El defecto está cerrado cuando la persona que se quejó puede trabajar.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Diagnosticar un fallo](../diagnosing-a-failure/README.es.md) · [Siguiente: Documentación para la próxima persona](../documentation-for-the-next-person/README.es.md)
