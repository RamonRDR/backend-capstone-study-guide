# Comprobaciones de acceso y seguridad

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Quién puede hacer qué, qué puede entrar y qué nunca debe aparecer. Todo vale para tu propio servicio.

## Role table

Lista cada operación, lo que puede hacer cada rol y quién lo decidió. Las pruebas de acceso parten de ella.

**Sintaxis**

```text
| Operation | Nobody logged in | ROLE | ROLE | Decided by |
```

**Ejemplo**

```text
| Operation | Nobody logged in | Seller | Manager | Decided by |
| Record a purchase or a sale | No | Yes | Yes | Marina |
| Record a correction | No | No | Yes | Marina: only managers (R6) |
```

**Cuidado:** Una celda que nadie decidió es una pregunta para el cliente, no una elección del código.

**Aprende:** [Quién puede hacer qué](../../modules/m05/who-may-do-what/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## Closed by default

Exige un token en cada ruta de un router, también en la que alguien agregue mañana.

**Sintaxis**

```python
router = APIRouter(dependencies=[Depends(CHECK)])
```

**Ejemplo**

```python
# app/routes.py
public = APIRouter()
private = APIRouter(dependencies=[Depends(someone)], responses=refusals(401))
```

**Cuidado:** Una ruta en el router equivocado sigue abierta. Una prueba llama a cada operación del contrato sin token y espera 401.

**Aprende:** [Permiso en cada operación](../../modules/m05/permission-on-each-operation/README.es.md) · [Documentación](https://fastapi.tiangolo.com/tutorial/bigger-applications/)

## hashlib.scrypt

Guarda una contraseña como un hash lento con su propio salt. Una copia de la tabla no entrega las contraseñas, y cada intento cuesta memoria y tiempo.

**Sintaxis**

```python
hashlib.scrypt(password, salt=SALT, n=COST, r=BLOCK, p=ROUNDS)
```

**Ejemplo**

```python
# app/access.py
N, R, P = 2**14, 8, 5
salt = salt or secrets.token_hex(16)
return salt + "$" + hashlib.scrypt(password.encode(), salt=salt.encode(), n=N, r=R, p=P).hex()
```

**Cuidado:** SHA-256 solo es demasiado rápido para una contraseña. Para un token largo y aleatorio basta, y Stockhouse lo usa ahí.

**Aprende:** [Añadir inicio de sesión al servicio](../../modules/m05/adding-login/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)

## extra="forbid"

Rechaza un campo que la API no conoce y no acepta "10" donde se espera un número.

**Sintaxis**

```python
model_config = ConfigDict(extra="forbid", strict=True)
```

**Ejemplo**

```json
{"type": "/problems/invalid-request", "status": 422,
 "errors": [{"field": "quantity", "message": "Input should be a valid integer"},
            {"field": "discount", "message": "Extra inputs are not permitted"}]}
```

**Cuidado:** Un campo ignorado en silencio engaña al cliente, que cree en un descuento que nunca existió. Agrega también límites de tamaño y de rango.

**Aprende:** [Limitar lo que entra](../../modules/m05/limiting-input/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

## git log -S

Encuentra los commits que trajeron un texto al proyecto o lo quitaron. Úsalo para comprobar si un secreto entró alguna vez en un commit.

**Sintaxis**

```bash
git log -S "TEXT" --oneline --all
```

**Ejemplo**

```bash
# The public password of the practice, which may appear
git log -S "practice-only" --oneline --all
```

**Cuidado:** El texto que buscas queda en el historial del terminal, así que busca solo una parte de un secreto real. Si encuentras uno, cámbialo: quitar la línea no lo quita de los commits antiguos.

**Aprende:** [Secretos del servicio](../../modules/m05/secrets-of-the-service/README.es.md) · [Documentación](https://git-scm.com/docs/gitdiffcore#_diffcore_pickaxe_for_detecting_additiondeletion_of_specified_string)

## STOCKHOUSE_ENVIRONMENT

Activa las reglas de práctica, que aceptan la contraseña pública y las personas de ejemplo. Sin ella, el servicio es estricto.

**Sintaxis**

```bash
export STOCKHOUSE_ENVIRONMENT=practice      # Bash
$env:STOCKHOUSE_ENVIRONMENT = "practice"    # PowerShell
```

**Ejemplo**

```text
(without the variable, in one line)
RuntimeError: The password in STOCKHOUSE_DATABASE_URL is public. Choose another one,
or set STOCKHOUSE_ENVIRONMENT=practice on your own machine
```

**Cuidado:** Nunca uses `practice` en la tienda para que desaparezca el error. El servicio conoce solo esta mala contraseña y no garantiza que otra sea buena.

**Aprende:** [Configuración por entorno](../../modules/m07/configuration-per-environment/README.es.md) · [Documentación](https://docs.python.org/3/library/os.html#os.environ)

## python -m app.users

Agrega o desactiva a una persona, en la máquina del servicio. Ninguna ruta lo hace, así que nadie puede hacerlo desde la red.

**Sintaxis**

```bash
python -m app.users add NAME ROLE
python -m app.users disable NAME
```

**Ejemplo**

```text
python -m app.users add Bruno seller
A name has small letters and numbers, with . or - between them, up to 40.
```

**Cuidado:** El comando pide la contraseña y nunca la recibe como argumento, porque el terminal guarda un historial. Una persona se desactiva, no se borra: el historial apunta a la fila.

**Aprende:** [De una issue a la corrección](../../modules/m08/from-issue-to-fix/README.es.md) · [Documentación](https://docs.python.org/3/library/getpass.html#getpass.getpass)

## Author of a change

Registra qué cuenta hizo cada movimiento. Solo un gerente ve el nombre, en el campo `by`.

**Sintaxis**

```sql
user_id integer REFERENCES users (id)
```

**Ejemplo**

```text
SELECT m.id, m.reason, u.username FROM movements AS m LEFT JOIN users AS u ON u.id = m.user_id ...
id  reason      username
7   sale
8   sale        ana
9   correction  marina
```

**Cuidado:** Deja vacías las filas antiguas. Un autor inventado parece un hecho. Y una contraseña compartida le quita valor al registro.

**Aprende:** [Registrar quién lo hizo](../../modules/m05/who-did-it/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## Open risk line

Dice qué no está protegido todavía y hasta cuándo puede esperar. Un riesgo abierto que está escrito se puede decidir.

**Sintaxis**

```text
| Risk | Today | Before what must it be solved |
```

**Ejemplo**

```text
| Guessing passwords without a limit | Each guess costs time and 16 MiB, and nothing counts them | Before anyone outside the shop reaches the service |
| The traffic is not encrypted | The service speaks HTTP and is only for this machine | Before it leaves this machine |
```

**Cuidado:** Estos dos siguen abiertos en la 1.0. No abras el servicio a una red antes de resolverlos.

**Aprende:** [Revisión básica de seguridad](../../modules/m05/basic-security-review/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Transacciones y concurrencia](../transactions-and-concurrency/README.es.md) · [Siguiente: Patrones de prueba](../testing-patterns/README.es.md)
