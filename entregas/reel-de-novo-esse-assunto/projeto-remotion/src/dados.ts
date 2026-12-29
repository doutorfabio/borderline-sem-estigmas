// Linha do tempo. Tudo é escrito no tempo da GRAVAÇÃO e convertido para o vídeo cortado.
export const FPS = 30;
// Respiros tirados, em quadros da gravação: sempre em silêncio medido e colados num corte.
export const TIRADO: [number, number][] = [
  [37, 41], [387, 389], [637, 640], [746, 748], [831, 835], [870, 874],
  [989, 993], [1012, 1017], [1117, 1120], [1152, 1157], [1197, 1201],
];
export const q = (n: number) => {
  let r = n;
  for (const [a, b] of TIRADO) {
    if (n >= b) r -= b - a;
    else if (n > a) r -= n - a;
  }
  return r;
};
export const s = (seg: number) => q(Math.floor(seg * FPS + 0.35));
export const DURACAO = q(1228) + 16;

export const COR = {verde: "#1F3B2D", vermelho: "#B3261E", mostarda: "#D9A02B", creme: "#EFE6D2"};
export const RASGO = 7;

// Cenas, em quadros da gravação. As trocas caem em corte da gravação ou no começo de uma palavra.
export const C = {
  funciona: [140, 189],
  calada: [189, 213], // a pessoa para de falar
  casa: [213, 261], // e a casa fica em paz
  festa: [261, 329],
  janela: [389, 456],
  sozinha: [456, 486],
  volta: [546, 637], // por que ela voltava no assunto
  lados: [637, 748],
  homens: [748, 837],
  trocar: [954, 993],
  frase: [1012, 1154],
  fim: [1197, 1260],
} as const;
export const dentro = (f: number, [a, b]: readonly number[]) => f >= q(a) && f < (b > 1228 ? 9999 : q(b));

// Tamanho do rosto em cada tomada: 100 ou 106 por cento, trocando só no corte.
export const ZOOM: [number, number, number][] = [
  [0, 41, 1], [41, 140, 1.06], [329, 389, 1], [486, 546, 1.06], [837, 874, 1], [874, 954, 1.06], [993, 1017, 1], [1154, 1201, 1.06],
];

// Legenda: n = normal, t = tarja vermelha, m = tarja mostarda, g = palavra grande
export type Estilo = "n" | "t" | "m" | "g" | "gm";
type L = [Estilo, ...[string, number][]];
export type Bloco = {de: number; ate: number; modo: number; linhas: {e: Estilo; p: {t: string; f: number}[]}[]};
let k = 0;
const b = (de: number, ate: number, ...l: L[]): Bloco => ({
  de: s(de), ate: s(ate), modo: k++ % 3,
  linhas: l.map(([e, ...p]) => ({e, p: (p as [string, number][]).map(([t, x]) => ({t, f: s(x)}))})),
});
export const LEGENDA: Bloco[] = [
  b(1.37, 1.95, ["n", ["Essa", 1.38], ["é", 1.46], ["uma", 1.54]], ["n", ["das", 1.62], ["coisas", 1.72]]),
  b(1.95, 2.56, ["n", ["mais", 1.95]], ["t", ["CRUÉIS", 2.18]]),
  b(2.56, 3.4, ["n", ["que", 2.56], ["você", 2.7]], ["n", ["pode", 2.84], ["dizer", 3.08]]),
  b(3.4, 4.667, ["n", ["pra", 3.4], ["quem", 3.74], ["tem", 3.94]], ["gm", ["BORDERLINE", 4.12]]),
  b(8.7, 9.42, ["n", ["E", 8.7], ["todo", 8.8], ["mundo", 8.88]], ["g", ["ACHA", 9.06]]),
  b(9.42, 10.967, ["n", ["que", 9.42], ["ela", 9.84], ["até", 9.98]], ["m", ["MELHOROU", 10.2]]),
  b(10.967, 11.94, ["n", ["E", 10.967], ["o", 11.0], ["que", 11.08]], ["n", ["acontece", 11.2], ["depois", 11.72]]),
  b(11.94, 12.967, ["g", ["NINGUÉM", 11.94]], ["g", ["VÊ", 12.4]]),
  b(12.967, 14.36, ["n", ["A", 12.967], ["pessoa", 13.05]], ["n", ["continua", 13.2], ["sentindo", 13.6]]),
  b(14.36, 15.2, ["n", ["a", 14.36]], ["m", ["MESMA", 14.44], ["COISA", 14.64]]),
  b(16.2, 16.82, ["n", ["e", 16.22], ["ainda", 16.4], ["com", 16.64]]),
  b(16.82, 17.56, ["g", ["VERGONHA", 16.82]]),
  b(17.56, 18.2, ["n", ["de", 17.56]], ["t", ["SENTIR", 17.66]]),
  b(24.93, 25.8, ["n", ["Quem", 24.93], ["ouve", 25.04]], ["n", ["a", 25.24], ["mesma", 25.34], ["história", 25.5]]),
  b(25.8, 26.46, ["g", ["DEZ", 25.8], ["VEZES", 26.06]]),
  b(26.46, 27.92, ["n", ["também", 26.46]], ["t", ["CANSA", 26.82]]),
  b(27.92, 28.34, ["n", ["E", 27.92], ["tem", 27.96], ["o", 28.02]], ["gm", ["DIREITO", 28.08]]),
  b(28.34, 29.12, ["n", ["de", 28.34]], ["t", ["CANSAR", 28.46]]),
  b(29.13, 29.74, ["n", ["Mas", 29.12], ["dá", 29.2]], ["n", ["pra", 29.3], ["falar", 29.44]]),
  b(29.74, 30.6, ["n", ["do", 29.74], ["seu", 29.86]], ["m", ["CANSAÇO", 29.98]]),
  b(30.6, 31.8, ["n", ["sem", 30.6]], ["g", ["CALAR", 30.76]], ["n", ["a", 31.06], ["pessoa", 31.12]]),
  b(33.1, 33.9, ["gm", ["FALA", 33.1]], ["gm", ["ASSIM", 33.28]]),
  b(38.467, 39.4, ["n", ["Aí", 38.6], ["depois", 38.7]], ["g", ["CONVERSA", 38.9]]),
  b(39.4, 40.0, ["t", ["MESMO", 39.4]]),
];

// Efeitos: [arquivo, segundo da gravação em que o som bate, volume (pico), velocidade]
export const SOM: [string, number, number, number?][] = [
  ["papel", 0.1, 0.2], ["papel", 0.5, 0.2, 1.08],
  ["swipe", 1.367, 0.13], ["carimbo1", 2.2, 0.17], ["carimbo2", 4.15, 0.2],
  ["swipe", 4.667, 0.14, 1.08], ["clique", 4.68, 0.1], ["carimbo1", 5.3, 0.24],
  ["foto", 6.32, 0.17], ["rasgo2", 6.52, 0.2], ["foto2", 7.12, 0.16], ["papel", 7.4, 0.2], ["carimbo2", 8.3, 0.2],
  ["rasgo1", 8.6, 0.19], ["pop", 10.22, 0.13],
  ["swipe", 10.967, 0.13], ["carimbo1", 11.96, 0.17], ["carimbo2", 12.42, 0.19],
  ["rasgo2", 12.88, 0.19], ["pop", 14.46, 0.13],
  ["fino", 15.2, 0.12], ["tique", 15.64, 0.16],
  ["swipe", 16.22, 0.13], ["carimbo1", 16.84, 0.2],
  ["foto", 18.2, 0.17], ["papel", 18.99, 0.22], ["papel", 19.3, 0.16, 1.1], ["carimbo2", 20.0, 0.2], ["fino", 20.7, 0.14, 1.25],
  ["foto2", 21.36, 0.16], ["papel", 22.61, 0.2], ["rasgo1", 23.6, 0.2], ["carimbo1", 24.27, 0.2],
  ["rasgo2", 24.84, 0.19],
  ...Array.from({length: 10}, (_, i) => ["toque", 25.83 + (i * 2) / 30, i % 5 === 4 ? 0.15 : 0.09, 0.96 + (i % 4) * 0.03] as [string, number, number, number]),
  ["carimbo2", 26.84, 0.17],
  ["swipe", 27.92, 0.13], ["clique", 28.12, 0.1], ["swipe", 29.13, 0.12, 1.08], ["pop", 30.0, 0.12], ["carimbo1", 30.78, 0.19],
  ["foto", 31.82, 0.16], ["rasgo1", 32.0, 0.2], ["papel", 32.36, 0.2],
  ["swipe", 33.1, 0.13], ["carimbo2", 33.3, 0.18],
  ["foto2", 33.95, 0.15], ["papel", 35.05, 0.2], ["pop", 36.4, 0.1], ["papel", 37.42, 0.22],
  ["swipe", 38.5, 0.13], ["carimbo1", 38.92, 0.18],
  ["fino", 40.03, 0.13], ["clique", 40.22, 0.1], ["papel", 40.72, 0.2], ["carimbo2", 40.92, 0.2],
];
export const SFX: Record<string, {pico: number; dur: number}> = {
  swipe: {pico: 0.17, dur: 0.6},
  fino: {pico: 0.437, dur: 1},
  clique: {pico: 0.062, dur: 0.5},
  pop: {pico: 0.095, dur: 0.6},
  foto: {pico: 0.155, dur: 0.58},
  foto2: {pico: 0.206, dur: 0.7},
  carimbo1: {pico: 0.109, dur: 0.42},
  carimbo2: {pico: 0.086, dur: 0.42},
  tique: {pico: 0.071, dur: 0.3},
  toque: {pico: 0.007, dur: 0.35},
  papel: {pico: 0.111, dur: 0.36},
  rasgo1: {pico: 0.182, dur: 0.86},
  rasgo2: {pico: 0.151, dur: 0.55},
};
