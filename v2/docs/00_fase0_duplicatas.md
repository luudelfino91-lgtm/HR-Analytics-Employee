# Fase 0 · Reconciliação da v1 e linhas duplicadas
VELA People Analytics v2 · 14/12/2026 · script `v2/reconciliacao/01_fase0_duplicatas.py`

## Reconciliação
Na base completa (14.999 linhas), o script reproduz os números oficiais da v1 (docs/09_auditoria.md): 23,81% de saída, 98,5% das saídas entre 3 e 6 anos, 56,6% de saída aos 5 anos, estrela insatisfeita n = 1.271 com 70,7%, r = 0,105, V de departamento 0,076, V de projetos 0,599, acidente 7,8% contra 26,5%. Única diferença: V de tempo de casa dá 0,375 (v1: 0,357), provavelmente por agrupamento diferente dos anos. A conferir no A2.

## Duplicatas
- 3.008 linhas (20,1%) são cópias exatas de outra linha. 52,5% delas são de quem saiu (base: 23,8%).
- No holdout da v1, 29,3% das linhas de teste tinham uma gêmea idêntica no treino.
- A v2 trabalha com **11.991 colaboradores: 10.000 ativos e 1.991 desligados (16,6%)**. Base em `v2/dados/base_sem_duplicatas.csv`, com `id_original` apontando para a linha da v1.

## O que muda (completa → sem duplicatas)
| Número | v1 | v2 |
|---|---|---|
| Taxa de saída | 23,8% | **16,6%** |
| Saída aos 5 anos de casa | 56,6% | 45,4% |
| Estrela insatisfeita (n / saída) | 1.271 / 70,7% | 833 / 60,7% |
| V de Cramér · tempo de casa | 0,375 | 0,329 |
| V de Cramér · departamento | 0,076 | 0,042 |
| V de Cramér · projetos | 0,599 | 0,556 |
| Saída com acidente / sem | 7,8% / 26,5% | 5,7% / 18,6% |
| Saída por faixa salarial (baixa / média / alta) | 29,7 / 20,4 / 6,6% | 20,5 / 14,6 / 4,8% |
| Saídas entre 3 e 6 anos | 98,5% | 98,4% |
| AUC XGBoost (validação cruzada) | 0,993 | **0,985** |

## Leitura
1. As duplicatas inflavam a taxa de saída em 7,2 p.p. e todos os custos derivados dela. Todo número da v1 precisa ser refeito.
2. As duplicatas explicam só uma parte pequena do AUC (0,993 → 0,985). O resto vem da própria base: ela é sintética e as saídas seguem regras quase determinísticas (7 projetos = 100% de saída; ninguém com 7 anos ou mais saiu). Isso vai para o Método como fato da base, não como mérito do modelo.
3. Os achados de direção se mantêm (tempo de casa, projetos, satisfação, salário). Os tamanhos mudam.
