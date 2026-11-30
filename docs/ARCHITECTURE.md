# Arquitectura propuesta

## Integración FCL
FoldCraft Launcher detecta renderers V2 como APK plugin. El descriptor declara displayName, rendererId, rutas EGL/GL, bibliotecas adicionales, variables de entorno y límites de versión. FCL resuelve las rutas dentro del directorio nativo del APK y configura POJAV_RENDERER y variables de entorno al iniciar el juego.

Objetivo: Minecraft 1.12.2, Forge 14.23.5.2864, Java 8 y Android arm64-v8a inicial.

## Capas
1. Plugin FCL V2: descriptor, configuración, ABI y carga de bibliotecas.
2. Bootstrap nativo: validar ABI, GPU, GLES/Vulkan, EGL y dependencias.
3. Backend GL: implementación de OpenGL de escritorio sobre GLES/Vulkan. No simular extensiones no implementadas.
4. Compatibilidad legacy: fixed-function, matrices, display lists y estado GL heredado solo donde sea necesario.
5. Optimizador: caché, batching, culling y frame pacing detrás de interruptores individuales.
6. Diagnóstico: logs acotados, fingerprint del driver, capacidades, errores GL y motivo del fallback.

## Selección de perfil
- Si GLES 3.x y las pruebas pasan, usar perfil GLES3.
- Si faltan capacidades o un mod exige funciones legacy no cubiertas, seleccionar ruta legacy.
- Si se detecta Angelica/Actinium, no superponer otra emulación FPE.
- Zink/Vulkan será experimental y nunca requisito para iniciar Minecraft.
- Si falla la creación del contexto, liberar recursos parciales y devolver un error recuperable.

## Invariantes
- Preservar orden de dibujo para transparencia y blending.
- Preservar depth, stencil, scissor, color mask, matrices, viewport y framebuffer.
- No asumir que los mods solo usan la API vanilla.
- No mover operaciones entre hilos sin conocer las reglas de EGL/GL.
- Invalidar cachés al recargar recursos, cambiar mundo, redimensionar o perder contexto.
- No reutilizar handles GL tras recrear contexto.
- No ocultar entidades o tile entities si la visibilidad no puede probarse de forma conservadora.

## Fases técnicas
### A — Compatibilidad y medición
Crear contexto EGL, comprobar extensiones, registrar trazas GL, corregir shader translation/FBO/sincronización y establecer benchmarks reproducibles.

### B — Rendimiento seguro
Caché de estado GL con invalidación, batching sin reordenar transparencia, frustum culling conservador, reutilización de buffers con límites y caché de shaders controlada.

### C — Optimización avanzada
Occlusion culling tras validar geometría, multi-draw/indirect solo si la extensión existe y el driver pasa pruebas, escalado de resolución y frame pacing configurables.

## Condiciones de aceptación
- Vanilla y Forge 1.12.2 arrancan.
- Fallo de una optimización no tumba el backend.
- Existe modo compatibilidad para desactivar optimizaciones.
- No se alteran mundos, paquetes de recursos ni archivos de mods.
