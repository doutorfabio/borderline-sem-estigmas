# Novo: Borderline Sem Estigma

Repositório do Dr. Fabio Schmidt (@drfabioschmidt).

## Antes de qualquer resposta ou tarefa

Leia `memoria/BRAIN.md` e `memoria/brain.json`. As regras do BRAIN.md prevalecem sobre preferência do Claude. Se violar um anti-pattern, registre na hora em `memoria/brain-log.md` (direto no `main`, como o resto de `memoria/`) e atualize `ultima_violacao` no `brain.json`. Pedido dele em 07/11/2026.

## Antes de criar ou revisar qualquer peça

Leia, nesta ordem:
1. `memoria/aprendizados.md`: o que ele já corrigiu, rejeitou e aprovou. É obrigatório.
2. `memoria/correcoes.md`: correções mais recentes.
3. `memoria/conta.md`: oferta, preços e dados.
4. `memoria/ja-produzido.md`: gigantes e teses já usadas.
5. `memoria/a-decidir.md`: contradições ainda abertas.
6. Para vídeo: `memoria/efeitos-video-aprovados.md`. Para carrossel: skill `carrossel-composicao` (composição e estilos visuais).
7. Skill `historico-borderline-180d` para não repetir tese.
8. Para tema, ideia ou formato que já funcionou fora: skill `pesquisa-validados` (Vamos + memória + histórico).

Se a peça bater em algo que ele já rejeitou, refaça antes de entregar.

## Ferramentas de vídeo: escolher sozinho

Pedido dele em 27/12/2026: usar sempre, "sem precisar lembrar". Em todo vídeo ou animação, veja se uma destas melhora a peça e proponha, sem esperar que ele cite o nome:

- Animação com estilo próprio (papel, aquarela, quadro branco, colagem, mapa): skill `lemo-opuscar`, 99 estilos. Escolha um que caiba no tema e mostre quadros parados, em vez de mandar a lista.
- 3D, câmera atravessando cenário, objeto com volume: skill `blender`, 95 guias.
- Efeito sonoro: `memoria/sfx/` primeiro. Se nada servir, skill `earshot`, 922 sons.

Se nenhuma melhorar a peça, não use. Imagem e vídeo realistas continuam no Muse. Estilo novo só vai para o vídeo depois do ok dele nos quadros. Cada skill instala o próprio programa na primeira vez que é usada na sessão.

## Quando ele corrigir, rejeitar ou aprovar algo

Registre na hora em `memoria/correcoes.md`, com data e a frase dele. Não espere o fim da sessão.

Grave direto no branch `main`, não no branch da sessão. O Dr. Fabio autorizou isso de forma permanente em 24/10/2026, só para arquivos dentro de `memoria/`. Use a ferramenta do GitHub que cria ou atualiza arquivo (`create_or_update_file`, branch `main`), lendo antes a versão atual para não apagar o que outra sessão escreveu. Qualquer outro arquivo segue o fluxo normal de branch.

## Por que isto existe

Até 24/10/2026 cada sessão salvava o aprendizado no próprio branch, que nunca entrava no principal. A sessão seguinte começava do principal e não via nada. A memória só funciona se `memoria/` estiver no branch principal.
