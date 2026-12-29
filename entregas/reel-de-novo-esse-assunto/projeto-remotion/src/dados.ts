// Tudo que se ajusta no vídeo está aqui. Tempos em quadros (30 por segundo).
export const FPS = 30;
export const DURACAO = 1232;

export const COR = {
  verde: "#1F3B2D",
  vermelho: "#B3261E",
  mostarda: "#D9A02B",
  creme: "#EFE6D2",
};

// Área segura pedida: 220 no topo, 420 embaixo, 90 nas laterais.
export const SEGURO = {topo: 220, baixo: 1500, esq: 90, dir: 990};

const s = (seg: number) => Math.round(seg * FPS);

// Zoom de 100 para 106 por cento, com corte seco. [início, fim]
export const ENFASE: [number, number][] = [
  [66, 140], // mais cruéis que você pode dizer pra quem tem borderline
  [322, 389], // e o que acontece depois ninguém vê
  [486, 546], // e ainda com vergonha de sentir
  [578, 637], // se já teve até pedido de desculpa
  [824, 874], // e tem o direito de cansar
  [918, 954], // sem calar a pessoa
  [993, 1019], // fala assim
  [1199, 1232], // pra quem já te disse
];

// Trechos em que o texto grande está na tela: a legenda some.
export const TEXTO_GRANDE = {
  abertura: [0, 41],
  funciona: [158, 189],
  doisLados: [646, 748],
  frase: [1019, 1154],
} as const;

export type Broll = {
  arquivo: string;
  entra: number; // primeiro quadro do rasgo de entrada
  sai: number; // último quadro do rasgo de saída
  angulo: number; // direção do rasgo, em graus
  faixa: string; // cor da segunda camada de papel
};
export const RASGO = 7; // duração de cada rasgo, em quadros
export const BROLLS: Record<"festa" | "janela" | "homens", Broll> = {
  festa: {arquivo: "festa.mp4", entra: 243, sai: 329, angulo: 168, faixa: "mostarda"},
  janela: {arquivo: "janela.mp4", entra: 403, sai: 493, angulo: 78, faixa: "vermelho"},
  homens: {arquivo: "homens.mp4", entra: 741, sai: 831, angulo: 12, faixa: "verde"},
};

// Legenda exatamente como foi falada, até 5 palavras por vez.
// [palavra, segundo em que é dita]
type P = [string, number];
export type Bloco = {de: number; ate: number; palavras: {t: string; f: number}[]};
const bloco = (de: number, ate: number, ...p: P[]): Bloco => ({
  de: s(de),
  ate: s(ate),
  palavras: p.map(([t, q]) => ({t, f: Math.min(s(q), s(ate) - 3)})),
});
export const LEGENDA: Bloco[] = [
  bloco(1.367, 1.95, ["Essa", 1.38], ["é", 1.46], ["uma", 1.54], ["das", 1.62], ["coisas", 1.72]),
  bloco(1.95, 2.84, ["mais", 1.95], ["cruéis", 2.18], ["que", 2.56], ["você", 2.7]),
  bloco(2.84, 3.94, ["pode", 2.84], ["dizer", 3.08], ["pra", 3.4], ["quem", 3.74]),
  bloco(3.94, 4.66, ["tem", 3.94], ["borderline.", 4.12]),
  bloco(4.66, 5.267, ["Porque", 4.66], ["a", 4.86], ["frase", 4.98]),
  bloco(6.3, 7.1, ["A", 6.3], ["pessoa", 6.32], ["para", 6.46], ["de", 6.68], ["falar", 6.84]),
  bloco(7.1, 7.68, ["e", 7.1], ["a", 7.34], ["casa", 7.44]),
  bloco(7.68, 8.7, ["fica", 7.68], ["em", 8.14], ["paz.", 8.28]),
  bloco(8.7, 9.84, ["E", 8.7], ["todo", 8.8], ["mundo", 8.88], ["acha", 9.06], ["que", 9.42]),
  bloco(9.84, 10.967, ["ela", 9.84], ["até", 9.98], ["melhorou.", 10.2]),
  bloco(10.967, 11.72, ["E", 10.967], ["o", 11.0], ["que", 11.08], ["acontece", 11.2]),
  bloco(11.72, 12.967, ["depois", 11.72], ["ninguém", 11.94], ["vê.", 12.4]),
  bloco(12.967, 14.36, ["A", 12.967], ["pessoa", 13.05], ["continua", 13.2], ["sentindo", 13.6]),
  bloco(14.36, 15.1, ["a", 14.38], ["mesma", 14.44], ["coisa.", 14.64]),
  bloco(15.1, 16.22, ["Só", 15.12], ["que", 15.32], ["agora", 15.46], ["sozinha", 15.62]),
  bloco(16.22, 17.56, ["e", 16.22], ["ainda", 16.4], ["com", 16.64], ["vergonha", 16.82]),
  bloco(17.56, 18.14, ["de", 17.56], ["sentir.", 17.66]),
  bloco(18.14, 18.9, ["Por", 18.14], ["que", 18.24], ["ela", 18.36], ["voltava", 18.5]),
  bloco(18.9, 19.78, ["no", 18.9], ["assunto,", 18.98], ["se", 19.26], ["já", 19.42], ["teve", 19.54]),
  bloco(19.78, 21.233, ["até", 19.78], ["pedido", 19.98], ["de", 20.38], ["desculpa?", 20.54]),
  bloco(21.233, 21.53, ["Porque", 21.26]),
  bloco(24.93, 25.8, ["Quem", 24.93], ["ouve", 25.04], ["a", 25.24], ["mesma", 25.34], ["história", 25.5]),
  bloco(25.8, 27.9, ["dez", 25.8], ["vezes", 26.06], ["também", 26.46], ["cansa.", 26.82]),
  bloco(27.9, 28.34, ["E", 27.9], ["tem", 27.96], ["o", 28.02], ["direito", 28.08]),
  bloco(28.34, 29.12, ["de", 28.34], ["cansar.", 28.46]),
  bloco(29.12, 29.74, ["Mas", 29.12], ["dá", 29.2], ["pra", 29.3], ["falar", 29.44]),
  bloco(29.74, 30.6, ["do", 29.74], ["seu", 29.86], ["cansaço", 29.98]),
  bloco(30.6, 31.66, ["sem", 30.6], ["calar", 30.76], ["a", 31.06], ["pessoa.", 31.12]),
  bloco(31.66, 33.08, ["É", 31.66], ["só", 31.78], ["trocar", 31.92], ["a", 32.26], ["frase.", 32.32]),
  bloco(33.08, 33.967, ["Fala", 33.09], ["assim.", 33.28]),
  bloco(38.467, 40.0, ["Aí", 38.6], ["depois", 38.7], ["conversa", 38.9], ["mesmo.", 39.4]),
  bloco(40.0, 41.1, ["Pra", 40.05], ["quem", 40.2], ["já", 40.32], ["te", 40.42], ["disse.", 40.48]),
];
