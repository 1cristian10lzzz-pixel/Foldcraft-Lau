# FoldCraft Renderer

Renderizador Android para Minecraft Java 1.12.2 y Forge 14.23.5.2864, distribuido como plugin instalable de Fold Craft Launcher.

> Importante: este repositorio genera un plugin renderer para FCL. No es el videojuego Minerealism/Minefade, no contiene un proyecto Godot y no genera un launcher Minecraft independiente.

## Estado actual

El repositorio contiene la arquitectura, el perfil de dispositivo ZTE A7050 y una compilación automatizada para ARM64. La primera versión del plugin usa MobileGL como motor OpenGL base, con branding, configuración y perfil de compatibilidad propios de FoldCraft Renderer. Esto es una base técnica explícita, no una afirmación de que todo el motor nativo ya sea código original. Las optimizaciones y cambios propios se incorporan como parches separados y verificables.

Un build exitoso de CI demuestra que el plugin APK se compiló y que el APK debug pasó la verificación de firma; no demuestra que Minecraft/Forge funcione en un teléfono ni que todos los mods sean compatibles. El artefacto solo debe considerarse funcional después de instalarlo en FCL y completar la matriz de pruebas.

## Perfil inicial del dispositivo

- ZTE A7050 (identificado en fichas públicas como Blade A72s / Blade V41 Smart; confirmar el modelo/driver reales en el dispositivo)
- UNISOC Tiger T606
- ARM Mali-G52 MP2
- 4 GB RAM, pantalla 720 × 1600
- ABI arm64-v8a

El perfil usa DirectGLES como backend inicial y limita la cola a 2 frames in flight. Vulkan queda como opción de comparación, no como valor predeterminado, hasta medirlo en el teléfono. Las capacidades reales se confirman desde el driver.

## Prioridades

1. Compatibilidad con Forge 1.12.2 y mods con OpenGL legacy, FBO, shaders y renderizado personalizado.
2. Rendimiento y estabilidad en Mali, con memoria y temperatura controladas.
3. Detección de capacidades y fallback sin anunciar extensiones inexistentes.
4. Optimizaciones seguras de chunks, estado GL, buffers y shaders sin alterar transparencia ni renderers de mods.
5. Diagnóstico de fallos y pruebas reproducibles.

## Compilación

GitHub Actions descarga una revisión fija de MobileGL, inicializa sus submódulos, aplica el perfil FoldCraft y compila un plugin Android arm64-v8a. Produce APK debug y release y conserva el artefacto durante 30 días.

Consulta docs/ANDROID_APK.md para descargar e instalar el plugin. El workflow se ejecuta manualmente, al abrir/actualizar un pull request hacia main y en los pushes relevantes a main.

Para compilar manualmente se necesita Java 17, Android NDK 27.3.13750724, CMake 3.22.1, Gradle 8.10.2 y Android SDK 34/Build Tools 35.

## Documentación

- Cómo obtener e instalar el APK: docs/ANDROID_APK.md
- docs/RESEARCH.md — motores y técnicas estudiadas.
- docs/ARCHITECTURE.md — capas, backends y política de compatibilidad.
- docs/TEST_PLAN.md — pruebas y benchmarks.
- docs/DEVICE_PROFILE_ZTE_A7050.md — perfil de hardware y decisiones Mali.
- docs/LOG_ANALYSIS_2026-12-01.md — análisis del registro GL del dispositivo.
- docs/RENDERER_AUDIT_2026.md — auditoría comparativa de renderizadores.
- THIRD_PARTY_NOTICES.md — licencias y atribuciones.

## Objetivo de plataforma

- Minecraft Java 1.12.2
- Forge 14.23.5.2864
- Android arm64-v8a
- Java 8 en el runtime del juego
- Fold Craft Launcher con soporte de Renderer Plugin V1/V2

## Referencias

- FCL: https://github.com/FCL-Team/FoldCraftLauncher
- MobileGL: https://github.com/MobileGL-Dev/MobileGL
- MobileGlues: https://github.com/MobileGL-Dev/MobileGlues
- NG-GL4ES: https://github.com/ShirosakiMio/NG-GL4ES
- Mesa: https://gitlab.freedesktop.org/mesa/mesa
- Vintagium/Sodium 1.12.2: https://modrinth.com/mod/vintagium
- VintageFix: https://modrinth.com/project/vintagefix
- Optimización 1.12.x: https://github.com/Xielvanic/usefulmods/blob/main/Performance/Performance112.md

## Incidencia conocida: fixed-function en 1.12.2

Minecraft 1.12.2 usa operaciones OpenGL legacy. MobileGL anuncia un perfil Core y no aporta por sí solo el pipeline fixed-function. En FCL 1.3.4.4+ prueba el plugin externo con la capa oficial SFPEW compatibility layer (renderer plugins) activada en Renderer selection → Advanced. En FCL 1.3.4.9 está desactivada por defecto. No actives SFPEW si Angelica/Actinium u otro mod ya implementa FPE. Esta ruta todavía necesita validación específica con Forge 1.12.2; no se considera certificada por una prueba FCL para otra versión de Minecraft.

El análisis del registro disponible está en docs/LOG_ANALYSIS_2026-12-01.md. El archivo muestra 1.342 errores GL_INVALID_ENUM, pero no incluye GL_VENDOR/GL_RENDERER/GL_VERSION ni identifica el backend. Se necesita un log exportado de FCL para atribuirlos al renderer exacto.
