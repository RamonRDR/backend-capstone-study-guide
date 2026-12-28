# Gobernanza del repositorio y CI

[English](0009-repository-governance.md) · [Português](0009-repository-governance.pt-BR.md) · [Español](0009-repository-governance.es.md)

**Estado:** propuesta en el PR de fundación y aceptada solo con su squash autorizado.

Todo PR pasa por los mismos gates: alcance aprobado, base verificada, rama enfocada, implementación con pruebas, logs de Actions leídos en el HEAD exacto, Codex Review en el HEAD exacto, hallazgos corregidos y revalidados, auditoría final separada, autorización explícita del squash y verificación de `main` después del merge. Sin push directo a `main`, auto-merge, bypass, force push ni conversaciones de revisión sin resolver. Una señal verde no es autorización, y ningún check se desactiva para hacer merge. Los commits usan Conventional Commits en inglés y el correo noreply del mantenedor.

Un PR puede reunir los módulos de un mismo sprint, con al menos un commit por módulo. Quienes colaboran pueden escribir en paralelo, cada uno en su carpeta; un solo integrador cambia los archivos comunes, revisa el conjunto y responde por el PR.

CI tiene dos jobs y cuatro checks, cada job en Ubuntu y Windows. `Repository Quality` usa solo la biblioteca estándar. `Project Smoke` prueba y ejecuta todos los hitos de Stockhouse con un PostgreSQL desechable: en Ubuntu, con el archivo Compose de la guía; en Windows, con el PostgreSQL instalado en el runner. Las actions están fijadas por SHA, con permiso de solo lectura y límite de tiempo. El ruleset exige los cuatro nombres de checks, así que cambiar el nombre de un job bloquea todos los PR.

Los cambios pasan por un ADR revisado, y las versiones anteriores se conservan.
