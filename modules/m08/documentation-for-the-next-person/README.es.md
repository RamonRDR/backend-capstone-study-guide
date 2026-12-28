# Documentación para la próxima persona

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escribir un README y una página de operación que permitan a otra persona ejecutar el servicio

## Prerrequisitos

[De una issue a la corrección](../from-issue-to-fix/README.es.md), con todo en commits y el README que corregiste en M07. Añade la línea `*.dump` a `.gitignore`: deja fuera de Git las copias de la base de datos de esta lección.

## Conceptos

En M07 tu README pasó en una máquina limpia, contigo delante. La próxima persona tiene menos que eso: un problema, poco tiempo y nadie a quien preguntar. Dos páginas sirven para dos momentos:

| Página | Quién la lee | Orden |
|---|---|---|
| `README.md` | Alguien que llega y quiere verlo funcionando | Qué es, iniciar, si no inicia, cambiar, dónde buscar |
| `docs/operation.md` | Alguien que lo cuida, muchas veces con un fallo delante | Por síntoma, no por componente |

"Por síntoma" quiere decir que la persona busca lo que ve, "503, database unavailable", porque todavía no sabe que el tema se llama "configuración de la conexión".

Una página tiene un costo: envejece en silencio. Así que escribe solo comandos que ejecutaste, y enlaza lo demás en lugar de repetirlo.

## Ejemplos

La sección que nadie prueba es la copia de los datos. Constrúyela haciéndola. Con Docker, copia la base de datos y restáurala en **otra**, llamada `rehearsal`:

```bash
docker compose exec database pg_dump --username stockhouse --format custom --file /tmp/stockhouse.dump stockhouse
docker compose cp database:/tmp/stockhouse.dump stockhouse.dump
docker compose cp stockhouse.dump database:/tmp/restore.dump
docker compose exec database createdb --username stockhouse rehearsal
docker compose exec database pg_restore --username stockhouse --dbname rehearsal --exit-on-error /tmp/restore.dump
```

Sin Docker, crea la otra base de datos como administrador, con `CREATE DATABASE rehearsal OWNER stockhouse;`. Después usa los programas que vinieron con tu PostgreSQL:

```bash
pg_dump --dbname postgresql://stockhouse:practice-only@127.0.0.1:5432/stockhouse --format custom --file stockhouse.dump
pg_restore --dbname postgresql://stockhouse:practice-only@127.0.0.1:5432/rehearsal --exit-on-error stockhouse.dump
```

En una tercera terminal, cambia el final de `STOCKHOUSE_DATABASE_URL` de `/stockhouse` a `/rehearsal` y pregunta a la copia:

```bash
python tools/sql.py "SELECT count(*) FROM movements"
python tools/sql.py queries/disagreements.sql
python tools/sql.py queries/what-happened.sql
```

## Resultados esperados

En Linux con PostgreSQL 17 en Docker, solo con los datos de ejemplo en el original. La tuya tiene más líneas:

```text
count
7
(1 rows)
product_id  warehouse_id  balance  history
(0 rows)
day         reason      change  balance
2026-11-03  purchase    40      40
2026-11-10  sale        -12     28
2026-11-30  correction  -3      25
(3 rows)
```

Compara el recuento con la misma consulta en el original. Ahora tienes una frase para la página que pocos servicios pueden escribir: "esta copia se restauró este día, con este número de movimientos". `pg_dump` hace una [copia consistente](https://www.postgresql.org/docs/17/app-pgdump.html) mientras el servicio trabaja, así que nadie tiene que dejar de vender.

## Errores comunes

"aborting because of server version mismatch": tu `pg_dump` es más antiguo que el servidor. Usa el de PostgreSQL 17. "database rehearsal already exists": el último ensayo no se eliminó. Escribir "configura bien la base de datos": quien lee no sabe qué es "bien", así que escribe el comando y lo que debe aparecer. Contar la historia del proyecto antes del primer comando.

## Seguridad

La copia tiene los nombres de las personas y los hashes de sus contraseñas, así que protégela como la base de datos y déjala fuera de Git. Restaura solo en una base de datos creada para eso, nunca encima de la que está en uso, y lee el nombre dos veces antes de `dropdb`. Con una contraseña real, no la escribas en el comando, porque la terminal la guarda.

## Actividad guiada

1. Una persona del equipo hizo la copia con una opción más, `--schema-only`. El archivo tiene 15 KB, y `pg_restore` termina sin error. Predice qué responde cada una de las tres preguntas de arriba en esa copia. ¿Cuál es peligrosa? Compruébalo en una base de datos llamada `rehearsal2` y elimina las dos al final, con `docker compose exec database dropdb --username stockhouse rehearsal2`, o con `DROP DATABASE rehearsal2;` sin Docker.
2. Escribe `docs/operation.md` con estas partes: está funcionando, cómo leer el log, qué hacer por síntoma, copiar y restaurar, añadir a una persona, una persona se va, volver a una versión anterior. Para los síntomas, usa tus notas de [Diagnosticar un fallo](../diagnosing-a-failure/README.es.md). Después comprueba que tu README responde a sus cinco preguntas y que cada enlace abre.
3. Prueba las dos con alguien que no conoce el proyecto. Da tres tareas: iniciar el servicio y encontrar la cantidad de lámparas, con un reloj (Q3 permite 15 minutos); descubrir por qué se detuvo, después de que lo inicies con el puerto 1 en la dirección; hacer una copia y demostrar que se puede restaurar. No hables. Anota cada lugar donde la persona se detiene y corrige la página, no a la persona. Si no hay nadie, hazlo mañana, en una carpeta nueva y una terminal nueva, copiando solo lo que dicen las páginas.

Compara con la [respuesta](../answers/README.es.md#documentación-para-la-próxima-persona).

## Resumen

El README es para quien llega, y la página de operación es para quien tiene un problema. Escribe solo comandos que ejecutaste, restaura una copia antes de confiar en ella y deja que otra persona encuentre lo que falta.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: De una issue a la corrección](../from-issue-to-fix/README.es.md) · [Siguiente: La demostración](../the-demonstration/README.es.md)
