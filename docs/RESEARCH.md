# Investigación de renderizadores y optimizaciones para 1.12.2

## Conclusión
No existe un único backend que gane en compatibilidad, extensiones OpenGL y velocidad en todos los móviles. FoldCraft Renderer usará perfiles por capacidades en vez de forzar un backend único.

## Backends estudiados

### MobileGL — base del primer plugin FoldCraft
MobileGL implementa OpenGL de escritorio sobre GLES o Vulkan mediante capas de frontend, estado GL/EGL y backend. La guía de compilación del proyecto fija NDK 27.3.13750724, JDK 17, Gradle 8.10.2, Android SDK 34 y CMake 3.22.1; el plugin Android requiere `android-plugin/` y su build oficial usa `buildDisaggregated=ON` y `buildDisaggregatedInproc=ON` para la ruta in-process. Android requiere API 26 o superior y ARM64 en esta configuración. No se debe anunciar como motor original de FoldCraft: es la base upstream sobre la que se añaden branding y configuración. Su documentación recomienda validar capabilities, CTS/Piglit/POST y trazas por backend/driver; la compatibilidad efectiva depende de GPU, GLES/Vulkan y workload.

### MobileGlues — candidato GLES 3.x principal
Implementación GL sobre OpenGL ES 3.x diseñada para Minecraft Java. Su documentación declara soporte para Sodium, Iris/OptiFine y mods con rutinas gráficas propias; incluye conversión GLSL y caché de shaders. Riesgos: requiere GLES 3.x y el soporte depende de GPU, driver, shader y ruta fixed-function. FCL publica LGPL-2.1 para MobileGlues; revisar la versión y avisos exactos antes de enlazar código.

### NG-GL4ES / GL4ES — ruta legacy
GL4ES traduce OpenGL de escritorio a OpenGL ES y es útil para aplicaciones legacy. NG-GL4ES es el fork que FoldCraft Launcher identifica como su renderer GL4ES. Es una referencia para OpenGL 1.x/2.x y fixed-function, pero no ofrece por sí solo el mismo techo de extensiones modernas que GLES 3.x. FCL publica MIT para NG-GL4ES; verificar el LICENSE del commit usado.

### Mesa / Zink
Zink implementa OpenGL sobre Vulkan y puede ofrecer cobertura amplia de funciones GL. Será una ruta experimental/opcional: el coste de traducción, memoria y estabilidad depende del dispositivo. No se integrará Mesa completo en el primer APK.

### SFPEW
FCL 1.3.4.9 trata SFPEW como capa de compatibilidad fixed-function, no como backend completo. La integración enruta EGL y vacía lotes inmediatos en makeCurrent/swap. FCL evita la capa si detecta mods que ya emulan FPE (Angelica/Actinium). No apilar dos emuladores FPE.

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

## Cambios relevantes del launcher (noviembre de 2026)
FCL 1.3.4.9 ya incorpora MobileGlues y SFPEW, configuración de MobileGlues, plugin manager y overrides de renderer por versión. Esto cambia la estrategia: no duplicar esas funciones del launcher; el plugin FoldCraft debe centrarse en diagnóstico/capacidades específicas del backend, perfil Mali, compatibilidad con 1.12.2 y pruebas medibles. La capa SFPEW debe seguir siendo opcional y no duplicarse cuando Angelica/Actinium aporta su propia FPE.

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


## Arquitectura y límites reales de MobileGL (revisión adicional)

MobileGL no es simplemente un wrapper de GLES: mantiene estado OpenGL en el frontend (MG_Impl / MG_State), transforma y empaqueta comandos por MG_Pipe, y los ejecuta en backends independientes. Espryt usa EGL/GLES 3.x; Magma usa Vulkan. La topología monolith ejecuta frontend y backend en el hilo GL; inproc pasa el trabajo del backend a un segundo hilo mediante un ring buffer; spawn añade proceso y transporte y no es la ruta recomendada para jugar en el mismo móvil. Para este proyecto, solo monolith e inproc son candidatos de uso diario.

El plugin Android de MobileGL ya incluye una pantalla POST para autoprobar el driver GLES/Vulkan y un benchmark corto. Debemos conservarla y registrar sus resultados; no duplicar una prueba superficial en el launcher. La app de plugin también incluye servidor de render, pero no se activará para el juego normal: la propia guía upstream indica que spawn añade complejidad y no es la ruta de menor latencia.

### Controles de runtime que merecen perfiles probados

| Control | Uso y decisión para FoldCraft |
|---|---|
| MOBILEGL_BACKEND_TYPE | GLES y Vulkan se prueban por separado; no forzar Vulkan sin POST y juego real aprobado |
| MOBILEGL_TRANSPORT | Comparar monolith contra inproc; inproc puede ayudar en escenarios CPU-bound, con coste de hasta un frame adicional de latencia |
| MOBILEGL_FRAMES_IN_FLIGHT | Comparar 2 y 3; 2 limita cola/memoria, 3 puede dar más solapamiento, pero aumenta latencia y buffers |
| MOBILEGL_ASYNC_SHADER_COMPILE | Mantener el valor upstream inicialmente; medir stutter en primera carga y reload |
| MOBILEGL_ASYNC_SHADER_COMPILE_THREADS | No fijar más hilos que los núcleos grandes disponibles; comparar default frente a 1-2 en T606 |
| MOBILEGL_SHADER_CACHE | Mantener activada; desactivarla solo como diagnóstico si aparece un shader incorrecto |
| MOBILEGL_RELAXED_SEMANTICS | Desactivada por defecto; habilitar como workaround específico y documentado |
| MOBILEGL_COHERENT_AS_FLUSH | Desactivada salvo que un motor/mod concreto escriba mapas persistentes sin flush |
| MOBILEGL_DISABLE_TIMERQUERY | Probar como workaround para drivers que fallen con queries; no usar como mejora general |
| MOBILEGL_ESPRYT_AVOID_SAMPLER_MIPMAP_MIN_FILTER | Activar solo si se reproduce un fallo de mipmap/sampler del driver |
| MOBILEGL_ESPRYT_USE_ANGLE | No es la ruta base; probar solo si el driver GLES nativo falla y el APK integra las bibliotecas ANGLE necesarias |

Las variables se leen al inicializar la librería; cambiar el entorno después no modifica la sesión ya creada. Cada variante de benchmark debe reiniciar el juego.

### Mali-G52: optimizaciones seguras y límites

Mali usa renderizado tile-based: cada tile se procesa usando almacenamiento on-chip antes de escribir a memoria externa. Esto hace valioso reducir tráfico de memoria, pero un wrapper OpenGL no debe inventar descartes de framebuffer: invalidar color/depth/stencil cuando un mod los reutiliza rompe postprocesado, mapas, shaders o render-to-texture.

Acciones que sí se pueden medir sin cambiar la semántica GL:
- Mantener la resolución interna a la solicitada por Minecraft; evitar supersampling automático en 720x1600.
- Vigilar el tamaño de texturas y render targets; no aumentar formatos a 32-bit si un formato más estrecho ya es correcto.
- No forzar anisotrópico/trilinear globalmente; los contadores Mali muestran coste creciente de filtrado trilinear, 3D y anisotrópico. Respetar la configuración del usuario y ofrecer un perfil opcional de menor filtrado.
- No sustituir ni recomprimir texturas de mods en runtime de forma opaca. Si se crea un optimizador de recursos, usar solo formatos comprimidos que el driver anuncie y conservar fallback sin compresión.
- Medir overdraw y coste de transparencias, pero no reordenar llamadas de agua, hojas, partículas, entidades ni renderers de mods desde la capa de compatibilidad.
- Liberar recursos temporales al destruir/recrear contextos; acotar cachés y evitar duplicar copias CPU/GPU de texturas.
- Comparar el uso de 2 y 3 frames in flight y monolith/inproc con frame-time y latencia, no solo FPS promedio.
- Evaluar el comportamiento térmico durante 20 minutos o más; un pico de FPS frío no es un perfil válido.

### Compatibilidad 1.12.2: pruebas que no se pueden saltar

La evidencia de mods de 1.12.2 muestra dependencias reales de VBO y display lists; algunos caminos de OptiFine pueden volver a display lists por limitaciones de capacidades, y fallos de estado de buffers pueden romper renderizado de JEI. Por eso:
- Mantener correctos los límites entre client-memory vertex arrays y VBO bindings.
- Probar display lists (crear, compilar, llamar, borrar) y VBO/VAO por separado.
- Probar fixed-function, matrices, alpha test, blending, depth/stencil, texture combiners, FBO y readback.
- Probar restauración de estado al salir de un renderer de mod y antes de renderizar GUI/inventario.
- No fusionar draw calls ni cambiar el orden de transparencias de terceros sin una capa de opt-in y pruebas de equivalencia.
- Registrar GL errors con contexto, hilo, llamada y frame; evitar spam ilimitado con rate-limit y contador agregado.

### Fuentes técnicas adicionales
- MobileGL user guide: https://github.com/MobileGL-Dev/MobileGL/blob/main/userguide/README.md
- MobileGL configuration: https://github.com/MobileGL-Dev/MobileGL/blob/main/userguide/configuration.md
- MobileGL Android plugin: https://github.com/MobileGL-Dev/MobileGL/blob/main/userguide/android-plugin.md
- MobileGL troubleshooting: https://github.com/MobileGL-Dev/MobileGL/blob/main/userguide/troubleshooting.md
- Arm Mali-G52 Performance Counters: https://support.arm.com/documentation/102750/0109/Shader-core-texture-unit
- Arm tile-based rendering: https://support.arm.com/documentation/102662/0100/Tile-based-GPUs
- Arm mobile graphics optimization: https://support.arm.com/documentation/102643/0100/Overview
- Android GPU Inspector frame profiler: https://developer.android.com/agi/frame-trace/frame-profiler
- Khronos OpenGL / OpenGL ES CTS: https://github.com/KhronosGroup/VK-GL-CTS
- OptiFine 1.12.2 display-list/VBO regression: https://github.com/sp614x/optifine/issues/2167
- JEI 1.12.2 VBO binding regression report: https://github.com/mezz/JustEnoughItems/issues/1899

## Auditoría comparativa de launchers y renderers (30-11-2026)

Se añadió el informe completo en [RENDERER_AUDIT_2026.md](RENDERER_AUDIT_2026.md). Corrección estratégica: no asumir GLES 3.x/MobileGL como renderer recomendado para 1.12.2. Pojav documenta Holy GL4ES con OpenGL 2.1 y soporte vanilla de todas las versiones; LTW se limita a 1.17+; Zink en Mali suele exponer GL 3.1/3.2 y tiene restricciones en versiones antiguas. FCL 1.3.4.4+ integra SFPEW como capa para fixed-function y documenta una prueba explícita con 1.8.9, no con 1.12.2 + Forge. MobileGlues tampoco se debe declarar compatible con 1.12.2: FCL issue #841 documenta un caso de pantalla negra/incompatibilidad y la respuesta indica que no soporta esa versión. MobileGL Core Profile 4.6 necesita validación adicional y no es sustituto automático de GL Compatibility.

Nueva estrategia: GL4ES integrado en FCL es el baseline A para 1.12.2; MobileGL + SFPEW oficial de FCL es candidato B experimental; Zink/Vulkan se mantienen como pruebas opcionales. El plugin no debe duplicar SFPEW ni MobileGlues. La selección final depende de pruebas en el dispositivo, no de la versión OpenGL declarada.

Fuentes primarias:
- Pojav renderer matrix: https://www.pojav.ru/wiki/faq/android/RENDERERS.html
- FCL releases (1.3.4.4 / 1.3.4.9): https://github.com/FCL-Team/FoldCraftLauncher/releases
- FCL MobileGlues/1.12.2 issue: https://github.com/FCL-Team/FoldCraftLauncher/issues/841
- Amethyst-Android: https://github.com/AngelAuraMC/Amethyst-Android
- ZalithLauncher2: https://github.com/MrShanMan/ZalithLauncher2


## Incidencia real detectada en latest.log (01-12-2026)

El análisis cuantificado está en `docs/LOG_ANALYSIS_2026-12-01.md`: 1.342 errores GL_INVALID_ENUM (1280), desde pre-startup y repetidos en post-render. Forge 14.23.5.2864 sí termina de cargar los cuatro componentes base; por tanto el problema principal observado es el camino de llamadas GL, no el arranque de Forge. El log no expone GL_VENDOR/GL_RENDERER/GL_VERSION ni el backend, así que no atribuirlo como certeza a una biblioteca concreta.

Hipótesis prioritaria: Minecraft 1.12.2 invoca fixed-function y el perfil Core de MobileGL no implementa ese pipeline por sí solo. En FCL 1.3.4.4+ la capa SFPEW para plugins externos se activa desde Renderer selection → Advanced; FCL 1.3.4.9 la deja apagada por defecto. Se requiere prueba con SFPEW estricto y Forge 1.12.2. La evidencia upstream de 1.8.9 no certifica 1.12.2.

Cambio de perfil de build: se desactiva la topología disaggregated/inproc para el build base. Se compila monolith, DirectGLES y 2 frames in flight; se conserva inproc para una variante A/B posterior, no como default de diagnóstico. Esto evita introducir un segundo hilo/transporte mientras se depura compatibilidad y latencia; no se presenta como solución demostrada a GL_INVALID_ENUM.
