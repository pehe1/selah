# Selah • Digitalização e reconhecimento musical

Módulo 0.1 para Windows e Python 3.10 ou superior. O objetivo é recuperar partes instrumentais da Harpa Cristã e de repertório avulso e entregar ao maestro uma versão editável para conferência.

## Primeiro teste sem papel

Extraia o pacote inteiro e abra Selah.cmd. A opção 1 lê os pixels do estudo, imprime as alturas e grava acervo/demonstracao/leitura.musicxml. Abra o resultado no MuseScore 4. Também é possível executar `python selah.py demo`. A execução da demonstração substitui apenas a saída de teste.

O estudo original tem quatro compassos em 4/4 e 16 semínimas. O leitor em leitor.py identifica cinco linhas por projeção horizontal, localiza as cabeças de nota pela distribuição de tinta e calcula a altura escrita pela distância até a linha inferior. A clave de sol, o ritmo, os limites laterais e a ausência de acidentes são premissas do exercício. A entrada é o raster PGM compactado, gerado a 300 dpi a partir do PDF. O gabarito MusicXML só entra na comparação após a leitura.

## Usar o Audiveris em partituras reais

1. Execute Instalar-Audiveris.cmd para solicitar a instalação pelo WinGet. Se necessário, use o [instalador oficial para Windows](https://github.com/Audiveris/audiveris/releases/latest). O motor é externo ao repositório.
2. Abra Selah.cmd e escolha 7. Caso o executável não seja encontrado, indique seu caminho no PowerShell com `$env:AUDIVERIS_EXE = 'C:\Program Files\Audiveris\Audiveris.exe'` e rode `python selah.py diagnostico` na mesma janela. Ajuste o caminho à instalação.
3. Escolha 5 para testar diretamente o PDF de referência. Use 2 para abrir o arquivo e imprimir no tamanho real em A4. Cada opção é executada separadamente.
4. Conecte a HP Smart Tank 581 por USB ou na rede Wi-Fi do computador. No aplicativo HP, adicione a impressora, selecione a digitalização pelo vidro, alinhe a folha e feche a tampa. Comece com 300 dpi em cinza. Preserve cores quando houver marcações importantes. Evite cortar claves, margens e números.
5. Abra a pasta de entrada pela opção 3. Salve nela um PDF por parte, usando Adicionar páginas antes de salvar para reunir todas as folhas da mesma parte. Exemplo de nome: HC-012-A_CL-Sib_02.pdf. Para comparar a digitalização do estudo com o gabarito, use 6 e selecione o arquivo.
6. Para partituras do acervo, termine de salvar todos os arquivos antes de usar a opção 4. O lote aceita PDF, PNG, JPEG e TIFF na pasta de entrada. Não há monitoramento em segundo plano. A opção 6 é exclusiva do exercício.
7. Abra o MXL ou MusicXML indicado no terminal. Confira no MuseScore clave, armadura, transposição, ritmos, pausas, repetições, vozes e quantidade de páginas contra o original. Se necessário, corrija a transcrição e preserve a versão editável. Se o motor falhar, confira audiveris.log na pasta indicada e tente uma nova digitalização.

## Arquivos e inventário

O programa mantém a entrada e cria uma cópia por execução em acervo/revisao, com resumo SHA-256, data e hora. O lote pula arquivos idênticos já exportados. Uma nova digitalização pode gerar bytes diferentes da mesma parte. Confira o código do arranjo, instrumento e voz antes de criar outro registro. Para repetir uma conversão, preserve a tentativa anterior e mova seu marcador concluido.txt para fora da pasta de revisão.

A pasta acervo fica ao lado do programa por padrão. Se o projeto estiver no OneDrive, essa pasta poderá ser sincronizada. Para escolher outra pasta antes de iniciar, use `$env:SELAH_DADOS = 'C:\SelahDados'` e depois `python selah.py` na mesma janela. Um caminho curto também ajuda se o Windows acusar nomes longos.

Na planilha Selah, atualize manualmente a situação do papel, o link interno do original no Drive, a conversão, a revisão e a data da cópia no HD. Só libere o PDF aprovado na pasta de estudo dos músicos. A exportação não aprova a música, não publica arquivos e não altera a planilha. O repositório exclui o acervo por padrão. Confira sempre o conteúdo de `git diff --cached --name-only` antes de publicar.

## Verificação técnica

Execute `python -m unittest -v`. Os testes cobrem leitura das 16 alturas, rejeição de imagem sem pauta, lote com saída MXL simulada e ausência de saída. Para regenerar o material de teste a partir da referência, instale reportlab e pypdfium2 e execute `python gerar.py`. A execução normal dispensa essas dependências.

Resultado inicial em 23/12/2026: 16 de 16 alturas na posição esperada no raster sintético. O Audiveris também acertou as 16 alturas no PDF digital com exportação direta. A leitura do scanner ainda precisa ser medida. Compare o mesmo PDF antes e depois de imprimir e digitalizar. Anote resolução, notas extras ou omitidas, compassos divergentes e tempo de correção. O comparador conta alturas por posição, sem realinhamento após inserções. Não mede precisão rítmica.

[Especificações da HP](https://support.hp.com/br-pt/product/product-specs/model/2101277335) · [PDF de várias páginas](https://support.hp.com/br-pt/document/ish_10802971-10804825-16) · [CLI do Audiveris](https://audiveris.github.io/audiveris/_pages/guides/advanced/cli/)


## Estudo 02 • Caminho de volta

No menu, use 9 para abrir a página A4 e imprimir a 100%. Digitalize pelo WebScan em PDF, 300 dpi, qualidade máxima e brilho neutro. Use 8 e selecione a digitalização. A opção 6 continua reservada ao primeiro estudo. Repita com a mesma folha em 600 dpi se disponível, mantendo os demais ajustes. Registre os dois resultados separadamente.

Em 23/12/2026, a conversão do PDF final e a digitalização de 300 dpi produziram o mesmo resultado bruto. A primeira comparação indicou 73/73 porque verificava apenas a sequência, as alturas e as durações. A revisão no MuseScore revelou uma sobreposição no compasso 13. O novo teste interpreta os deslocamentos de tempo do MusicXML e confere início e voz. Nas duas conversões, Si, Dó, Si e Lá entraram uma semicolcheia antes na voz 2. Resultado corrigido em ambas: 69/73 eventos e 15/16 compassos corretos, sem notas extras.

As três ligaduras foram preservadas. Faltou o staccato no primeiro Sol do compasso 3 e o mf virou sf no compasso 5. A conferência expressiva permanece manual. O arquivo exemplo/Selah-Estudo-02-revisado.musicxml contém as correções editoriais do teste a 300 dpi. Ele passa em 73/73 e deve ficar separado das saídas brutas. A comparação a 600 dpi ainda está pendente.
