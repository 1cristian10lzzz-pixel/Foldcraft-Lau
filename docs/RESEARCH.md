# Investigación de renderizadores y optimizaciones para 1.12.2

## Conclusión
No existe un único backend que gane en compatibilidad, extensiones OpenGL y velocidad en todos los móviles. FoldCraft Renderer usará perfiles por capacidades en vez de forzar un backend único.

## Backends estudiados

### MobileGlues — candidato GLES 3.x principal
Implementación GL sobre OpenGL ES 3.x diseñada para Minecraft Java. Su documentación declara soporte para Sodium, Iris/OptiFine y mods con rutinas gráficas propias; incluye conversión GLSL y caché de shaders. Riesgos: requiere GLES 3.x y el soporte depende de GPU, driver, shader y ruta fixed-function. FCL publica LGPL-2.1 para MobileGlues; revisar la versión y avisos exactos antes de enlazar código.

### NG-GL4ES / GL4ES — ruta legacy
GL4ES traduce OpenGL de escritorio a OpenGL ES y es útil para aplicaciones legacy. NG-GL4ES es el fork que FoldCraft Launcher identifica como su renderer GL4ES. Es una referencia para OpenGL 1.x/2.x y fixed-function, pero no ofrece por sí solo el mismo techo de extensiones modernas que GLES 3.x. FCL publica MIT para NG-GL4ES; verificar el LICENSE del commit usado.

### Mesa / Zink
Zink implementa OpenGL sobre Vulkan y puede ofrecer cobertura amplia de funciones GL. Será una ruta experimental/opcional: el coste de traducción, memoria y estabilidad depende del dispositivo. No se integrará Mesa completo en el primer APK.

### SFPEW
FCL 1.3.4.8 trata SFPEW como capa de compatibilidad fixed-function, no como backend completo. La integración enruta EGL y vacía lotes inmediatos en makeCurrent/swap. FCL evita la capa si detecta mods que ya emulan FPE (Angelica/Actinium). No apilar dos emuladores FPE.

## Optimizadores y mods 1.12.2 estudiados

| Proyecto | Técnica útil | Precaución |
|---|---|---|
| Vintagium / Sodium port | Renderizado de chunks, batching, menor trabajo CPU | Requiere funciones GL suficientes; no es transparente para todos los mods |
| VintageFix | Menor uso de memoria y carga de modelos | Puede chocar con otros parches de los mismos métodos |
| FoamFix | Optimizaciones dirigidas y memoria | No duplicar transformaciones |
| VanillaFix | Correcciones y optimizaciones | Revisar compatibilidad Mixin y orden de carga |
| Phosphor / forks | Optimización de iluminación | Probar mods que cambian iluminación |
| BetterFPS | Optimizaciones puntuales | Ganancia depende de perfil y dispositivo |
| Entity/Particle Culling | Evitar dibujar objetos fuera de vista | Culling incorrecto rompe renderers especiales |

Estos mods no son renderers; son referencias para el ecosistema 1.12.2. No se importará código sin revisar licencia, atribución y conflictos.

## Decisiones
1. GLES 3.x como ruta principal candidata, con detección de capacidades y fallback.
2. Ruta legacy para mods OpenGL antiguos.
3. Preservar la semántica y el orden de llamadas GL por defecto; optimizaciones agresivas opt-in.
4. El soporte de shaders se documentará por GPU, shaderpack y versión.
5. No redistribuir código/binarios sin comprobar licencia y avisos.

## Fuentes
- FCL releases: https://github.com/FCL-Team/FoldCraftLauncher/releases
- FCL changelog: https://github.com/FCL-Team/FoldCraftLauncher/blob/main/CHANGELOG.md
- MobileGlues: https://github.com/MobileGL-Dev/MobileGlues
- MobileGlues release: https://github.com/MobileGL-Dev/MobileGlues-release
- NG-GL4ES: https://github.com/ShirosakiMio/NG-GL4ES
- Mesa: https://gitlab.freedesktop.org/mesa/mesa
- Pojav renderer overview: https://github.com/TeamPojavLauncher/teampojavlauncher.github.io/blob/main/markdown/wiki/faq/android/RENDERERS.md
- 1.12.x performance list: https://github.com/Xielvanic/usefulmods/blob/main/Performance/Performance112.md
- VintageFix: https://modrinth.com/project/vintagefix
- FoamFix: https://modrinth.com/mod/foamfix
