# Diagnosticar un fallo

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar con evidencia la capa que falló antes de cambiar el código

## Prerrequisitos

[Logs que responden preguntas](../logs-that-answer-questions/README.es.md), con todo en commits y el servicio escribiendo en `../service.log`.

## Conceptos

"El sistema se cayó" es lo que siente una persona. Pueden ser seis cosas distintas, y cada una se corrige en otro lugar. Si abres el código primero, encontrarás algo que cambiar, porque siempre lo hay, y el fallo sigue.

Haz una pregunta para cada capa, de fuera hacia dentro, y detente en la primera respuesta mala:

| Capa | Pregunta | Evidencia |
|---|---|---|
| 1. Proceso | ¿Está activo, y es la versión que creo? | `GET /health` |
| 2. Disponibilidad | ¿Puede trabajar ahora? | `GET /ready` |
| 3. Base de datos | ¿Por qué no responde? | El campo `reason` en la línea `database unavailable` |
| 4. Migración | ¿Tiene las tablas de esta versión? | `database not migrated` en `/ready` |
| 5. Petición | ¿El servicio falló o rechazó? | El estado de la línea con el número |
| 6. Regla | ¿El rechazo, o el número, es correcto? | El historial y los ejemplos de aceptación |

Cada pregunta cuesta segundos. Anota la evidencia antes de cambiar nada: un reinicio puede ocultar el fallo junto con su causa.

## Ejemplos

Dos fallos que parecen iguales para Ana. Detén el servicio, define una dirección con la contraseña equivocada e inícialo de nuevo. En Bash y en PowerShell, con tu puerto:

```bash
export STOCKHOUSE_DATABASE_URL="postgresql+psycopg://stockhouse:wrong@127.0.0.1:5433/stockhouse"
```

```powershell
$env:STOCKHOUSE_DATABASE_URL = "postgresql+psycopg://stockhouse:wrong@127.0.0.1:5433/stockhouse"
```

Desde la otra terminal, pregunta a las capas e intenta iniciar sesión:

```bash
python call.py nobody GET /health
python call.py nobody GET /ready
python call.py nobody POST /login username=ana password=practice-only
```

Después repítelo con la contraseña correcta y el puerto 1, donde nada escucha. Así se ve una base de datos detenida, y funciona sin Docker.

## Resultados esperados

Las tres respuestas fueron iguales las dos veces, salvo los números de las peticiones. Ejecutado en Linux con PostgreSQL 17 en Docker:

```text
200 {"status":"ok","version":"0.6.0"} 4f1e7aa15159c824
503 {"status":"database unavailable"} 19fc55f9422fcb54
503 {"type":"/problems/unavailable","title":"The service cannot work now","status":503,"detail":"Nothing was changed. Try again later."} 43a41db0e18dd67a
```

El log las separa. Este es el campo `reason` de la primera ejecución y de la segunda:

```text
connection failed: connection to server at "127.0.0.1", port 5433 failed: FATAL:  password authentication failed for user "stockhouse"
connection failed: connection to server at "127.0.0.1", port 1 failed: Connection refused
```

En el primer caso la base de datos está activa y dice que no, así que reiniciarla no sirve: la configuración está mal. En el segundo nadie responde, así que mira la base de datos o el puerto. El cliente no recibe nada de esto, porque no podría hacer nada con ello. Define otra vez la dirección correcta antes de continuar.

## Errores comunes

Cambiar dos cosas a la vez: si funciona, no sabes por qué. Leer solo la última línea del log: busca la primera que está mal. Confiar solo en `/health`: está activo con la contraseña equivocada. No ver el fallo con la contraseña equivocada: algunos PostgreSQL instalados aceptan conexiones locales sin comprobarla, así que usa el puerto 1. No encontrar `reason`: `/ready` escribe solo su estado, así que envía también una petición que necesite la base de datos.

## Seguridad

Investiga con comandos que solo leen. Durante un fallo, un `DELETE` o un `downgrade` escrito con prisa hace más daño que el fallo. Y antes de pegar un log en una issue, léelo: `reason` tiene la dirección del servidor y el nombre de su usuario.

## Actividad guiada

Llegan tres quejas. Para cada una, provoca el fallo, recorre las capas y escribe tres líneas: la evidencia, la capa y lo primero que harías. Predice antes de mirar.

1. "Nadie puede iniciar sesión, y la pantalla dice que el servicio falló." Añade este texto al final de la dirección correcta, inicia el servicio e intenta entrar. Apunta a un esquema que no existe, y tus datos quedan intactos:

```text
?options=-csearch_path%3Dnowhere
```

2. "Tenemos 65 cables, un cliente quiere todos, y el sistema dice que no." Con la dirección correcta, cambia `-change > available` por `-change >= available` en `app/rules.py`. Reinicia y vende tantos cables como `GET /products/CABLE-10/balances` dice que están disponibles.
3. "El historial de los interruptores no se abre. El de las lámparas sí." En la función `page` de `app/catalog.py`, borra ` if len(rows) > limit else None`. Reinicia y lee `GET /products/SWITCH-1/movements` y el de `LAMP-E27`.

Deshaz los cambios con `git restore app` y compara con la [respuesta](../answers/README.es.md#diagnosticar-un-fallo).

## Resumen

Proceso, disponibilidad, base de datos, migración, petición, regla. Una pregunta para cada una, la evidencia por escrito, y el código solo cuando la evidencia lo señala.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Logs que responden preguntas](../logs-that-answer-questions/README.es.md) · [Siguiente: De una issue a la corrección](../from-issue-to-fix/README.es.md)
