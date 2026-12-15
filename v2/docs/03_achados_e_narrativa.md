# Achados e narrativa do relatório v2
VELA People Analytics v2 · 14/12/2026 · base sem duplicatas (11.991) + camada simulada B2

Todos os números saem dos scripts em `v2/analytics/` (saídas em `analytics/out/`). O que é simulado está marcado com **(sim)**.

## A narrativa em uma frase
**A empresa não perde gente por acaso nem por departamento: perde em dois extremos de carga de trabalho e numa janela de 3 a 6 anos de casa. Metade de quem sai é gente de alto desempenho, e agir só nos grupos certos se paga.**

## Roteiro com título-conclusão

| Página | Pergunta | Título-conclusão (proposta) | Evidência |
|---|---|---|---|
| O caso | O que a diretoria perguntou? | "Seis perguntas, seis respostas" | Resumo das páginas abaixo |
| Ato 1 · Quantos somos e quanto saímos | Qual o tamanho do problema? | "16% da empresa saiu em 2025, e 84% dessas saídas foram por decisão do colaborador" | Headcount médio 13.834 (sim); 2.214 saídas; turnover 16,0%, voluntário 13,5 p.p., involuntário 2,5 p.p. (sim); 1º ano 8,7% (sim) |
| Ato 2 · Quem sai | Estamos perdendo quem importa? | "Metade de quem sai é alto desempenho: 1.067 saídas lamentáveis" | 53,6% das saídas com avaliação ≥ 0,75 (robusto: 49,6% a 54,6% entre os cortes 0,70 e 0,80). Estrela insatisfeita: 60,7% saem, 3,7× a média. Três perfis: desengajado 45,6%, disputado pelo mercado 28%, esgotado 27% |
| Ato 3 · Quando e por que sai | O que empurra para fora? | "Ninguém sai nos 2 primeiros anos nem depois dos 7. O risco mora entre 3 e 6 anos e nos dois extremos de carga" | 98,4% das saídas entre 3 e 6 anos (22,3% de taxa contra 1,0% fora; pico de 45,4% aos 5 anos). Sobrecarga: 83,4% saem. Subutilização: 74,7%. As duas são metade das saídas. Faixa de 161–220 h: menos de 3% |
| Ato 3 (cont.) | Salário e promoção seguram? | "Salário alto e promoção seguram, mesmo com a carga controlada" | Controlando carga, satisfação e tempo de casa: salário alto reduz a chance de saída em 82% (OR 0,18; IC 0,13–0,26), promoção em 69% (OR 0,31; IC 0,13–0,73) |
| Ato 4 · Quanto custa | Quanto isso custa? | "R$ 122 mi em reposição, 60% disso em gente de alto desempenho" | Faixa de cenários R$ 72 mi a R$ 144 mi (sim: salário e % de reposição). Custo médio por saída R$ 61 mil |
| Ato 5 · Quem agir primeiro | Quem acompanhar agora? | "160 ativos têm perfil parecido com o de quem saiu" | Score validado fora da amostra; 104 em risco alto e 56 em risco crítico. Ver ressalva do modelo |
| Ato 6 · O plano | O que fazer primeiro? | "Ações focadas se pagam; um programa amplo não" | Cenário base: aliviar a sobrecarga devolve R$ 2,17 por R$ 1 (líquido R$ 5,6 mi); reengajar subutilizados R$ 1,51; carreira ampla para alto desempenho com 3–6 anos R$ 0,43 (prejuízo em todos os cenários) |
| Método | Dá para confiar? | "O que testamos, o que caiu, o que é simulado" | Abaixo |

Regra do Ato 1: os números de 2025 levam o selo "simulado". Não mostrar comparação com 2024, sazonalidade nem tendência mensal de saídas: todas as saídas da base foram datadas em 2025 e o mês foi sorteado, então essas leituras mostrariam a simulação, não as pessoas.

## Método: o que vai para a página
- **Base sintética.** 3.008 linhas duplicadas removidas (20%). 92% das saídas caem em três "ilhas" de satisfação × avaliação; 7 projetos, mais de 290 h ou satisfação ≤ 0,11 dão 100% de saída. Por isso o modelo acerta quase tudo (AUC ≈ 0,98 no holdout; 0,985 com XGBoost de 300 árvores, profundidade 4, taxa 0,05, semente 42): é a base, não mérito do modelo.
- **Hipóteses descartadas, com número.** Departamento: amplitude de 6,9 p.p.; só Management (−4,9 p.p.) e P&D (−4,6 p.p.) diferem do resto com 95% de confiança. Acidente de trabalho reduz a saída em 12,9 p.p., o que não tem explicação de negócio e parece regra do gerador. Turnover por gestor: de 0% a 55%, mas é ruído (p = 0,25), porque os times foram sorteados.
- **Simulado.** Salários e custo de reposição (v1); datas de admissão e saída, tipo de saída, gestores e a coorte de novos contratados 2024–2025 (B2). A camada passou nos 6 critérios de realismo: turnover 16,0% (referência 12–25%), 84% voluntário (65–90%), headcount −0,8% no ano, 1º ano 8,7% (5–15%) e abaixo da janela de 3–6 anos (22,3%), coerente com a base.
- **Score de risco.** Calibrado (decis previstos batem com os observados), mas a base é uma foto: o score diz "parecido com quem já saiu", não prevê o próximo ano. Ativos têm score médio de 2,1%. A lista orienta conversa, não decisão.
- **Associação não é causa.** Os efeitos de salário e promoção são associações controladas, não experimentos.

## Mudanças de leitura em relação à v1
| v1 | v2 | Motivo |
|---|---|---|
| Turnover 23,8% | 16,6% na base; 16,0% em 2025 (sim) | Duplicatas |
| Estrela insatisfeita 70,7% | 60,7% | Duplicatas |
| Retorno do simulador R$ 1,17 a R$ 1,52 para "todos acima do corte" | Por alavanca: R$ 2,17, R$ 1,51 e R$ 0,43 | Ações separadas por grupo mostram onde o dinheiro volta |
| Lista de 214 ativos com risco ≥ 20% | 160 | Base sem duplicatas |
