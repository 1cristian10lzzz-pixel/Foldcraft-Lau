# Plan de pruebas

## Entorno fijo
- Minecraft Java 1.12.2
- Forge 14.23.5.2864
- Java 8
- Fold Craft Launcher compatible con el formato de plugin renderer original (validar versión exacta en el dispositivo)
- Android arm64-v8a inicial

## Matriz de hardware
Registrar SoC, GPU exacta, driver, Android, GLES/Vulkan, RAM, resolución, temperatura, backend y configuración. Cobertura mínima Adreno y Mali. PowerVR se añadirá al disponer de dispositivo de prueba.

## Casos
### Arranque
- Vanilla 1.12.2 y Forge limpio.
- Forge con 1, 20 y 100+ mods.
- Pérdida/recreación de contexto EGL.
- Cambio de renderer y regreso al launcher.
- Memoria insuficiente y fallo al cargar biblioteca.

### Compatibilidad gráfica
- Texturas animadas, atlas y mipmaps.
- Transparencia de agua, hojas, partículas y cristales.
- FBO, depth/stencil y render-to-texture.
- Shaders GLSL, resource packs y reload.
- VBO/VAO, display lists y fixed-function.
- Entidades, tile entities, mapas, GUI y renderers de terceros.
- Resize, rotación y cambio de resolución.

### Mods de referencia
Vintagium (si se cumplen requisitos GL), OptiFine como caso de compatibilidad, JourneyMap y mods con renderizado propio, mods de iluminación/culling, VintageFix/FoamFix/VanillaFix en una matriz separada para detectar conflictos.

### Rendimiento
Medir FPS medio, 1% low, frame time p50/p95/p99, CPU del hilo render y chunks, draw calls, cambios de estado, memoria GPU estimada, caché de shaders, carga inicial, reload, consumo en reposo con FPS limitado y temperatura tras 20 minutos.

## Criterios para release estable
- Cero crashes reproducibles en la matriz de arranque.
- Sin artefactos críticos en pruebas de compatibilidad.
- Sin regresión grave de FPS/frame time frente al backend de referencia en el mismo dispositivo.
- Fallback automático probado.
- APK/plugin firmado y verificable.
- Logs y configuración incluidos en el artefacto.

Los resultados se publicarán con dispositivo, driver, configuración y versión exactos. No se compararán FPS entre teléfonos distintos como equivalentes.


## Perfil de rendimiento Mali (no asumir ganancias)

Para cada escena, guardar FPS medio y 1% low; frame time p50/p95/p99 en ms; tiempo de carga inicial y recarga de recursos/shaders; memoria Java, nativa y gráfica estimada; temperatura y frecuencia si el sistema la expone; backend, topología, frames in flight, driver y extensiones; errores GL por tipo y número de crashes.

Matriz A/B obligatoria: GLES monolith 2 frames, GLES inproc 2 frames, GLES inproc 3 frames; Vulkan solo si POST pasa y se repite la misma matriz. Realizar al menos tres ejecuciones por caso, misma semilla, mundo, distancia de renderizado, mods, resolución y duración. Comparar mediana y dispersión, no un único pico.

## Pruebas de estrés adicionales
- Cambio repetido de pantalla completa/rotación y recreación de EGL surface.
- Entrar/salir de mundos, dimensiones, menús e inventario repetidamente.
- Recarga de resource packs y shaders varias veces.
- Carga de mundo con chunks y entidades abundantes.
- Memoria baja: presión de caché, liberar y reconstruir recursos.
- Sesión de 20-30 minutos para detectar throttling y pérdida de rendimiento.
- Cierre normal, cierre forzado y segundo arranque para validar recuperación.

## Diagnóstico obligatorio

Guardar GL_VENDOR, GL_RENDERER, GL_VERSION, GLSL, EGL, lista de extensiones, Vulkan device/API si existe, Android API/ABI, versión de plugin y commit del motor. Adjuntar logcat MobileGL, MobileGLServer y buffer crash si el proceso cae. El POST del plugin es un prechequeo del driver; no sustituye la prueba Minecraft/Forge ni equivale a certificación Khronos CTS.

## Matriz de selección de renderer (añadida 30-11-2026)

Objetivo de versión: Minecraft 1.12.2 + Forge 14.23.5.2864. No inferir compatibilidad por el número OpenGL anunciado.

| Perfil | Renderer | Compatibilidad legacy | Estado |
|---|---|---|---|
| A | GL4ES integrado en FCL | Backend legacy de referencia | Baseline obligatorio |
| B | MobileGL DirectGLES monolith + SFPEW oficial FCL | Fixed-function a validar | Experimental |
| C | MobileGL DirectGLES inproc + SFPEW oficial FCL | Fixed-function a validar | Experimental |
| D | MobileGL DirectVulkan + SFPEW oficial FCL | Solo si POST Vulkan pasa | Experimental |
| E | Zink integrado en FCL | Extensiones GL sobre Vulkan | Control opcional; no default |

Para plugins externos, SFPEW puede requerir activación desde Advanced Settings del selector de renderers de FCL; confirmar versión exacta de FCL y que no esté instalado un mod que ya emule FPE (Angelica/Actinium). No instalar una segunda capa propia.

### Compatibilidad legacy obligatoria
- Display lists: crear, compilar, llamar y borrar.
- Client arrays, VBO/VAO y transiciones entre ambos.
- Matrices fixed-function, alpha test, texture combiners y estados de iluminación.
- Blend/depth/stencil, FBO, readback y mipmaps.
- Restauración de estado después de GUI, JEI, entidades y renderers de mods.

### Comparación de rendimiento
Tres pasadas por perfil, misma escena y configuración; registrar FPS medio, 1% low, frame time p50/p95/p99, carga inicial, reload, memoria, temperatura y throttling. Mantener sesiones de 20–30 minutos. No publicar ganancias hasta comparar con baseline A en el mismo teléfono.

No existe todavía resultado de compatibilidad en el ZTE ni benchmark real. El informe documental es docs/RENDERER_AUDIT_2026.md.
