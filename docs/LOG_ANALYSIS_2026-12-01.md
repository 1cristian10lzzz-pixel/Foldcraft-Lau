# Análisis del latest.log recibido — 1 de diciembre de 2026

## Identificación de la captura
- Minecraft 1.12.2
- Forge 14.23.5.2864
- Java OpenJDK 8u442, Android 12, Linux aarch64
- FCL, ruta de juego `/storage/emulated/0/FCL/.minecraft/versions/minefade`
- Forge carga correctamente 4 mods/componentes base
- OpenAL inicializa; atlas 512x512 creado; tamaño máximo de textura reportado: 8192
- El archivo no contiene `GL_VENDOR`, `GL_RENDERER`, `GL_VERSION`, versión FCL, backend renderer ni driver EGL. Por tanto no permite atribuir cada error a MobileGL/GL4ES/Zink con certeza.

## Errores cuantificados
- 1.342 bloques `########## GL ERROR ##########`
- Los 1.342 registran `1280: Invalid enum` (= `GL_INVALID_ENUM`)
- El primer error aparece en `@ Pre startup` (01:18:26).
- Vuelve a aparecer en `@ Post startup` (01:18:58), `@ Pre render` y repetidamente en `@ Post render` hasta 01:19:45.
- El patrón continuo en cada frame descarta que sea un warning puntual de Forge o una receta de mod.
- Hay una excepción no fatal `NullPointerException` en `org.lwjgl.opengl.Display.setIcon`, a través de `GLFWImage.Buffer` / `Pointer.Default`. El juego continúa inicializando; debe tratarse aparte del error GL.

## Diagnóstico técnico

`GL_INVALID_ENUM` significa que una llamada OpenGL recibió un enum no aceptado por el contexto/API actual. Minecraft 1.12.2 usa la ruta de renderizado legacy y puede emitir operaciones de fixed-function (por ejemplo alpha test, matrices, iluminación y estados de textura antiguos). MobileGL anuncia un perfil OpenGL Core; ese perfil no incluye automáticamente el pipeline fijo. Si se ejecuta sin una capa FPE, esas llamadas pueden producir errores de enum en cada frame.

La hipótesis prioritaria es, por tanto, una incompatibilidad entre el perfil Core expuesto y las llamadas legacy de Minecraft 1.12.2, o una capa de compatibilidad fixed-function no activada. El log no contiene una traza GL de llamadas, por lo que no permite señalar el enum exacto ni el símbolo causante. No se debe “arreglar” ocultando `glGetError` ni silenciando los mensajes.

FCL 1.3.4.4+ documenta SFPEW como una capa de compatibilidad fixed-function superpuesta a plugins externos. En FCL 1.3.4.9, el interruptor global de la capa para plugins externos está apagado por defecto y se activa en el diálogo de selección de renderizador, página Advanced. La evidencia de la versión publicada dice que MobileGlues + SFPEW fue probado con Minecraft 1.8.9; no certifica 1.12.2 + Forge. Debe probarse en este perfil.

## Cambios aplicados al proyecto
- Se cambió el build ARM64 para compilar MobileGL en topología monolith (`buildDisaggregated=OFF`, `buildDisaggregatedInproc=OFF`) en release y debug. La variante inproc añade un segundo hilo/transporte y no debe ser el perfil inicial de diagnóstico ni el default de latencia en el dispositivo objetivo.
- Se conserva DirectGLES como backend predeterminado y 2 frames in flight.
- Se añadió una prueba CI para impedir que se vuelvan a activar por accidente las opciones disaggregated/inproc en el build base.

Esto reduce complejidad y latencia potencial, pero no demuestra por sí mismo que `GL_INVALID_ENUM` quede resuelto: el perfil Core/fixed-function debe validarse con SFPEW y una nueva captura de log.

## Pasos de prueba necesarios en el teléfono
1. Confirmar FCL 1.3.4.4 o posterior (preferible 1.3.4.9).
2. En selector de renderizador > Advanced, activar `SFPEW compatibility layer (renderer plugins)` al probar el plugin FoldCraft. No activar `SFPEW_RELAXED_CONTEXT` inicialmente.
3. Si hay Angelica/Actinium u otro mod que ya implemente FPE, no superponer SFPEW.
4. Arrancar Forge 1.12.2 sin mods externos, entrar a un mundo y comprobar si los errores 1280 desaparecen. Después repetir con los mods.
5. Si persisten, adjuntar el log exportado de FCL (incluye backend API, GL_VENDOR/GL_RENDERER/GL_VERSION y driver) además de latest.log. Para atribuir la llamada exacta hace falta una traza de API (apitrace si la ruta del renderer lo permite) o instrumentación del frontend GL.

## Estado
- Análisis del archivo: completado.
- Identificación exacta de la llamada GL: pendiente de traza.
- Compatibilidad con SFPEW + Forge 1.12.2: pendiente de prueba.
- Excepción Display.setIcon: secundaria/no fatal en esta captura; no está demostrado que pertenezca al renderer.
- No se anuncian FPS ni compatibilidad corregida hasta repetir el test en el dispositivo.
