# People Analytics RH · Turnover e Custos

**Quem está saindo, por quê, quanto custa e por onde começar a agir.** Painel de RH em Power BI, com análise em Python, sobre uma empresa fictícia, a Meitheal.

### [▶ Abrir o painel interativo](https://app.powerbi.com/view?r=eyJrIjoiMzIxZjFjYjktMGRmMy00ZGI1LWIzYTQtNjhmMjM5NTkzMTAwIiwidCI6Ijc4NzA1NDBkLTMzZTEtNDlhZC04OTFjLTY1ZjY5YzA4ZjNjYiJ9)

Case completo no portfólio: [People Analytics RH · Turnover e Custos](https://luudelfino91-lgtm.github.io/portfolio/#/case/people-analytics-rh)

[![Visão geral do painel](v2/powerbi/telas/v3/1_o_caso.jpg)](https://app.powerbi.com/view?r=eyJrIjoiMzIxZjFjYjktMGRmMy00ZGI1LWIzYTQtNjhmMjM5NTkzMTAwIiwidCI6Ijc4NzA1NDBkLTMzZTEtNDlhZC04OTFjLTY1ZjY5YzA4ZjNjYiJ9)

> **Dados:** base pública e sintética (`HR_comma_sep`). Salários, custos, datas, tipo de saída e 4.112 contratações de 2024–2025 são simulados. Nenhum número descreve uma empresa real.

## O problema

No cenário do projeto, o RH sabe que perde gente, mas não sabe quem, nem por quê. Sem essa resposta, o risco é pagar um programa de retenção para todos, quando o problema está em grupos específicos.

A análise encontrou quatro problemas:

1. **A empresa perde quem mais entrega.** 54% das saídas da base eram de pessoas de alto desempenho.
2. **A carga de trabalho pesa nos dois extremos.** Saem 83% dos sobrecarregados e 75% dos subutilizados, contra 9% de quem tem carga equilibrada.
3. **Há uma janela crítica.** 98% das saídas ocorrem entre o 3º e o 6º ano de casa, com pico no 5º.
4. **Repor custa caro.** São R$ 121,9 mi estimados para repor quem saiu.

## O que fazer primeiro

| Ação | Retorno por R$ 1 (conservador) | Base | Otimista |
|---|---|---|---|
| Aliviar a sobrecarga | R$ 0,74 | **R$ 2,17** | R$ 4,65 |
| Reengajar subutilizados | R$ 0,52 | **R$ 1,51** | R$ 3,24 |
| Carreira para alto desempenho | R$ 0,15 | R$ 0,43 | R$ 0,91 |

A ordem sugerida é aliviar a sobrecarga, depois reengajar os subutilizados. O programa de carreira não se paga em nenhum cenário. No conservador, nenhuma das três ações se paga, então vale testar em um grupo pequeno antes de ampliar.

## O que o painel responde

| Página | Pergunta | Resposta |
|---|---|---|
| Tamanho | Quanto a empresa perde? | Turnover de 16,0% em 2025; o quadro encolheu 0,8% |
| Quem sai | Estamos perdendo quem importa? | 54% das saídas eram de alto desempenho (1.067 pessoas) |
| Por que sai | O que está ligado à saída? | Metade das saídas vem dos extremos de carga; 98% ocorrem entre o 3º e o 6º ano |
| Custo | Quanto custa repor? | R$ 121,9 mi (estimativa), 60% em alto desempenho |
| Quem agir | Com quem conversar primeiro? | 160 ativos se parecem com quem já saiu; 56 em nível crítico |
| Plano | O que se paga? | Aliviar a sobrecarga: R$ 2,17 de volta por R$ 1 no cenário base |

![Por que as pessoas saem](v2/powerbi/telas/v3/4_por_que_sai.jpg)
![Quanto custa](v2/powerbi/telas/v3/5_custo.jpg)

## Decisões técnicas

- **Duplicatas removidas.** 3.008 das 14.999 linhas eram repetidas. Sem elas, a taxa de saída da base cai de 23,8% para 16,6%.
- **Modelo com ressalva.** O AUC de 0,98 fora do treino reflete a base sintética, em que 92% das saídas caem em três grupos bem separados. O score mostra semelhança com quem saiu; não prevê o próximo ano.
- **Simulação testada.** A camada simulada passou em 6 de 6 critérios de realismo.
- **Medidas organizadas.** 91 medidas DAX na tabela `_Medidas`, em pastas na ordem da narrativa. Os títulos das páginas mudam com os filtros, exceto no Método.
- **Relatório gerado por código.** Python escreve o projeto do Power BI (PBIP, PBIR e TMDL) e valida campos, limites e valores antes de abrir.

## Limites

Associação não é causa. Custos e retornos são estimativas feitas com premissas, não resultados medidos.

## Como abrir

1. Baixe o repositório e abra `v2/powerbi/People Analytics RH - Turnover e Custos.pbip` no Power BI Desktop.
2. Em **Transform data > Edit parameters**, aponte `PastaDados` para a pasta `v2/dados/powerbi/` no seu computador, com a barra no final.
3. Clique em **Refresh**.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `v2/analytics/` | Análises em Python, uma por script |
| `v2/dados/powerbi/` | Tabelas que alimentam o painel |
| `v2/docs/` | Achados, decisões e regras da simulação |
| `v2/powerbi/` | Projeto do Power BI e geradores |
| Demais pastas | Versão anterior do projeto, a VELA ([documentação](docs/00_readme_vela.md)) |

**Ferramentas:** Power BI, DAX, Power Query, Python (pandas, scikit-learn, XGBoost).

---
**Lucas Delfino** · Data Analytics & BI
