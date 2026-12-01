# FoldCraft Renderer

Renderizador Android para **Minecraft Java 1.12.2** y **Forge 14.23.5.2864**, distribuido como plugin instalable de Fold Craft Launcher.

## Estado actual

El repositorio ya contiene la arquitectura, el perfil del dispositivo ZTE A7050 y una compilación automatizada para ARM64. La primera versión del plugin usa **MobileGL como motor OpenGL base**, con branding, configuración y perfil de compatibilidad propios de FoldCraft Renderer. Esto es una base técnica explícita, no una afirmación de que todo el motor nativo ya sea código original. Las optimizaciones y cambios propios se incorporarán como parches separados y verificables.

**Todavía no se ha validado un APK en el teléfono ni con un conjunto real de mods.** El artefacto solo se considerará funcional después de compilar, instalar, arrancar Minecraft 1.12.2/Forge y completar la matriz de pruebas.

## Perfil inicial del dispositivo

- ZTE A7050 (identificado en fichas públicas como Blade A72s / Blade V41 Smart)
- UNISOC Tiger T606
- ARM Mali-G52 MP2
- 4 GB RAM, pantalla 720 × 1600
- ABI `arm64-v8a`

El perfil usa `DirectGLES` como backend inicial y limita la cola a 2 frames in flight. Vulkan queda como opción de comparación, no como valor predeterminado, hasta medirlo en el teléfono. Las capacidades reales se confirmarán desde el driver.

## Prioridades

1. Compatibilidad con Forge 1.12.2 y mods con OpenGL legacy, FBO, shaders y renderizado personalizado.
2. Rendimiento y estabilidad en Mali, con memoria y temperatura controladas.
3. Detección de capacidades y fallback sin anunciar extensiones inexistentes.
4. Optimizaciones seguras de chunks, estado GL, buffers y shaders sin alterar transparencia ni renderers de mods.
5. Diagnóstico de fallos y pruebas reproducibles.

## Referencias técnicas

- MobileGL: implementación de OpenGL de escritorio con backends GLES/Vulkan; motor base de la primera iteración.
- MobileGlues: referencia de compatibilidad GLES y traducción GLSL.
- NG-GL4ES/GL4ES: referencia para OpenGL legacy.
- Mesa/Zink: referencia de OpenGL sobre Vulkan.
- Vintagium/Sodium 1.12.2: referencia de batching y renderizado de chunks.
- FoamFix, VintageFix, VanillaFix, Phosphor y BetterFPS: referencias de optimización del ecosistema 1.12.2.

No se mezclan todos los motores dentro de un único binario. Se estudian sus técnicas y se evita duplicar capas de compatibilidad. Se respetan licencias y atribuciones.

## Compilación

GitHub Actions descarga una revisión fija de MobileGL, inicializa sus submódulos, aplica el perfil FoldCraft y compila un plugin Android `arm64-v8a`. El APK se publica como artefacto de la ejecución de Actions, no como release estable automática.

Workflow: `.github/workflows/android-plugin.yml`

Para compilar manualmente se necesita Java 17, Android NDK `27.3.13750724`, CMake `3.22.1`, Gradle compatible con AGP 8.6 y Python 3.

## Documentación

- `docs/RESEARCH.md` — motores y técnicas estudiadas.
- `docs/ARCHITECTURE.md` — capas, backends y política de compatibilidad.
- `docs/TEST_PLAN.md` — pruebas y benchmarks.
- `docs/DEVICE_PROFILE_ZTE_A7050.md` — perfil de hardware y decisiones Mali.
- `THIRD_PARTY_NOTICES.md` — licencias y atribuciones.

## Objetivo de plataforma

- Minecraft Java 1.12.2
- Forge 14.23.5.2864
- Android arm64-v8a
- Java 8 en el runtime del juego
- FoldCraft Launcher con soporte de Renderer Plugin V1/V2

## Referencias

- FCL: https://github.com/FCL-Team/FoldCraftLauncher
- MobileGL: https://github.com/MobileGL-Dev/MobileGL
- MobileGlues: https://github.com/MobileGL-Dev/MobileGlues
- NG-GL4ES: https://github.com/ShirosakiMio/NG-GL4ES
- Mesa: https://gitlab.freedesktop.org/mesa/mesa
- Vintagium: https://modrinth.com/mod/vintagium
- VintageFix: https://modrinth.com/project/vintagefix
- Optimización 1.12.x: https://github.com/Xielvanic/usefulmods/blob/main/Performance/Performance112.md


## Incidencia conocida: fixed-function en 1.12.2

Minecraft 1.12.2 usa operaciones OpenGL legacy. MobileGL anuncia un perfil Core y no aporta por sí solo el pipeline fixed-function. En FCL 1.3.4.4+ prueba el plugin externo con la capa oficial **SFPEW compatibility layer (renderer plugins)** activada en Renderer selection → Advanced. En FCL 1.3.4.9 está desactivada por defecto. No actives SFPEW si Angelica/Actinium u otro mod ya implementa FPE. Esta ruta todavía necesita validación específica con Forge 1.12.2; no se considera certificada por la prueba FCL de 1.8.9.

El análisis del último registro está en `docs/LOG_ANALYSIS_2026-12-01.md`. El archivo muestra 1.342 errores GL_INVALID_ENUM, pero no incluye GL_VENDOR/GL_RENDERER/GL_VERSION ni identifica el backend. Se necesita el log exportado de FCL para atribuirlos al renderer exacto.
