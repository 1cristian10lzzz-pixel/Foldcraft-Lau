# Avisos de terceros

## MobileGL
FoldCraft Renderer utiliza MobileGL como motor de traducción OpenGL de base en la primera iteración del plugin Android. MobileGL se distribuye bajo GNU LGPL v3.0 según el repositorio upstream. El código fuente y las licencias de sus dependencias permanecen en el proyecto original:

- Fuente: https://github.com/MobileGL-Dev/MobileGL
- Guía de plugin Android: https://github.com/MobileGL-Dev/MobileGL/blob/dev/userguide/android-plugin.md
- Licencia: https://github.com/MobileGL-Dev/MobileGL/blob/dev/LICENSE

La compilación automatizada descarga una revisión upstream fijada y construye su APK/plugin con el nombre y perfil de FoldCraft Renderer. No se afirma que el código interno de MobileGL sea código original de este repositorio. Las mejoras propias se mantendrán como parches separados y documentados.

## Otras referencias

GL4ES/NG-GL4ES, Mesa/Zink, Vintagium/Sodium, VintageFix, FoamFix, VanillaFix, Phosphor y BetterFPS se utilizan como referencias técnicas. No se redistribuye su código en esta primera fase.

Cada release debe adjuntar las licencias y avisos correspondientes a la revisión exacta del motor y de sus dependencias. No eliminar avisos de copyright ni restricciones de LGPL.
