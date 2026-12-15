# Obtener e instalar el APK de FoldCraft Renderer

## Qué produce este repositorio

Este repositorio construye FoldCraft Renderer, un plugin de renderizado Android para Fold Craft Launcher (FCL). No genera el juego Minerealism/Minefade, no es un launcher completo y no es un APK independiente para jugar por sí solo.

El plugin está dirigido a Android ARM64 (arm64-v8a), Fold Craft Launcher con soporte para plugins de renderer, Minecraft Java 1.12.2 y Forge 14.23.5.2864. El runtime del juego es Java 8.

La configuración inicial usa MobileGL con backend DirectGLES y dos frames in flight. MobileGL se descarga en la compilación desde una revisión upstream fijada; este repositorio contiene el perfil, los parches de preparación, las pruebas y la automatización, no una copia completa del motor upstream.

## Cómo obtener el APK

1. Abre la pestaña Actions del repositorio.
2. Selecciona Build FoldCraft Renderer (Android).
3. Abre la ejecución más reciente que haya terminado con estado Success.
4. En Artifacts, descarga FoldCraft-Renderer-arm64-v8a-<commit>.
5. Extrae el ZIP y consulta BUILD_INFO.txt y SHA256SUMS.txt.
6. Para la prueba inicial, utiliza FoldCraft-Renderer-arm64-v8a-debug.apk. El workflow comprueba su firma con Android apksigner.

El workflow conserva los artefactos durante 30 días. También compila una variante release, pero no debe confundirse con una versión certificada para todos los dispositivos.

## Instalación

Instala el APK de renderer siguiendo el gestor de plugins de tu versión de Fold Craft Launcher y selecciónalo desde las opciones de renderizador. No lo abras esperando encontrar un menú de Minecraft dentro de este APK: FCL es quien inicia Minecraft y carga el plugin.

El primer perfil se limita a ARM64. La documentación de diagnóstico y el plan de pruebas están en TEST_PLAN.md y DEVICE_PROFILE_ZTE_A7050.md.

## Qué demuestra y qué no demuestra CI

CI comprueba la preparación del perfil, ejecuta las pruebas Python, compila las variantes Android, busca los APK y verifica la firma del APK debug. Eso demuestra que el paquete se construyó en el runner de GitHub.

CI no demuestra por sí solo que Minecraft 1.12.2/Forge arranque en un teléfono, que todos los mods funcionen, que se hayan corregido los errores GL_INVALID_ENUM ni que el rendimiento sea mejor. Esas comprobaciones requieren instalar el plugin en FCL y ejecutar la matriz real del dispositivo; los resultados deben acompañarse de logs y datos de GPU/driver.

## Compatibilidad legacy pendiente

Minecraft 1.12.2 utiliza rutas OpenGL legacy. La combinación MobileGL + capa fixed-function debe probarse en FCL y no se considera certificada por la compilación del APK. No se deben ocultar errores GL ni anunciar compatibilidad total sin esa prueba.
