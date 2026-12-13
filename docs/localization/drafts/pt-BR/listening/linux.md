# Configurações de áudio no Linux

**Informações verificadas na documentação do ambiente de trabalho e do servidor de áudio indicada nos links: 11 de novembro de 2026.** Distribuições Linux usam diferentes ambientes de trabalho, configurações de PipeWire ou PulseAudio, drivers e reprodutores. Não há um caminho de menu que sirva para todos os sistemas.

## Configuração básica

- Use fones de ouvido estéreo com reprodução separada dos canais esquerdo e direito para ouvir o áudio binaural ou com separação de canais como foi concebido. Alto-falantes, áudio mono ou apenas um lado do fone não oferecem uma reprodução equivalente. Se você não puder usar essa configuração, consulte o guia escrito ou a transcrição da edição correspondente, se houver, ou não ouça o áudio. Não se prometem efeitos equivalentes.
- Selecione o perfil de saída estéreo desejado e mantenha o balanço esquerdo/direito centralizado, a menos que precise ajustá-lo por acessibilidade.
- Comece com um volume confortável e claramente audível. Mantenha a velocidade normal de reprodução (1,0×) e desative a repetição, a reprodução aleatória, a transição gradual entre faixas, a equalização e os efeitos opcionais que não quiser usar.
- Não aumente o volume na tentativa de perceber algum efeito. A acessibilidade e o conforto ao ouvir têm prioridade sobre uma apresentação estéreo específica.

## Saída de áudio do ambiente de trabalho e efeitos opcionais

Nas configurações de som do ambiente de trabalho, selecione o perfil de saída estéreo dos fones, confira o balanço de canais e a opção de acessibilidade para áudio mono. O áudio mono mistura os canais esquerdo e direito e não oferece uma reprodução equivalente ao áudio binaural ou com separação de canais como foi concebido. Mantenha os ajustes de acessibilidade de que precisa. Consulte o guia escrito ou a transcrição da edição correspondente, se houver, ou não ouça o áudio. Os nomes dos menus do GNOME podem variar entre versões. Consulte o [guia da Red Hat para configurar o som no GNOME](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/customizing_the_gnome_desktop_environment/configuring-sound-in-gnome_configuring-sound-in-gnome).

Em sistemas com PipeWire ou PulseAudio, ferramentas como `pavucontrol` podem mostrar os perfis de saída e o balanço por canal. EasyEffects, PulseEffects ou outros equalizadores e efeitos espaciais opcionais podem alterar o áudio. Desative-os apenas se não precisar deles. Consulte a [documentação de áudio do PipeWire](https://docs.pipewire.org/page_audio.html).

## Solução de problemas

Se o áudio parecer mono, confira o perfil de saída, os controles de canal do reprodutor e o balanço esquerdo/direito. As configurações e os nomes variam entre distribuições. Consulte a documentação atual da sua distribuição em vez de aplicar um comando destinado a outro sistema. Pode haver uma transcrição da edição publicada que você selecionou.
