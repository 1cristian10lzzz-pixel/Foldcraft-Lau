# Plan de pruebas

## Entorno fijo
- Minecraft Java 1.12.2
- Forge 14.23.5.2864
- Java 8
- FoldCraft Launcher 1.3.4.8 o posterior con Renderer Plugin V2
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
