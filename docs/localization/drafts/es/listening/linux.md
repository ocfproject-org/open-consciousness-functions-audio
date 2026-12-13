# Ajustes de audio en Linux

**Información cotejada con la documentación enlazada del escritorio y del servidor de audio: 11 de noviembre de 2026.** Las distribuciones de Linux utilizan distintos entornos de escritorio, configuraciones de PipeWire o PulseAudio, controladores y reproductores. No hay una ruta de menú única para todos los sistemas.

## Configuración básica

- Para escuchar el audio binaural o con canales separados tal como está pensado, necesitas audífonos estéreo con reproducción independiente para la izquierda y la derecha. Los altavoces, la mezcla en mono y el uso de un solo audífono no ofrecen una reproducción equivalente. Si no puedes usar esta configuración, consulta la guía escrita o una transcripción de la misma edición, si está disponible, o prescinde del audio. No se prometen efectos equivalentes.
- Selecciona el perfil de salida estéreo que quieras usar y mantén centrado el balance izquierdo/derecho, salvo si necesitas ajustarlo por accesibilidad.
- Empieza con un volumen cómodo y claramente audible. Mantén la velocidad normal de reproducción (1,0×); desactiva la repetición, la reproducción aleatoria, el fundido entre pistas, la ecualización y los efectos opcionales que no quieras usar.
- No subas el volumen para intentar percibir un efecto. La accesibilidad y la comodidad al escuchar tienen prioridad sobre una reproducción estéreo específica.

## Salida de audio del escritorio y efectos opcionales

En los ajustes de sonido del escritorio, selecciona el perfil de salida estéreo de los audífonos y revisa el balance de canales y la opción de accesibilidad de audio mono. El modo mono mezcla los canales izquierdo y derecho; no equivale al audio binaural o con canales separados tal como está pensado. Mantén los ajustes de accesibilidad que necesites. Consulta la guía escrita o una transcripción de la misma edición, si está disponible, o prescinde del audio. Los nombres de los menús de GNOME pueden cambiar según la versión. Consulta la [guía de Red Hat para configurar el sonido en GNOME](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/customizing_the_gnome_desktop_environment/configuring-sound-in-gnome_configuring-sound-in-gnome).

En sistemas con PipeWire o PulseAudio, herramientas como `pavucontrol` pueden mostrar los perfiles de salida y el balance de cada canal. EasyEffects, PulseEffects y otros ecualizadores o efectos espaciales opcionales pueden modificar el sonido. Desactívalos solo si no los necesitas. Véase la [documentación de audio de PipeWire](https://docs.pipewire.org/page_audio.html).

## Solución de problemas

Si el sonido parece mono, comprueba el perfil de salida, los controles de canales del reproductor y el balance izquierdo/derecho. Los ajustes y sus nombres cambian según la distribución. Consulta su documentación actual en lugar de aplicar un comando para otro sistema. Puede haber una transcripción de la edición publicada que seleccionaste.
