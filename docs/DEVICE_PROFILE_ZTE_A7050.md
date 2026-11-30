# Perfil de hardware: ZTE A7050

## Identificación de referencia
Las fichas públicas identifican A7050 como ZTE Blade A72s / Blade V41 Smart (según región), con SoC UNISOC Tiger T606, GPU ARM Mali-G52 MP2, 4 GB de RAM y pantalla 720 × 1600. Esta identificación se considera provisional hasta confirmar los datos reales del driver en el dispositivo.

## Implicaciones para FoldCraft Renderer

- ABI objetivo: `arm64-v8a` exclusivamente en la primera entrega.
- Backend inicial: `DirectGLES` (OpenGL ES 3.x). No forzar Vulkan sin una prueba comparativa en este teléfono.
- Backend Vulkan: opción experimental de comparación, solo si el driver anuncia Vulkan y supera pruebas de estabilidad.
- Frames in flight: valor inicial 2 para limitar cola y memoria; comparar 2 frente a 3 durante benchmarks.
- Resolución de pantalla 720 × 1600: evitar buffers internos de resolución superior por defecto.
- Memoria: mantener cachés acotadas, evitar precargar texturas grandes y liberar recursos al perder/recrear contexto.
- Temperatura: medir estabilidad sostenida, no solo FPS de los primeros segundos.

## Perfil de compatibilidad

1. Arranque conservador, sin optimizaciones que reordenen transparencia.
2. No activar ANGLE ni relaxed semantics por defecto; habilitarlos solo para solucionar un driver/mod concreto.
3. Mantener fallback de compatibilidad para FBO, shaders, display lists y fixed-function.
4. No anunciar extensiones que el backend no implemente realmente.
5. Si el driver falla al crear contexto GLES 3, abortar con diagnóstico claro y permitir volver al renderer anterior.

## Datos que debe recoger la app de diagnóstico

- `GL_VENDOR`, `GL_RENDERER`, `GL_VERSION`, `GL_SHADING_LANGUAGE_VERSION`.
- `EGL_VENDOR`, `EGL_VERSION`, `EGL_EXTENSIONS`.
- Lista de extensiones GL relevantes: VAO, instancing, texture storage, multisample, timer query, sync, debug output.
- Vulkan device name/API version/extensions, si Vulkan está disponible.
- Android API, ABI, memoria disponible y tamaño de pantalla.

## Pruebas específicas

- Mundo plano y mundo con generación normal, misma semilla y distancia de renderizado.
- Escena con agua/hojas/transparencias y partículas.
- Forge limpio y packs de mods con renderers personalizados.
- 10/20 minutos de juego para detectar calentamiento y degradación.
- Comparar DirectGLES frente a DirectVulkan con la misma escena; conservar GLES como predeterminado hasta que Vulkan demuestre ventaja repetible.

## Fuentes de identificación

- https://devicehd.com/smartphones/es/product/65ec41a514a7371ff8bfa8f2/
- https://devicehd.com/smartphones/es/product/65ec41a514a7371ff8bfa8ef/
