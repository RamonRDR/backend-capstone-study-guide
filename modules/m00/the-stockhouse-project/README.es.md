# El proyecto Stockhouse

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Orientarte en los hitos de Stockhouse y comparar uno con el siguiente

## Prerrequisitos

[El cliente y el pedido](../the-client-and-the-request/README.es.md) y [Git](https://git-scm.com/downloads).

## Conceptos

Stockhouse es el servicio que responde al pedido de Marina: una API que sabe qué hay en cada almacén. En esta guía crece en siete hitos. Un hito es una versión que funciona de principio a fin, aunque haga poco.

| Hito | Listo después de | Qué puede hacer |
|---|---|---|
| 0.1 | M02 | Decir si está activo y listo para trabajar |
| 0.2 | M03 | Crear sus tablas con una migración y cargar datos de ejemplo |
| 0.3 | M04 | Registrar entradas, salidas, transferencias y reservas |
| 0.4 | M05 | Pedir inicio de sesión y registrar quién hizo qué |
| 0.5 | M06 | Demostrar sus reglas con una suite de pruebas completa |
| 0.6 | M07 | Iniciar con un comando y pasar por un pipeline |
| 1.0 | M08 | Estar documentado, demostrado y entregado |

Cada hito es una carpeta completa, no una lista de cambios. Si te atascas, puedes comparar tu versión con la terminada, o copiar la terminada y seguir desde ahí. La carpeta muestra una buena solución, no la única.

## Ejemplos

Descarga la guía y copia el primer hito en una carpeta tuya, junto a ella:

```bash
git clone https://github.com/RamonRDR/backend-capstone-study-guide.git
cp -r backend-capstone-study-guide/stockhouse/0.1 my-stockhouse
```

En PowerShell, la copia es:

```powershell
Copy-Item -Recurse backend-capstone-study-guide/stockhouse/0.1 my-stockhouse
```

Abre `my-stockhouse/app/__init__.py`, cambia la versión a `0.1.1` y guarda. Después pide a Git la diferencia entre las dos carpetas. No necesitan ser un repositorio:

```bash
git diff --no-index backend-capstone-study-guide/stockhouse/0.1 my-stockhouse
```

## Resultados esperados

Las líneas que empiezan con el signo menos están en el hito, y las que tienen el signo más están en tu copia:

```diff
 """Stockhouse: stock of a fictional company with more than one warehouse."""
-__version__ = "0.1.0"
+__version__ = "0.1.1"
```

El mismo comando compara dos hitos, por ejemplo 0.1 con 0.2, cuando llegues a M03. Añade `--stat` para ver solo los nombres de los archivos que cambiaron. Empieza por ahí: la lista de archivos dice dónde mirar.

## Errores comunes

Editar los archivos dentro de `stockhouse/0.1`: pierdes la versión con la que comparar. Trabaja solo en `my-stockhouse`. Copiar el siguiente hito antes de intentarlo: tendrás el código, pero no la decisión. Comparar después de ejecutar el servicio: Python crea carpetas `__pycache__`, que también aparecen en la diferencia y se pueden ignorar.

## Seguridad

La guía también tiene carpetas con defectos plantados, como `practice/defects`. Están mal a propósito, y cada uno lo avisa. No copies código de ahí.

## Actividad guiada

Vuelve a poner la versión `0.1.0`. Después lee los cuatro archivos de `my-stockhouse/app`, que juntos tienen menos de 90 líneas, y responde:

1. ¿Qué archivo es el único que sabe cómo llegar a PostgreSQL?
2. ¿De dónde viene la dirección de la base de datos, y qué pasa cuando falta?
3. ¿Qué frases del mensaje de Marina resuelve ya el hito 0.1?

Compara con la [respuesta](../answers/README.es.md#el-proyecto-stockhouse).

## Resumen

Stockhouse crece en siete versiones completas. Trabaja en tu copia, deja los hitos intactos y usa `git diff --no-index` para ver qué separa uno del otro.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: El cliente y el pedido](../the-client-and-the-request/README.es.md) · [Siguiente: Preparar el entorno](../preparing-the-environment/README.es.md)
