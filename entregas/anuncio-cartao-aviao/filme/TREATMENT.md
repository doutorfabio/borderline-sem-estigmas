# Cartão do avião, filme pop-up

28 s, 1080x1920, 24 qps. Anúncio e Stories do Protocolo 7 Dias. Público: quem convive com borderline.
Um livro de papel aberto na mesa. Quatro páginas: cabine, cozinha, cartão com sete quadros, cozinha depois. A turbulência é a crise, nunca a pessoa.

| Tempo | Página | Texto |
|---|---|---|
| 0 a 4 s | Comissária mostra o cartão | ANTES DE DECOLAR, ALGUÉM EXPLICA O QUE FAZER NA TURBULÊNCIA |
| 4 a 8 s | Cozinha treme, nuvens descem, xícaras pulam | NA CRISE DO BORDERLINE, NINGUÉM TE EXPLICOU. |
| 8 a 12 s | A mãe tenta uma coisa por segundo | VOCÊ EXPLICA. PROMETE. GRITA. PEDE DESCULPA. |
| 12 a 19 s | Sete procedimentos, um a cada 0,6 s | PROTOCOLO 7 DIAS, UM PROCEDIMENTO POR DIA |
| 19 a 23,7 s | Mesma mesa, tremor passando, cartão na mesa | A PRÓXIMA CRISE PODE VIR. VOCÊ VAI SABER POR ONDE COMEÇAR. |
| 23,7 a 28 s | Livro fecha | COMENTE COMEÇAR (Stories: RESPONDA COMEÇAR) |

Refazer: `node filme/render.js faixa <pasta> 0 672 3 0` (e 1, 2, em paralelo), com `CONSULTA=n=4`; final dos Stories com `CONSULTA="n=4&final=RESPONDA"` do quadro 570 em diante. Som: `python3 filme/som.py <pasta>`. Tempo de render: cerca de 1,5 s por quadro com três processos.
