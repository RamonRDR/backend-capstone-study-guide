# Listas de comprobación de la entrega

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Listas cortas para los días en que otra persona depende del proyecto.

## Clean machine

Prueba que el README basta. Sigues solo lo que está escrito, en una carpeta vacía, y anotas cada paso que falta.

**Sintaxis**

```text
[ ] A new clone in an empty folder
[ ] A new terminal, without the variables of the old one
[ ] Only the commands of the README
[ ] Every missing step written down, corrected and tried again
```

**Ejemplo**

```text
git clone my-stockhouse clean-copy
cd clean-copy
docker compose --project-name clean up --build --detach --wait
docker compose --project-name clean run --rm api python -m app.seed
```

**Cuidado:** Un clon trae solo lo que está en un commit, y esa es la idea. Antes, detén el servicio de tu carpeta, por el puerto. El nombre `clean` le da a la copia sus propios datos. Sin Docker, sigue la sección "Change it" y usa una base de datos vacía.

**Aprende:** [Prueba en una máquina limpia](../../modules/m07/a-clean-machine/README.es.md) · [Documentación](https://git-scm.com/docs/git-clone)

## Going back

Elige entre la imagen anterior, una nueva corrección y una copia de los datos. La respuesta depende de lo que cambiaron las migraciones.

**Sintaxis**

```text
[ ] Does the old version understand the tables and the rows of now?
    Yes: run the previous image with the database of now
         (after a new migration: docker compose up --detach --wait --no-deps api)
    No:  go forward with a correction
[ ] Last choice: restore the copy, and lose what was recorded after it
```

**Ejemplo**

```text
| From | To | Possible? |
| 1.0 | 0.6 | Yes: no table changed |
| 0.6 | 0.3 | It would start and work, but without a login. Do not do it |
| Migration 0003 or later | Migration 0002 | Only before the first transfer |
```

**Cuidado:** Responde antes de la entrega, no durante el fallo. `GET /ready` no ve una regla que se perdió, como el inicio de sesión, ni una fila que la versión anterior no conoce.

**Aprende:** [Volver a una versión anterior](../../modules/m07/going-back/README.es.md) · [Documentación](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)

## Backup and restore

Copia los datos y prueba que la copia funciona, en una base de datos aparte. Hazlo también antes de cada nueva versión.

**Sintaxis**

```text
[ ] pg_dump --format custom
[ ] The file is on another machine, with the date in its name
[ ] createdb rehearsal, and pg_restore into it
[ ] Count the movements, and compare
[ ] dropdb rehearsal
```

**Ejemplo**

```text
(inside the container of the database)
pg_dump --username stockhouse --format custom --file /tmp/stockhouse.dump stockhouse
createdb --username stockhouse rehearsal
pg_restore --username stockhouse --dbname rehearsal --exit-on-error /tmp/stockhouse.dump
psql --username stockhouse --dbname rehearsal --command "SELECT count(*) FROM movements"
dropdb --username stockhouse rehearsal
```

**Cuidado:** La copia tiene los nombres de las personas y los hashes de sus contraseñas. Protégela como el servicio y nunca la pongas en Git.

**Aprende:** [Documentación para la próxima persona](../../modules/m08/documentation-for-the-next-person/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/app-pgdump.html)

## Demonstration script

Muestra el resultado al cliente en diez minutos, con un fallo planificado y un plan para los que no lo son.

**Sintaxis**

```text
[ ] The whole script was rehearsed once, with a clock
[ ] The commands are in a file, in order
[ ] The sample data was loaded again
[ ] Each minute has something that the client learns
[ ] The end says what is not there
```

**Ejemplo**

```text
| Minute | Who watches learns | What we do |
| 2 | A sale and its history | Ana sells 10. The history has a new line |
| 6 | The planned failure | Stop the database. The service says that it cannot work now, and nothing is lost |
```

**Cuidado:** No busques la causa de una sorpresa delante de todos. Anota el número de la petición y pasa a la siguiente línea.

**Aprende:** [La demostración](../../modules/m08/the-demonstration/README.es.md) · [Documentación](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones)

## Answer to a review

Da a cada punto de una revisión una respuesta que se puede comprobar después: cambió, cambiará o no cambiará.

**Sintaxis**

```text
[ ] Points: 0 missing, 1 with holes that matter, 2 works and there is proof
[ ] What was seen, and not what was supposed
[ ] Changed: the commit
[ ] Will change: the issue
[ ] Will not change: the reason
```

**Ejemplo**

```text
An example, from the limits that docs/security.md admits
Point:  The access is closed
Seen:   nothing counts the wrong logins
Answer: will change, with an issue, before anyone outside the shop reaches the service
```

**Cuidado:** "Gracias" no es una respuesta. Revisar tu propio trabajo es una evidencia más débil: espera un día y di que lo hiciste tú.

**Aprende:** [Revisión con rúbrica](../../modules/m08/review-with-a-rubric/README.es.md) · [Documentación](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/incorporating-feedback-in-your-pull-request)

## Closing a version

Compara lo que se pidió con lo que se entregó, dice lo que falta y ejecuta las comprobaciones finales.

**Sintaxis**

```text
[ ] Each requirement has a proof
[ ] Each missing part has a reason and a moment
[ ] The changelog says what changes for whoever uses or runs the service
[ ] The suite, the judge, the contract and the version pass
```

**Ejemplo**

```text
python -m pytest -q
204 passed in 14.64s
python tools/judge.py
python tools/contract.py
0 breaking change(s).
python tools/version.py
1.0.0
```

**Cuidado:** "En parte" es una buena respuesta cuando es verdad. En la 1.0, nadie de fuera del proyecto ha seguido el README todavía (Q3). Los tiempos varían con la máquina.

**Aprende:** [Cerrar la versión 1.0.0](../../modules/m08/closing-version-one/README.es.md) · [Documentación](https://keepachangelog.com/en/1.1.0/)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Logs y diagnóstico](../logs-and-diagnosis/README.es.md)
