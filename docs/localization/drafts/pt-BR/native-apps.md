# Instale os aplicativos de OCF

Escolha sua plataforma abaixo. Estas versões preliminares são para testes. Os downloads diretos vêm do GitHub e não exigem participação no teste do Google Play. [Veja todas as versões no GitHub]({{link:releases}}) para encontrar compilações mais recentes e notas de lançamento. Prefere não instalar nada? Use a [biblioteca de áudio de OCF]({{link:library}}) no navegador.

## Android

### Download direto pelo GitHub

[Baixe o APK assinado para Android (ARM64)]({{link:android-apk}}): {{version:android}}, Android 7 ou posterior, ARM64. Confira o [checksum SHA-256]({{link:android-sha}}) antes de abrir o APK. O Android pode pedir permissão para instalar pelo navegador ou gerenciador de arquivos usado para abri-lo. Se você já usa o OCF Preview, instale a atualização por cima da versão existente. Não desinstale primeiro.

[Baixe o APK assinado para Android (x86-64)]({{link:android-x64-apk}}) · [Checksum SHA-256 para x86-64]({{link:android-x64-sha}}). Instale esta atualização manualmente uma vez. Depois, você pode procurar atualizações no aplicativo.

Isso instala o **OCF Preview** separadamente da alfa fechada do Google Play. Uma instalação compatível do Preview será atualizada, mas o aplicativo do Play não será atualizado por esse APK.

### Alfa fechada no Google Play

**Alfa fechada no Google Play.** É uma versão para participantes do teste, não uma publicação aberta ao público.

1. [Entre no grupo OCF Android Testers]({{link:android-testers}}) com a conta do Google que você usa na Play Store.
2. Com a mesma conta, [inscreva-se na alfa fechada do Google Play]({{link:android-play}}).
3. Após a inscrição, siga o link de instalação do Google Play. Se a loja indicar que o aplicativo não está disponível, confira a conta e a participação no grupo. Tente de novo depois que o Play registrar seu acesso.

Leia a [política de privacidade do aplicativo para Android]({{link:privacy}}). Ainda não há uma página no F-Droid.

## Linux

[Baixe o pacote DEB para Linux]({{link:linux-deb}}): {{version:linux}}, Ubuntu ou Pop!_OS 24.04, x86-64. Confira o [checksum SHA-256]({{link:linux-sha}}). Abra o pacote com o instalador de programas ou execute `{{linux-command}}` na pasta de downloads. Instale a atualização sobre a cópia atual, sem desinstalá-la primeiro. Instale esta atualização manualmente uma vez. Depois, você pode procurar atualizações no aplicativo.

## Windows

[Baixe o instalador EXE não assinado para Windows]({{link:windows-setup}}) · [Checksum SHA-256 do instalador]({{link:windows-setup-sha}}). Instale esta atualização manualmente.

[Baixe o ZIP portátil para Windows]({{link:windows-zip}}): {{version:windows}}, Windows 11, x64. Confira o [checksum SHA-256]({{link:windows-sha}}). Extraia o ZIP inteiro para uma nova pasta e abra `ocf_preview.exe` nessa pasta. Mantenha a cópia anterior e os dados do aplicativo até conferir a atualização. O download para Windows não inclui o Eyes Open. Ainda não há uma página na Microsoft Store.

## macOS

Ainda não há um instalador público para macOS. As versões para macOS estão em desenvolvimento. Não há um download assinado e notarizado nem uma página na Mac App Store. [Confira as versões no GitHub]({{link:mac-releases}}) para saber quando houver novos pacotes.

## iPhone e iPad

[Baixe o IPA não assinado para iPhone e iPad]({{link:apple-ipa}}): {{version:apple}}, iOS ou iPadOS 15 ou posterior, ARM64. Esta versão preliminar é para quem sabe assinar com sua própria identidade de desenvolvimento da Apple e usar ferramentas de instalação separadas. Importe este IPA em uma ferramenta de assinatura pessoal já configurada, como o [SideStore]({{link:apple-install}}). Confira o [checksum SHA-256]({{link:apple-sha}}).

Se você usar o SideStore com uma conta gratuita da Apple, renove a assinatura do aplicativo antes de expirar o prazo de sete dias. O SideStore conta para o limite de três aplicativos ativos instalados fora da loja.

Esta é uma prévia de reprodução. A importação de áudio local, a gravação e o visualizador não estão disponíveis. Não há instalação com um toque pelo Safari. É uma compilação para dispositivos, não um pacote do simulador, e não está disponível pelo TestFlight nem pela App Store. A instalação em um dispositivo Apple físico ainda não foi verificada.

**Ao atualizar uma cópia existente no iPhone ou iPad:** Use a mesma conta da Apple, a mesma ferramenta de assinatura e a mesma identidade do aplicativo. Não há backup portátil do OCF para iPhone e iPad. Se a ferramenta de assinatura não puder atualizar a instalação existente sem desinstalá-la, pare em vez de desinstalar o aplicativo.

## Preserve seus dados ao atualizar

No Android, no Linux e no Windows, faça backup das gravações, sessões e configurações em **Settings → App backup and restore** (Configurações → Backup e restauração do aplicativo) antes de mudar de canal ou identidade de assinatura. Guarde o backup e a instalação atual até abrir a nova cópia e conferir seus dados. Não desinstale primeiro.

## Código-fonte e contribuições

[Veja o código-fonte do aplicativo de OCF]({{link:source}}) ou acesse [Participe]({{link:involved}}) para consultar os repositórios, relatar um problema ou contribuir.
