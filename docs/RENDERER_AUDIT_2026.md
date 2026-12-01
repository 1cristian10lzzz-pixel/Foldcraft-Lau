# Auditoría comparativa de renderizadores Android para Minecraft Java
Fecha: 30 de noviembre de 2026

## Alcance y criterio
Se revisaron fuentes primarias de Fold Craft Launcher (FCL), PojavLauncher, Amethyst-Android, ZalithLauncher2, MobileGL, MobileGlues, GL4ES/NG-GL4ES y Mesa/Zink. Se distingue entre API anunciada, compatibilidad con pipeline fijo, compatibilidad con versiones/mods y rendimiento medido.

Objetivo prioritario: Minecraft Java 1.12.2, Forge 14.23.5.2864, Android ARM64 y GPU Mali (modelo y driver exactos pendientes de diagnóstico). No se han ejecutado pruebas en el teléfono; estas conclusiones son investigación documental, no certificaciones.

## Conclusiones principales
1. No existe un renderer ganador para todos los juegos, GPUs y versiones. Rehacer todos los backends desde cero sería innecesario y arriesgado.
2. Para 1.12.2 importa la compatibilidad OpenGL legacy/fixed-function, no solo anunciar OpenGL 4.x.
3. Holy GL4ES/NG-GL4ES es la referencia legacy principal: Pojav documenta OpenGL 2.1 y soporte para todas las versiones vanilla. Es el baseline que debemos comparar primero.
4. MobileGlues es una ruta GLES 3.x orientada a Minecraft moderno. FCL 1.3.4.4 indica que SFPEW aporta fixed-function y que la prueba explícita publicada fue Minecraft 1.8.9; no extrapolar a 1.12.2 + Forge.
5. FCL 1.3.4.4+ convirtió SFPEW en una capa opcional superpuesta al backend, no un renderer independiente. En plugins externos se controla desde Advanced Settings y está apagada por defecto. No debemos duplicar esa capa.
6. MobileGL expone OpenGL 4.6 Core Profile sobre GLES o Vulkan. Su API anunciada no resuelve automáticamente las llamadas legacy de 1.12.2. Se conserva como backend experimental/avanzado, no como única ruta validada.
7. Zink traduce OpenGL sobre Vulkan. En Mali Pojav documenta normalmente GL 3.1/3.2 y problemas con 1.16.5 e inferiores en ciertos drivers. No debe ser el perfil por defecto.
8. El salto de calidad real es detección de capacidades, selección coherente, fallback, diagnóstico y pruebas reproducibles.

## Comparativa de renderizadores

| Renderer | API / arquitectura | Ventaja | Limitación para este proyecto | Decisión |
|---|---|---|---|---|
| Holy GL4ES / NG-GL4ES | OpenGL legacy hacia GLES; Pojav declara GL 2.1 | Versiones antiguas, pipeline fijo, rendimiento general | Techo limitado de extensiones modernas | Baseline preferente para 1.12.2 |
| LTW (Pojav) | OpenGL 3.2 incompleto sobre GLES 3.0, extensiones opcionales | Sodium/Create y mods modernos | Solo Minecraft 1.17+ según Pojav | No usar para 1.12.2 |
| ANGLE | Traduce GLES a Vulkan u otro backend | Workaround de extensiones/driver | Overhead y no sustituye GL legacy | Experimental |
| Mesa Zink | OpenGL sobre Vulkan | Cobertura GL amplia en GPUs/driver adecuados | Coste, memoria, Vulkan y limitaciones Mali | Opcional tras POST y pruebas |
| VirGL | OpenGL virtualizado sobre GLES/servidor | Arquitectura virtualizada | Coste de comunicación; Pojav lo retiró de su selección principal | No priorizar |
| Freedreno / Turnip | Mesa/Freedreno para Adreno | Ruta especializada Qualcomm | No aplica a Mali | Fuera del perfil objetivo |
| MobileGlues | GL desktop sobre GLES 3.x, orientado a Minecraft | Traducción GLSL, caché, mods modernos | 1.12.2 no demostrado; existe reporte FCL de incompatibilidad | No usar como único renderer 1.12.2 |
| MobileGL | OpenGL 4.6 Core sobre GLES o Vulkan | Estado GL, frontend y backends modernos | Core Profile no equivale a Compatibility Profile | Mantener experimental |
| SFPEW | Capa de emulación de pipeline fijo | Complementa backends sin fixed-function | FCL cita prueba 1.8.9, no 1.12.2 | Usar solo integración oficial FCL |
| ZalithLauncher2 | Carga modular de GL4ES, ANGLE, Zink y otros | Selección y carga ordenada de bibliotecas | Compatibilidad depende de launcher/backend/GPU | Referencia arquitectónica |

## Comparativa de launchers

### Fold Craft Launcher
FCL integra GL4ES/NG-GL4ES, Zink y otras rutas; versiones recientes incorporan MobileGlues, ajustes del renderer, plugin manager y SFPEW como capa de compatibilidad. Permite plugins, variables por renderer y selección por versión. Debemos aprovechar estas funciones y evitar duplicarlas.

### PojavLauncher
Su guía publica límites claros: Holy GL4ES para compatibilidad general y todas las versiones vanilla; LTW solo 1.17+; Zink para extensiones/shaders con restricciones por GPU; ANGLE para casos concretos. Pojav retiró VirGL de su selección principal. Sus benchmarks de renderers modernos se hicieron en Snapdragon 778G y Minecraft 1.21.1, por lo que no se pueden trasladar al Mali/T606 ni a 1.12.2.

### Amethyst-Android
Fork/continuación de PojavLauncher. Declara soporte de Minecraft 1.12.2, Forge y Fabric, y mantiene dependencias gráficas como GL4ES, MobileGlues, ANGLE, Mesa y VirGL. Sirve como referencia de mantenimiento y amplitud de versiones, pero no certifica cada backend/mod.

### ZalithLauncher2
Su documentación describe selección dinámica de bibliotecas, carga ordenada de LWJGL y renderer, detección EGL/GLES y rutas GL4ES/NG-GL4ES, ANGLE y Zink. La lección: el renderer es una cadena completa de ABI, bibliotecas, EGL, LWJGL, variables, superficie y recuperación de errores.

## Diagnóstico de nuestro proyecto

El APK actual compila para ARM64 y CI verifica la firma del APK debug. El código parte de MobileGL upstream y cambia branding, límites de versión y algunos valores predeterminados. Esto no constituye todavía un renderer original ni prueba compatibilidad con Forge 1.12.2.

MobileGL anuncia Core Profile 4.6; Minecraft 1.12.2 y mods legacy pueden requerir display lists, matrices, alpha test, client arrays y otras operaciones fixed-function. SFPEW puede cubrir parte de esa brecha, pero la evidencia localizada de FCL confirma una prueba con Minecraft 1.8.9, no 1.12.2 + Forge. Además, en plugins externos la capa se activa desde Advanced Settings de FCL. No declarar compatibilidad 1.12.2 hasta superar la matriz real.

## Mejoras a implementar

### P0 — compatibilidad
- Mantener el APK MobileGL como experimental hasta la prueba real.
- Crear matriz de compatibilidad por versión de Minecraft, renderer, capa legacy, GPU y driver.
- Para 1.12.2 comparar primero GL4ES integrado en FCL; probar MobileGL + SFPEW solo como candidato experimental.
- Añadir diagnóstico de GL_VENDOR, GL_RENDERER, GL_VERSION, GLSL, EGL, extensiones, GLES, Vulkan, ABI, driver y versión del plugin.
- Documentar que SFPEW para plugins externos se habilita desde FCL y debe omitirse si Angelica/Actinium u otro mod ya emula FPE.
- Añadir arranque real con vanilla 1.12.2, Forge limpio y Forge con mods. POST del driver no equivale a prueba de juego.

### P1 — rendimiento y estabilidad Mali
- Mantener DirectGLES como valor inicial; Vulkan solo tras POST y pruebas de juego.
- Comparar monolith e inproc con 2 y 3 frames in flight, tres ejecuciones por caso.
- Registrar FPS medio, 1% low, frame time p50/p95/p99, carga, memoria, temperatura, throttling y errores GL.
- No forzar supersampling ni filtrado anisotrópico/trilinear global.
- Acotar cachés, liberar recursos al destruir contextos y probar recreación de EGL surface.
- No reordenar transparencias ni invalidar attachments de framebuffer sin pruebas de equivalencia.

### P2 — ingeniería
- Perfil de diagnóstico exportable y logs limitados para evitar llenar almacenamiento.
- Pruebas de regresión para display lists, VBO/VAO, client arrays, matrices, alpha test, blend/depth/stencil, FBO/readback, mipmaps y restauración de estado tras GUI/mod renderer.
- Mantener CI y verificación APK; eliminar paso de test duplicado.
- Registrar hash upstream, opciones de build, ABI y digest del artefacto.
- Revisar licencias y avisos antes de redistribuir otro backend.

## Plan A/B en el teléfono

| Perfil | Backend | Capa legacy | Objetivo |
|---|---|---|---|
| A | GL4ES integrado en FCL | Integrada | Baseline 1.12.2 |
| B | MobileGL DirectGLES monolith | SFPEW oficial FCL, si FCL lo permite | Compatibilidad experimental |
| C | MobileGL DirectGLES inproc | SFPEW oficial FCL, si FCL lo permite | CPU/GPU y latencia |
| D | MobileGL DirectVulkan | SFPEW oficial FCL, si FCL lo permite | Solo si POST Vulkan pasa |
| E | Zink integrado en FCL | Según capa oficial | Control de extensiones |

Mismo mundo/semilla, resolución, distancia, mods, ajustes y duración; al menos tres pasadas. Probar GUI/inventario/JEI, entidades, partículas, agua/hojas, recarga de recursos, dimensiones y sesión térmica de 20–30 minutos.

## Criterio de decisión
- Si GL4ES gana en estabilidad y rendimiento para 1.12.2, dejarlo como perfil recomendado y centrar FoldCraft Renderer en diagnóstico, perfiles y optimización medible.
- Si MobileGL + SFPEW supera toda la matriz, conservarlo como alternativa de mayor cobertura.
- Si ninguno supera la matriz, investigar integración de NG-GL4ES como plugin independiente, respetando licencia y contrato FCL.
- No fusionar código de MobileGlues o Mesa sin necesidad demostrada, revisión de licencias y pruebas reproducibles.

## Fuentes primarias
- Pojav renderers: https://www.pojav.ru/wiki/faq/android/RENDERERS.html
- Pojav changelog: https://www.pojav.ru/patchnotes/changelogs/ANDROID.html
- Amethyst-Android: https://github.com/AngelAuraMC/Amethyst-Android
- FCL releases: https://github.com/FCL-Team/FoldCraftLauncher/releases
- FCL source: https://github.com/FCL-Team/FoldCraftLauncher
- ZalithLauncher2: https://github.com/MrShanMan/ZalithLauncher2
- MobileGL: https://github.com/MobileGL-Dev/MobileGL
- MobileGL guide: https://github.com/MobileGL-Dev/MobileGL/blob/main/userguide/README.md
- MobileGlues: https://github.com/MobileGL-Dev/MobileGlues-release
- NG-GL4ES: https://github.com/ShirosakiMio/NG-GL4ES
- Mesa/Zink: https://gitlab.freedesktop.org/mesa/mesa
- FCL issue #841 (reporte de MobileGlues/1.12.2): https://github.com/FCL-Team/FoldCraftLauncher/issues/841

## Estado de verificación
- Investigación documental: realizada para los proyectos y fuentes citados.
- APK ARM64: CI compiló y generó artefacto.
- Firma: CI ejecutó apksigner verify sobre el APK debug.
- Arranque en el teléfono: pendiente.
- Minecraft 1.12.2 + Forge 14.23.5.2864: pendiente.
- Compatibilidad visual con mods/shaders: pendiente.
- Ganancias FPS: no medidas y no anunciadas.
