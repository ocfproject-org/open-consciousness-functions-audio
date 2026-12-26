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

[Télécharger l’APK Android signé (ARM64)](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.284/ocf-preview_0.1.0-alpha.284_android_arm64.apk)
— Alpha.284, Android 7 ou ultérieur, ARM64. Vérifiez la
[somme de contrôle SHA-256](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.284/ocf-preview_0.1.0-alpha.284_android_arm64.apk.sha256)
avant d’ouvrir l’APK. Android peut vous demander d’autoriser les installations
depuis le navigateur ou le gestionnaire de fichiers qui l’a ouvert. Si vous
utilisez déjà OCF Preview, installez la mise à jour par-dessus cette version.
Ne désinstallez pas d’abord l’application.

[Télécharger l’APK Android signé (x86-64)](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.284/ocf-preview_0.1.0-alpha.284_android_x64.apk)
· [Somme de contrôle x86-64](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.284/ocf-preview_0.1.0-alpha.284_android_x64.apk.sha256).
Installez cette mise à jour manuellement une fois. Vous pourrez ensuite
rechercher les mises à jour dans l’application.

Cette installation ajoute **OCF Preview** séparément de l’alpha fermée
sur Google Play. Elle met à jour une installation Preview existante compatible,
non l’application Play.

La version Android Preview ci-dessus inclut **Eyes Open**, un visualiseur
facultatif pour l’audio en cours de lecture dans OCF. Ouvrez-le avec le bouton
**Visualiseur** dans **Lecture en cours**. La première utilisation télécharge
le pack de préréglages ; les préréglages mis en cache fonctionnent ensuite hors ligne.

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

[Télécharger le DEB Linux](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.284/ocf-preview_0.1.0-alpha.284_linux_amd64.deb)
— Alpha.284, Ubuntu ou Pop!_OS 24.04, x86-64. Vérifiez la
[somme de contrôle SHA-256](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.284/SHA256SUMS-linux.txt).
Ouvrez le paquet avec votre installateur de logiciels ou exécutez
`sudo apt install ./ocf-preview_0.1.0-alpha.284_linux_amd64.deb` depuis le dossier
de téléchargement. Installez la mise à jour par-dessus votre version existante ;
ne la désinstallez pas d’abord. Installez cette mise à jour manuellement une fois.
Vous pourrez ensuite rechercher les mises à jour dans l’application.

La version Linux Preview ci-dessus inclut **Eyes Open**, un visualiseur
facultatif. Ouvrez-le avec le bouton **Visualiseur** dans **Lecture en cours**.
Vous pouvez continuer à écouter sans lui. Si vous choisissez de démarrer les
effets visuels, la première utilisation nécessite une connexion Internet pour
télécharger le pack de préréglages ; les utilisations suivantes emploient le cache
hors ligne. Certains préréglages Original MilkDrop présentent des flashs rapides.

## Windows

[Télécharger l’installateur EXE Windows non signé](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.284/ocf-preview_0.1.0-alpha.284_windows-x64-setup.exe)
· [Somme de contrôle de l’installateur](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.284/ocf-preview_0.1.0-alpha.284_windows-x64-setup.exe.sha256).
Alpha.284, Windows 11, x64. Cet installateur installe le programme pour
l’utilisateur Windows actuel. Windows peut afficher un avertissement concernant
un éditeur inconnu ; installez cette mise à jour manuellement.

[Télécharger le ZIP portable Windows](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.284/ocf-preview_0.1.0-alpha.284_windows-x64.zip)
— Alpha.284, Windows 11, x64. Vérifiez la
[somme de contrôle SHA-256](https://github.com/ocfproject-org/ocf-app/releases/download/v0.1.0-alpha.284/SHA256SUMS-windows.txt).
Extrayez le ZIP entier dans un nouveau dossier, puis ouvrez `ocf_preview.exe`
depuis ce dossier. Conservez l’ancienne version et vos données d’application
jusqu’à ce que vous ayez vérifié la mise à jour. Le téléchargement Windows
n’inclut pas Eyes Open. Il n’existe pas encore de publication Microsoft Store.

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

Il s’agit d’une version préliminaire de lecture. L’importation d’audio local,
l’enregistrement et le visualiseur ne sont pas disponibles. Il n’y a pas
d’installation en un seul geste dans Safari. C’est une version pour appareil,
non un paquet pour simulateur, et elle n’est pas proposée via TestFlight
ni l’App Store. L’installation sur un appareil Apple physique n’a pas été vérifiée.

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
