# Instrucciones para agentes

[English](../../AGENTS.md) · [Português](AGENTS.pt-BR.md) · [Español](AGENTS.es.md)

Todo PR pasa por los mismos gates: alcance aprobado, base verificada, rama enfocada, implementación con pruebas, logs de Actions leídos en el HEAD exacto, Codex Review en el HEAD exacto, hallazgos corregidos y revalidados, auditoría final separada, autorización explícita del squash y verificación de `main` después del merge. Sin push directo a `main`, auto-merge, bypass, force push ni conversaciones de revisión sin resolver. Una señal verde no es autorización, y ningún check se desactiva para hacer merge. Los commits usan Conventional Commits en inglés y el correo noreply del mantenedor.

Un PR puede reunir los módulos de un mismo sprint, con al menos un commit por módulo. Quienes colaboran pueden escribir en paralelo, cada uno en su carpeta; un solo integrador cambia los archivos comunes, revisa el conjunto y responde por el PR.

- Lee la [constitución](../specs/project-foundation/constitution.es.md), la [especificación](../specs/project-foundation/specification.es.md) y el [mapa de superposición](../specs/project-foundation/overlap-map.es.md) antes de escribir contenido.
- Los validadores y sus pruebas usan solo la biblioteca estándar de Python.
- Las actions se fijan por el SHA completo del commit, con permiso de solo lectura por defecto.
- Mantén los tres idiomas iguales en objetivos, secuencia, código y resultados.
- Toda actividad se publica con su respuesta o solución comentada, en los tres idiomas.
- Usa datos ficticios. Nada de credenciales reales, datos personales, servicios de pago ni enlaces privados.
- El código de estudiantes nunca se ejecuta en CI.
- Toda carpeta `stockhouse/<hito>` funciona por sí sola. Haz en todos los hitos, en el mismo PR, una corrección que afecta a varios.
- Marca un ejemplo con un defecto plantado en el archivo y junto a su enlace.
- Indica cómo se comprobó cada ejemplo: ejecutado en CI, ejecutado localmente o solo analizado.
- Informa todo lo que no se verificó.
- El ruleset exige los cuatro nombres de checks de `.github/workflows/quality.yml`. No los cambies.
