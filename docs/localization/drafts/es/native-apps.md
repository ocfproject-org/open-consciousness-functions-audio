# Instala las aplicaciones de OCF

Elige tu plataforma. Estas versiones preliminares son para pruebas. Las descargas directas de GitHub no requieren unirte a la prueba de Google Play. [Consulta todas las versiones en GitHub]({{link:releases}}) para ver las compilaciones más recientes y las notas de cada versión. ¿Prefieres no instalar nada? Usa la [biblioteca de audio de OCF]({{link:library}}) en el navegador.

## Android

### Descarga directa desde GitHub

[Descarga el APK firmado para Android]({{link:android-apk}}): {{version:android}}, Android 7 o posterior, ARM64. Comprueba la [suma SHA-256]({{link:android-sha}}) antes de abrir el APK. Android puede pedirte permiso para instalar desde el navegador o el administrador de archivos con el que lo abriste. Si ya usas OCF Preview, instala la actualización sobre la versión existente. No la desinstales antes.

Esto instala **OCF Preview** por separado de la alfa cerrada de Google Play. Actualiza una instalación compatible de Preview, no la aplicación de Play.

La versión preliminar de Android indicada arriba incluye **Eyes Open**, un visualizador opcional para el audio que se reproduce en OCF. Ábrelo con el botón **Visualizer** en **Now Playing**. La primera vez se descarga el paquete de preajustes; después, los preajustes guardados funcionan sin conexión.

### Alfa cerrada en Google Play

**Alfa cerrada en Google Play.** Es una versión para participantes en la prueba, no una publicación abierta al público.

1. [Únete al grupo de pruebas de OCF en Android]({{link:android-testers}}) con la cuenta de Google que usas en Play Store.
2. Con esa misma cuenta, [inscríbete en la alfa cerrada de Google Play]({{link:android-play}}).
3. Tras inscribirte, sigue el enlace de instalación de Google Play. Si la aplicación no aparece disponible, comprueba la cuenta y tu pertenencia al grupo, y vuelve a intentarlo cuando Play haya registrado el acceso.

Lee la [política de privacidad de la aplicación para Android]({{link:privacy}}). Todavía no hay una publicación en F-Droid.

## Linux

[Descarga el paquete DEB para Linux]({{link:linux-deb}}): {{version:linux}}, Ubuntu o Pop!_OS 24.04, x86-64. Comprueba la [suma SHA-256]({{link:linux-sha}}). Abre el paquete con tu instalador de software, o ejecuta `{{linux-command}}` desde la carpeta de descargas. Instala la actualización sobre tu copia actual; no la desinstales primero.

La versión preliminar de Linux indicada arriba incluye **Eyes Open**, un visualizador opcional. Ábrelo con el botón **Visualizer** en **Now Playing**. Puedes seguir escuchando sin usarlo. Si eliges iniciar el visualizador, necesitarás conexión a internet la primera vez para descargar el paquete de preajustes. Después, podrás abrirlo sin conexión con los preajustes guardados. Algunos preajustes originales de MilkDrop parpadean rápidamente.

## Windows

[Descarga el ZIP portátil para Windows]({{link:windows-zip}}): {{version:windows}}, Windows 11, x64. Comprueba la [suma SHA-256]({{link:windows-sha}}). Extrae todo el ZIP en una carpeta nueva y abre `ocf_preview.exe` desde esa carpeta. Conserva la copia anterior y los datos de la aplicación hasta comprobar la actualización. La descarga para Windows no incluye Eyes Open. Todavía no hay una publicación en Microsoft Store.

## macOS

Todavía no hay un instalador público para macOS. Las compilaciones para macOS están en desarrollo; no hay una descarga firmada y notarizada ni una publicación en Mac App Store. [Consulta las versiones de GitHub]({{link:mac-releases}}) para ver futuros paquetes.

## iPhone y iPad

[Descarga el IPA para iPhone y iPad]({{link:apple-ipa}}): {{version:apple}}, iOS o iPadOS 15 o posterior, ARM64. Esta versión preliminar es para quienes saben firmar con su propia identidad de desarrollo de Apple y usar herramientas de instalación por separado. Lee las [instrucciones de firma personal e instalación]({{link:apple-install}}) y comprueba la [suma SHA-256]({{link:apple-sha}}).

Si usas SideStore con una cuenta gratuita de Apple, renueva la firma de la aplicación antes de que caduque el plazo de siete días. SideStore cuenta para el límite de tres aplicaciones activas instaladas por fuera de la tienda.

Esta es una vista previa de reproducción. No están disponibles la importación de audio local, la grabación ni el visualizador. No se instala con un toque desde Safari. Es una compilación para dispositivos, no un paquete del simulador. No se ofrece en TestFlight ni en App Store. La instalación en un dispositivo físico Apple no se ha verificado.

**Al actualizar una copia existente en iPhone o iPad:** Usa la misma cuenta de Apple, la misma herramienta de firma y la misma identidad de la aplicación. En iPhone y iPad no hay copias de seguridad portátiles de OCF. Si tu herramienta de firma no puede actualizar la aplicación existente sin desinstalarla, detente en vez de desinstalarla.

## Conserva tus datos al actualizar

En Android, Linux y Windows, antes de cambiar de canal o identidad de firma, crea una copia de tus grabaciones, sesiones y ajustes en **Settings → App backup and restore** (la sección de copia de seguridad y restauración). Conserva la copia de seguridad y tu instalación actual hasta abrir la nueva y comprobar tus datos. No desinstales primero.

## Código fuente y contribuciones

[Consulta el código fuente de la aplicación OCF]({{link:source}}) o [participa]({{link:involved}}) para ver los repositorios, informar de un problema o contribuir.
