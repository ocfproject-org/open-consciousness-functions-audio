# Réglages audio Linux

**Vérifié à partir de la documentation indiquée du bureau et du serveur audio :
2026-11-11.** Les distributions Linux utilisent des environnements de bureau,
des configurations PipeWire ou PulseAudio, des pilotes et des lecteurs différents.
Il n’existe pas de chemin de menu unique pour tous les systèmes.

## Réglages de base

- Un casque ou des écouteurs stéréo avec une lecture gauche/droite séparée
  sont nécessaires pour l’audio binaural ou à canaux séparés prévu. Les enceintes,
  le mixage mono ou une seule oreillette ne reproduisent pas cet audio de manière
  équivalente. Si vous ne pouvez pas utiliser cette configuration, consultez le
  guide écrit ou une transcription correspondant à l’édition si elle est
  disponible, ou omettez l’audio ; aucun effet équivalent n’est promis.
- Sélectionnez le profil de sortie stéréo prévu et gardez la balance gauche/droite
  centrée, sauf si vous utilisez un réglage d’accessibilité.
- Commencez à un niveau confortable et clairement audible et utilisez la vitesse
  de lecture normale (1,0×). Désactivez la répétition, la lecture aléatoire,
  le fondu enchaîné, l’égaliseur et les effets non souhaités.
- N’augmentez pas le volume pour rechercher un effet perçu. L’accessibilité
  et le confort d’écoute priment sur une présentation stéréo particulière.

## Sortie du bureau et effets facultatifs

Dans les réglages sonores de votre bureau, sélectionnez le profil de sortie du
casque stéréo et vérifiez sa balance des canaux et son option d’accessibilité
mono. Le mono mélange les canaux gauche/droite et ne reproduit pas de manière
équivalente l’audio binaural ou à canaux séparés prévu. Conservez les réglages
d’accessibilité dont vous dépendez ; consultez le guide écrit ou une transcription
correspondant à l’édition si elle est disponible, ou omettez l’audio. Les noms
des menus GNOME peuvent varier selon la version ; consultez le
[guide Red Hat de configuration sonore GNOME](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/customizing_the_gnome_desktop_environment/configuring-sound-in-gnome_configuring-sound-in-gnome).

Sur les systèmes utilisant PipeWire ou PulseAudio, des outils tels que
`pavucontrol` peuvent présenter les profils de sortie et la balance par canal.
EasyEffects, PulseEffects ou d’autres égaliseurs et effets spatiaux facultatifs
peuvent modifier la présentation ; désactivez-les uniquement si vous n’en
dépendez pas. Consultez la [documentation audio PipeWire](https://docs.pipewire.org/page_audio.html).

## Dépannage

Si le son semble mono, vérifiez le profil de sortie, les commandes de canaux
du lecteur et la balance gauche/droite. Les réglages et leurs noms diffèrent
selon les distributions ; utilisez la documentation actuelle de votre
distribution plutôt que d’appliquer une commande d’un autre système.
Une transcription peut être disponible pour l’édition publiée sélectionnée.
