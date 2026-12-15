# Camada simulada de RH (para aprovação)
VELA People Analytics v2 · 14/12/2026

Objetivo: permitir os indicadores dos painéis de RH de mercado (headcount no tempo, admissões, turnover em 12 meses, voluntário × involuntário, 1º ano, por gestor) sobre uma base que é uma foto sem datas. Tudo aqui tem prefixo `sim_` e aparece no Método como simulado.

## Restrições da base
- 10.000 ativos e 1.991 desligados; tempo de casa de 2 a 10 anos. **Ninguém tem menos de 2 anos de casa.**
- Consequência: só com as pessoas da base, não existem admissões depois de 2023 nem saídas no 1º ano. Uma curva de headcount feita só com elas mostraria a empresa encolhendo e parando de contratar, o que é artefato, não achado.

## Regras propostas
| Campo | Regra | Por quê |
|---|---|---|
| Data de corte | 31/12/2025 | Fecha 3 anos completos (2023–2025) |
| `sim_data_saida` (desligados) | Mês sorteado uniforme entre jan/2023 e dez/2025, dia 1–28 | Sem sazonalidade inventada |
| `sim_data_admissao` | Data de saída (ou corte) menos `time_spend_company` anos, menos 0–11 meses | Respeita o tempo de casa da base |
| `sim_tipo_saida` | Voluntária ou involuntária. Involuntária com 35% de chance se avaliação < 0,55, e 5% nos demais | Proporção típica de mercado (cerca de 1/4 involuntária); declarado como regra |
| `saida_lamentavel` | Saiu e avaliação ≥ 0,75. **Derivada da base, não simulada** | Conceito de "regrettable" da Visier e da Workday |
| `sim_gestor` | Times de 8 a 14 pessoas dentro de cada departamento, sorteio aleatório | Mostra o turnover por gestor; com sorteio, a diferença entre gestores deve ser ruído, e o painel diz isso com teste |
| Novos contratados 2024–2025 (B2) | Pessoas simuladas, sem atributos de satisfação ou avaliação, contratadas para manter o headcount estável, com saída no 1º ano de 12% a 15% ao ano | Libera admissões, headcount estável e turnover de 1º ano; ficam fora de todas as análises de causa |

## Decisão sua
- **B1.** Só as pessoas da base. Mais honesto; o painel mostra headcount caindo e sem turnover de 1º ano, com explicação no Método.
- **B2. (recomendo)** B1 mais a coorte simulada de novos contratados 2024–2025. O painel fica parecido com os de mercado; essa coorte nunca entra nas páginas de "por que saem" nem no modelo.
