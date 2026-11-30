# FoldCraft Renderer

Renderizador Android para Minecraft Java 1.12.2, integrado como plugin V2 de Fold Craft Launcher.

**Estado:** investigación y arquitectura inicial. No es todavía un binario instalable ni un motor gráfico terminado. No se publicará como funcional hasta superar compilación, arranque y pruebas reales con mods.

## Prioridades

1. Compatibilidad con Forge 1.12.2 y mods que usan OpenGL legacy, FBO, shaders y renderizado personalizado.
2. Rendimiento y estabilidad en Android, comenzando por arm64-v8a y GPUs Adreno/Mali.
3. Backend GLES 3.x principal y ruta legacy compatible; selección según capacidades reales.
4. No modificar recursos ni código de los mods; fallback y diagnóstico para aislar conflictos.
5. Distribución mediante Renderer Plugin V2 de FCL.

## Referencias técnicas

- MobileGlues: GLES 3.x, conversión GLSL, caché de shaders y mods con renderizado personalizado.
- NG-GL4ES/GL4ES: compatibilidad OpenGL legacy y fallback GLES.
- Mesa/Zink: referencia de extensiones OpenGL sobre Vulkan; opcional.
- SFPEW: capa fixed-function cuando sea necesaria para mods antiguos.
- Vintagium/Sodium 1.12.2: batching y optimización del renderizado de chunks.
- FoamFix, VintageFix, VanillaFix, Phosphor y BetterFPS: optimizaciones del ecosistema 1.12.2, sin duplicar sus parches.

No se copiará código sin revisar licencia, atribución y compatibilidad. El proyecto combinará técnicas, no ensamblará binarios ajenos sin permiso.

## Objetivo de plataforma

- Minecraft Java 1.12.2
- Forge 14.23.5.2864
- Android arm64-v8a inicial
- Java 8
- FoldCraft Launcher 1.3.4.8 o posterior compatible

## Estructura

- docs/RESEARCH.md — referencias y licencias
- docs/ARCHITECTURE.md — backends y pipeline
- docs/TEST_PLAN.md — matriz de pruebas
- plugin/ — descriptor V2 de FCL
- native/ — motor nativo
- .github/workflows/ — builds reproducibles

## Referencias

- FCL: https://github.com/FCL-Team/FoldCraftLauncher
- Plugin V2: https://github.com/ShirosakiMio/FCLRendererPlugin
- MobileGlues: https://github.com/MobileGL-Dev/MobileGlues
- NG-GL4ES: https://github.com/ShirosakiMio/NG-GL4ES
- Mesa: https://gitlab.freedesktop.org/mesa/mesa
- VintageFix: https://modrinth.com/project/vintagefix
- Optimización 1.12.x: https://github.com/Xielvanic/usefulmods/blob/main/Performance/Performance112.md
