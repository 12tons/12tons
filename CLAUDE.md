# SorTom: memória do projeto

Sorteador de tonalidades para estudo de música: acordes, arpejos e escalas nos 12 tons, uma tonalidade
por vez, com partitura transposta, som e registro do que foi estudado.
No ar em https://12tons.github.io/12tons/ (GitHub Pages, branch `main`). App irmão: Mustimer
(`12tons/mustimer`), no mesmo endereço e com a mesma estética.

Antes de responder sobre a 12tons, a divulgação ou os planos, leia o documento privado "12tons: estado atual"
(https://claude.ai/artifact/SGryPNHBKV5KQccZYfH4hY). Se ele contradisser uma conversa antiga, vale o documento.
Este arquivo é público: não copiar para cá planos, datas nem assuntos pessoais.

## Combinados com o dono
- Ele é músico e não programa: explicar em português claro, sem jargão nem bajulação.
- Ele decide o que o app faz; a IA cuida do código e recomenda uma opção quando houver escolha.
- Mostrar numa prévia antes. Nada é publicado sem o ok dele.
- Dizer com sinceridade o que foi testado e o que não foi (o que depende de celular de verdade, por exemplo).

## Arquivos
- `index.html`: o app inteiro (HTML, CSS e JavaScript), sem bibliotecas.
- `sw.js`: abre na hora com a cópia guardada e busca a versão nova por trás, que aparece na **abertura seguinte**.
  Ao conferir uma publicação no celular, abrir duas vezes. Só mudar a versão do cache ao mudar o próprio `sw.js`, a
  lista de arquivos ou os ícones.
- `manifest.json`, `icon2-*.png` e `icon.svg` (desenho do ícone). Ao trocar o ícone, usar nomes novos de arquivo: com o mesmo
  nome, o Chrome não avisa quem já instalou. `icon-*.png` e `apple-touch-icon.png` ficam só para instalações antigas.
- `LICENSE`: GPL versão 3, Copyright (C) 2026 Pedro Azevedo Sollero. Não alterar o texto. Só incluir código, fontes, sons ou
  imagens de terceiros com licença compatível (Bravura e Outfit são SIL OFL).
- `testes/`: testes automáticos (ver "Como testar"). Não fazem parte do app.
- `README.md`: é a página de perfil do GitHub da conta 12tons, não a documentação do app.

## Cuidados
- Há alunos usando. Não mudar o endereço, o `id` do manifest nem as chaves do localStorage sem migração.
  As chaves continuam com o nome antigo, `sorteador_*`:
  - `sorteador_estado_v1`: opções, ciclo em andamento e ciclo interrompido;
  - `sorteador_colecoes_v1`: coleções de notas da pessoa;
  - `sorteador_progressoes_v1`: progressões da pessoa;
  - `sorteador_historico_v1`: Evolução;
  - `sorteador_lingua_v1`, `sorteador_guia_off_v1`, `sorteador_som_v1`, `sorteador_convite_off_v1`,
    `sorteador_nome_v1`.
- O Mustimer divide o mesmo localStorage e o mesmo espaço de cache. O `sw.js` daqui só apaga caches que
  começam com `sorteador-`; o de lá, só os que começam com `mustimer-`. O Mustimer procura chaves que
  contenham `lang`, `idioma` ou `locale`: não criar chaves com esses nomes.
- Os links já enviados de coleções (`#colecoes=...`) e progressões (`#progressoes=...`) precisam continuar abrindo: não mudar o formato.
- Todo texto novo precisa dos 6 idiomas (objeto `TEXTOS`): pt, en, es, de, fr, it. Atenção a apóstrofos.
- Nomes digitados pela pessoa passam por `seguro()` ou `textContent`, nunca direto no `innerHTML`.
- No iPhone, o app instalado guarda dados separados dos do navegador.

## Como funciona por dentro
- Por dentro, tudo é **som real**. `escrito(t)` converte para o que o instrumento lê; a tela inteira
  (tom, cifras, partitura) mostra o escrito, com "som real: X" embaixo nos transpositores.
- `INSTRUMENTOS`: clave, semitons de transposição e nota escrita mais grave.
- A partitura é desenhada em SVG na hora (`desenharPauta`). Claves e acidentes são contornos da fonte
  Bravura (SIL OFL). O nome no topo é desenho da fonte Outfit (SIL OFL), a mesma do Mustimer.
- O som é gerado com Web Audio a partir das mesmas notas da pauta (`tocar`), sempre no som real. Violão e
  baixo soam uma oitava abaixo do escrito.
- Telas (`tela`): `opcoes`, `estudo` e `evolucao`. O botão voltar do celular leva às opções.

## Decisões (todas de 2026-12-26)
- Nome: **SorTom**, com o T laranja, igual em todos os idiomas. Embaixo, "Sorteador de Tonalidades" traduzido.
- Visual do Mustimer: fundo azul-escuro, azul-claro `#cde3fe` e laranja discreto `#f59e0b`.
- Uma tonalidade por vez: as próximas ficam escondidas, de propósito, pelo efeito cognitivo.
- O tom inicial pode ser sorteado ou escolhido (modo linear, sem sorteio).
- Nos menores, C#m e G#m em vez de Dbm e Abm. Cifras internacionais em todos os idiomas. Tônica da menor
  harmônica: `Cm(7M)`; da melódica: `Cm6`, formado por C Eb G A (a sétima maior
  é da escala usada para improvisar, não do acorde).
- Escalas: maior, menores e seus modos; pentatônicas (7 tipos); Barry Harris (maior e menor 6 diminuta, também
  em acordes e arpejos); os 7 modos de Messiaen; coleções da pessoa.
- Coleções: de 2 a 12 notas, como escala (crescente) ou série (na ordem tocada, com retrógrado, inversão e
  retrógrado da inversão). Dá para compartilhar por link uma, algumas ou todas, e importar.
- Abre sempre nas opções. Ciclo pela metade vira o cartão "Sessão interrompida", com "Retomar".
- Guia rápido abre sempre, até a pessoa desligar; depois, fica no "?".
- Som: nunca toca sozinho por padrão. Toca no "Escutar", ao tocar num acorde da grade ou se a pessoa ligar
  "Tocar automaticamente".
- Abertura: só o dado de 12 lados girando, sem o logo. O movimento (cerca de 1 s, uma volta) foi feito pelo dono: não mudar as
  contas. Sem som, por decisão dele. Começa e termina na posição do ícone, para emendar com a tela de abertura do Android. Nada na abertura deve subir de baixo para cima.
- Ícone (2026-12-30): dado azul-vivo com o C laranja e, em volta, F, G, D, A e E; feito pelo dono. Fundo transparente na aba do
  navegador e `#fafbff`, como o do Mustimer, no Android e no iPhone. A abertura usa a mesma geometria: se um mudar, mudar o outro.
- As letras do dado são contornos da fonte DejaVu Sans Bold (licença livre), para ficarem iguais em todo aparelho.
- A abertura precisa funcionar em celular lento: o dado parado já vem desenhado no HTML, o giro conta só o tempo em que
  o celular desenhou de fato, e a tela sai quando o giro termina, não por relógio.
- Opções: tom inicial, ordem do ciclo e instrumento ficam na gaveta "Ordem e instrumento", fechada, com resumo.
- Tablet e computador (a partir de 700 x 600 px): só a tela de estudo cresce, para ler da estante. Deitado, tom e
  cifras à esquerda e partitura à direita, inteira acima do botão. No celular, nada muda.
- O logo 12tons do rodapé leva a https://12tons.github.io, em outra aba.
- O logo 12tons (12 barras, a sétima laranja) fica no rodapé; as barras também mostram o progresso do ciclo.
- Instalar: convite visível no topo das opções, só no navegador, que a pessoa pode dispensar; botão no rodapé.
  O endereço terminado em `#instalar` abre direto a janela de instalação, sem abertura nem guia (é o link da página da
  marca e da divulgação: não mudar). Dentro do app instalado, é ignorado.
  Dentro do Instagram, Facebook, TikTok etc., onde não dá para instalar, a janela explica como sair, com "Abrir no
  Chrome" (só Android) e "Copiar link".
  Instruções próprias por navegador; no Firefox do Mac e do Linux, que não instala, oferece copiar o link.
- Idioma: `?lang=es` no endereço, antes do `#` (`?lang=es#instalar`), é o da página da marca. Ordem: escolhido no app,
  link, Mustimer, aparelho. O do link fica guardado para o app instalado. Não mudar esse formato.
- Evolução: conta um tom depois de 10 s nele, até 10 min por vez, sem somar o aparelho dormindo ou o app em
  segundo plano. Guarda também o grau e se era tríade ou tétrade. Gera imagem para compartilhar e tem cópia
  de segurança (histórico e coleções); restaurar só acrescenta.
- Progressões (`PROGRESSOES`): quarta opção de "O que estudar", um acorde por compasso. I–IV–I, I–V–I, ii–V–I, I–vi–ii–V, iii–vi–ii–V,
  I–V–vi–IV (tríades) e blues; em menor, i–iv–i, i–V–i, ii–V–i, i–VI–ii–V e blues menor. Nas menores, a pessoa escolhe o acorde
  de chegada: m7, m(7M) ou m6. Os códigos (`251`, `bluesm`...) ficam no histórico: não mudar.
- Condução de vozes nas progressões, a pedido do dono: nada de blocos paralelos. `conduzir` escolhe as inversões
  para as vozes andarem pouco, com notas comuns paradas e sem tudo andar junto com o baixo.
  Oitavas paralelas são proibidas, também entre as vozes e o baixo. Quintas paralelas também, com duas exceções do
  dono: quando uma das notas da quinta de chegada é tensão, e em movimento cromático descendente (SubV); nas prontas, nenhuma voz anda mais de
  3 semitons, e a sétima resolve descendo. A partitura mostra
  as vozes; o som acrescenta o baixo na fundamental, que não está escrito.
- Progressões da pessoa: montadas em C ou Cm, de 2 a 16 acordes. O editor segue a faixa de acordes do Logic Pro
  (referência do dono): fundamental, tipo, sexta ou sétima, tensões que ligam e desligam, e baixo. Com o "+" marcado,
  tocar numa nota acrescenta o acorde daquele grau; na menor, da natural, harmônica ou melódica. O tipo é escolhido
  acorde por acorde, então "Acorde de chegada" não aparece nelas. Compartilham, importam e entram na cópia de
  segurança como as coleções. O formato de cada acorde (5 números) vai nos links: não mudar.
- Tensões precisam soar (regra do dono): a 5ª justa sai e o acorde tem 5 ou 6 vozes com duas ou três tensões, contando
  o baixo. Ex.: G7(b9,#11,13) = G no baixo, F Ab B C# E. Vale também para o 7(b13) das progressões prontas. Sem
  sexta nem sétima, a 5ª fica. Uma nona, uma 11 e uma 13 por vez.
  No menu Acordes, vale para o IV e o V da melódica: F7(#11) = F A B Eb, G7(b13) = G B Eb F. Nos arpejos desses
  graus, continua a tétrade com a 5ª.
- Um acorde só (`familiaAtual()==="um"`): em Acordes, "Quais acordes" escolhe entre o campo harmônico e um acorde montado pela pessoa,
  estudado nos 12 tons. O editor tem as ferramentas do Mundo de Sol e do Logic: tipo, 12 extensões que se combinam (as que se
  contradizem se desligam) e baixo, escolhido pelo grau. O baixo vai escrito na partitura, sem armadura, e a grade mostra o grau
  de cada nota. Com tensões e sexta ou sétima, a 5ª justa sai, a não ser que esteja no baixo. Tocar numa nota da partitura (ou deslizar
  o dedo por elas) faz soar só ela e mostra o nome e o grau acima da pauta. O código do acorde (ex.: `0ze8`) vai no
  histórico e na cópia de segurança: não mudar a ordem de `UM_TIPOS` e `UM_EXT`. Aqui a tétrade diminuta é `°7`, porque há também
  a tríade; no resto do app ainda é `°`.
- Toque na partitura, em todos os modos: soa a nota mais perto do dedo e o nome aparece num balão acima dele (em "Um acorde só", no
  lugar do título). Toque rápido, segurar ou deslizar de lado tocam; deslizar logo para cima ou para baixo rola a página. O rótulo
  embaixo de um acorde toca o acorde. As cifras também tocam: na grade de acordes, arpejos e progressões, e no título de arpejos e
  escalas. Na grade das escalas, tocar só muda o começo da escala, a não ser com o som automático.
- Só os que faltam: a opção "Quais tons" aparece quando o assunto escolhido tem histórico e algum tom recebeu
  menos da metade da média, no período marcado na Evolução (mesma regra da dica de lá). Sorteia um ciclo só com
  esses tons, na ordem escolhida. Na Evolução, com um assunto filtrado, "Estudar os que faltam" começa direto.
  Quando tudo se equilibra, a opção some e volta a sortear os 12.
- Durante o estudo, a tela não apaga sozinha.
- "Anterior" fica ao lado do botão principal, à vista, para desfazer um toque a mais. Vale também quando o toque a mais, no
  último tom, abriu outro ciclo: volta ao de antes, e "Próxima" retoma o novo. Só dentro do estudo; ir às opções esquece.
- Feedback: perguntas dentro do app, nos 6 idiomas, enviadas para **um** formulário do Google, "Feedback 12tons",
  que serve para todos os apps do dono (campo App). Tipo e aparelho vão sempre em português. O envio direto
  (`formResponse`) não é oficial e não confirma o recebimento; se falhar, oferece abrir o formulário já
  preenchido. O Mustimer ainda usa seis formulários; o dono decide depois se muda para este.

## Como testar
- `python3 testes/rodar.py` roda tudo em cerca de 4 minutos; `python3 testes/rodar.py som retomar` roda só esses.
  Precisa de Python com `playwright`, do Chrome e, para o som, de `numpy`. Rodar **antes de pedir o ok para
  publicar**. `SORTOM_FOTOS=pasta` guarda fotos das telas.
- `testes/teste_uso_aleatorio.py 0 40` faz milhares de toques ao acaso: bom antes de lançamentos.
- Função nova ganha um `testes/teste_*.py`. Se um teste falhar porque o app mudou de propósito, atualizar o teste.
- Os testes não têm acesso à internet, para não mandar respostas falsas para a planilha do dono.
- Para testar à mão, servir a pasta por HTTP (`python3 -m http.server`), não abrir o arquivo direto: em
  `file://` o localStorage às vezes não persiste ao recarregar.
- Ao mexer na partitura, conferir por programa as notas desenhadas (posição, armadura e acidentes) contra a
  teoria, em todos os tons, escalas, graus e instrumentos. Ao mexer no som, conferir que os 17 instrumentos
  soam as mesmas notas que o piano.
- Conferir os 6 idiomas em telas de 320, 360 e 390 px.

## Pendências técnicas e ideias para o app
- Um nativo revisar alemão, francês e italiano. Testar em iPhone, Safari e Firefox de verdade.
- Escalas de dominante do Barry Harris (7 diminuta e 7♭5 diminuta).
- Separar os saxofones, que hoje estão em duplas (soprano/tenor e alto/barítono).
