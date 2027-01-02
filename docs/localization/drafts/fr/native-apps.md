# Installer les applications OCF

Choisissez votre plateforme ci-dessous. Il s’agit de versions préliminaires
destinées aux tests. Les téléchargements directs proviennent de GitHub et
ne nécessitent pas de rejoindre le test Google Play.
[Parcourir toutes les versions GitHub](https://github.com/ocfproject-org/ocf-app/releases)
pour les versions plus récentes et leurs notes. Vous ne souhaitez rien
installer ? Utilisez la [bibliothèque d’écoute OCF](../functions/) dans
votre navigateur.

## Android

### Télécharger directement depuis GitHub

[Télécharger l’APK Android signé (ARM64)](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.379/ocf-preview_0.1.0-alpha.379_android_arm64.apk)
— Alpha.379, Android 7 ou ultérieur, ARM64. Vérifiez la
[somme de contrôle SHA-256](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.379/ocf-preview_0.1.0-alpha.379_android_arm64.apk.sha256)
avant d’ouvrir l’APK. Android peut vous demander d’autoriser les installations
depuis le navigateur ou le gestionnaire de fichiers qui l’a ouvert. Si vous
utilisez déjà OCF Preview, installez la mise à jour par-dessus cette version.
Ne désinstallez pas d’abord l’application.

[Télécharger l’APK Android signé (x86-64)](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.379/ocf-preview_0.1.0-alpha.379_android_x64.apk)
· [Somme de contrôle x86-64](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.379/ocf-preview_0.1.0-alpha.379_android_x64.apk.sha256).
Installez cette mise à jour manuellement une fois. Vous pourrez ensuite
rechercher les mises à jour dans l’application.

[Télécharger l’APK Android signé (ARMv7, 32 bits)](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.379/ocf-preview_0.1.0-alpha.379_android_armv7.apk) — Alpha.379, Android 7 ou ultérieur, ARMv7. Vérifiez la [somme SHA-256 ARMv7](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.379/ocf-preview_0.1.0-alpha.379_android_armv7.apk.sha256). Choisissez cette version uniquement pour les appareils ARM 32 bits compatibles.

Cette installation ajoute **OCF Preview** séparément de l’alpha fermée
sur Google Play. Elle met à jour une installation Preview existante compatible,
non l’application Play.

Pour mettre à jour ultérieurement une version Preview GitHub compatible, ouvrez **Paramètres → À propos d’OCF → Mises à jour de l’application**, puis **Vérifier maintenant**. Lisez les notes de la version exacte. Si Android refuse l’autorisation d’installation, choisissez **Ouvrir les paramètres d’installation Android**, faites votre choix, puis revenez dans OCF. Seul un téléchargement explicite suivi de la confirmation Android installe une mise à jour. À partir d’Android 10, **Enregistrer l’APK vérifié dans Téléchargements** est une autre méthode manuelle lorsqu’elle est proposée.

Commencez dans **Écouter → Lecture rapide** pour choisir un fond Focus, une piste de la bibliothèque ou un fichier audio compatible. L’audio de fond facultatif dispose de son propre niveau pendant la lecture. Enregistrez une configuration dans les Favoris ou utilisez **Créer** pour des fonctions personnalisées, des chronologies et des parcours Focus modifiables. Ouvrez **Paramètres → Aide à l’écoute** ou l’icône d’aide d’un écran pour les guides détaillés. L’importation d’un fichier M4A compatible peut nécessiter de l’espace pour une copie locale décodée.

Le **Visualiseur** ajoute des effets visuels facultatifs à l’audio d’OCF. Ouvrez-le dans **Lecture en cours** ; la première utilisation nécessite le téléchargement du pack de préréglages et le cache vérifié fonctionne hors ligne. Certains préréglages Original MilkDrop présentent des flashs rapides. Vous pouvez continuer à écouter sans effets visuels.

Les [versions expérimentales Android Labs](https://github.com/ocfproject-org/ocf-app-labs/releases) sont encore plus expérimentales que Preview et distinctes de Preview et de Google Play. Labs comprend les visualisations expérimentales Stillwater 3D et Energy Bar. Utilisez Preview ordinaire pour vos tests habituels.

### Alpha fermée sur Google Play

**Alpha fermée sur Google Play.** Il s’agit d’une version pour les testeurs,
non d’une publication publique en production.

1. [Rejoignez le groupe OCF Android Testers](https://groups.google.com/g/ocf-android-testers)
   avec le compte Google que vous utilisez dans le Play Store.
2. Avec ce même compte, [inscrivez-vous à l’alpha fermée sur Google Play](https://play.google.com/apps/testing/org.ocfproject.ocf).
3. Suivez le lien d’installation de Google Play après votre inscription.
   Si Play indique que l’application n’est pas disponible, vérifiez le compte
   et votre appartenance au groupe, puis réessayez après la prise en compte
   de l’accès par Play.

Lisez la [politique de confidentialité de l’application Android](../privacy/).
Aucune publication F-Droid n’est encore disponible.

## Linux

[Télécharger le DEB Linux](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.386/ocf-preview_0.1.0-alpha.386_linux_amd64.deb)
— Alpha.386, Ubuntu ou Pop!_OS 24.04, x86-64. Vérifiez la
[somme de contrôle SHA-256](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.386/SHA256SUMS-linux.txt).
Ouvrez le paquet avec votre installateur de logiciels ou exécutez
`sudo apt install ./ocf-preview_0.1.0-alpha.386_linux_amd64.deb` depuis le dossier
de téléchargement. Installez la mise à jour par-dessus votre version existante ;
ne la désinstallez pas d’abord. Installez cette mise à jour manuellement une fois.
Vous pourrez ensuite rechercher les mises à jour dans l’application.

Le **Visualiseur** ajoute des effets visuels facultatifs à l’audio d’OCF. Ouvrez-le dans **Lecture en cours**. La première fois que vous choisissez de démarrer les effets visuels, une connexion Internet est nécessaire pour télécharger le pack de préréglages ; le cache fonctionne ensuite hors ligne. Certains préréglages Original MilkDrop présentent des flashs rapides ; vous pouvez écouter sans effets visuels. Pour les autres fonctions, consultez **Paramètres → Aide à l’écoute**.

## Windows

[Télécharger l’installateur EXE Windows non signé](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.386/ocf-preview_0.1.0-alpha.386_windows-x64-setup.exe)
· [Somme de contrôle de l’installateur](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.386/ocf-preview_0.1.0-alpha.386_windows-x64-setup.exe.sha256).
Alpha.386, Windows 11, x64. Cet installateur installe le programme pour
l’utilisateur Windows actuel. Windows peut afficher un avertissement concernant
un éditeur inconnu ; installez cette mise à jour manuellement.

[Télécharger le ZIP portable Windows](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.386/ocf-preview_0.1.0-alpha.386_windows-x64.zip)
— Alpha.386, Windows 11, x64. Vérifiez la
[somme de contrôle SHA-256](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.386/SHA256SUMS-windows.txt).
Extrayez le ZIP entier dans un nouveau dossier, puis ouvrez `ocf_preview.exe`
depuis ce dossier. Conservez l’ancienne version et vos données d’application
jusqu’à ce que vous ayez vérifié la mise à jour. Le téléchargement Windows
n’inclut pas le visualiseur. Il n’existe pas encore de publication Microsoft Store.

Les versions de l’installateur par utilisateur qui incluent le mécanisme de mise à jour peuvent rechercher les versions ultérieures dans **Paramètres → À propos d’OCF**. Le ZIP portable suit une procédure de mise à jour manuelle distincte. Consultez **Paramètres → Aide à l’écoute** pour la lecture rapide, les favoris et la création de séances.

## macOS

Aucun installateur macOS public pour le moment. Les versions macOS sont en
développement ; ni le téléchargement signé et notarié, ni la publication
sur le Mac App Store ne sont disponibles.
[Consultez les versions GitHub](https://github.com/ocfproject-org/ocf-app/releases)
pour les futurs paquets.

## iPhone et iPad

[Télécharger l’IPA non signé pour iPhone et iPad](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.246/ocf-v0.1.0-alpha.246-iphone-arm64-personal-signing.ipa)
— Alpha.246, iOS ou iPadOS 15 ou ultérieur, ARM64. Cette version préliminaire
s’adresse aux personnes à l’aise avec la signature au moyen de leur propre
identité de développement Apple et l’utilisation d’outils d’installation
distincts. Importez cet IPA dans un outil de signature personnelle configuré,
comme [SideStore](https://docs.sidestore.io/docs/installation).
Vérifiez la [somme de contrôle SHA-256](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.246/ocf-v0.1.0-alpha.246-iphone-arm64-personal-signing.ipa.sha256).

Si vous utilisez SideStore avec un compte Apple gratuit, renouvelez la
signature de l’application avant l’expiration de sa période de sept jours.
SideStore compte dans la limite des trois applications actives installées
hors de la boutique.

Cette ancienne version Alpha.246 est une version préliminaire de lecture. L’importation d’audio local,
l’enregistrement et le visualiseur ne sont pas disponibles. Il n’y a pas
d’installation en un seul geste dans Safari. C’est une version pour appareil,
non un paquet pour simulateur, et cet ancien IPA de signature personnelle est distinct des tests internes de TestFlight. Aucune invitation publique TestFlight ni aucun téléchargement sur l’App Store ne sont disponibles. L’installation sur un appareil Apple physique n’a pas été vérifiée.

**Mettre à jour une version existante sur iPhone ou iPad :** Utilisez le même
compte Apple, le même outil de signature et la même identité d’application.
Aucune sauvegarde OCF portable n’est disponible sur iPhone ou iPad. Si votre
outil de signature ne peut pas mettre à jour l’application existante sans la
désinstaller, arrêtez-vous plutôt que de la désinstaller.

## Conserver vos données lors d’une mise à jour

Sur Android, Linux et Windows, sauvegardez vos enregistrements, séances et
réglages dans **Paramètres → Sauvegarde et restauration de l’application** avant
de changer de canal ou d’identité de signature. Conservez la sauvegarde et
votre version existante jusqu’à ce que vous ayez ouvert la nouvelle version et
vérifié vos données. Ne désinstallez pas d’abord l’application.

## Code source et contributions

[Parcourez le code source de l’application OCF](https://github.com/ocfproject-org/ocf-app)
ou [participez](../get-involved/#source-code) pour consulter les dépôts sources,
signaler un problème ou contribuer.
