# Plan de implementación

[English](implementation-plan.md) · [Português](implementation-plan.pt-BR.md) · [Español](implementation-plan.es.md)

Un PR puede reunir los módulos de un mismo sprint, con al menos un commit por módulo. Quienes colaboran pueden escribir en paralelo, cada uno en su carpeta; un solo integrador cambia los archivos comunes, revisa el conjunto y responde por el PR.

1. **Fundación:** este sprint, con un solo autor, fija la estructura, los ID, las verificaciones y los límites de cada lección.
2. **Módulo modelo:** M00 define el tono, el formato de las lecciones y el verificador que siguen los demás módulos.
3. **Sprints en paralelo (3 a 6):** los hitos de Stockhouse del sprint se terminan primero, por un solo autor. Después, las lecciones se escriben en paralelo, siguiendo el modelo y el mapa de superposición. Las evaluaciones llegan después de las lecciones a las que se refieren.
4. **Sprints de cierre (7 a 9):** un solo autor revisa el conjunto, termina el contrato, publica la presentación y prepara la release.

Si el PR resulta demasiado grande para revisarlo bien, los siguientes vuelven a tener un módulo cada uno.
