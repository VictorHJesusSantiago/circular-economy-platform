# Plano e progresso

## Atualização de expansão

Os módulos de balanço de materiais e qualidade de indicadores foram integrados à API e ao relatório JSON do produto. O CSV do produto inclui balanço por unidade, lacunas e incerteza dos indicadores. A comparação de cenários foi integrada à API e à interface. A validade temporal dos fatores passou a ser verificada antes dos cálculos. A comparação ainda não tem exportação própria.

A auditoria atual encontrou 24 arquivos elegíveis, 4.844 linhas efetivas no total e nenhum arquivo abaixo de 101 linhas. Faltam 977 arquivos para a meta de 1.001. A suíte atual executou 132 testes com sucesso; a compilação Python e a verificação de sintaxe JavaScript passaram. Os números abaixo registram a etapa anterior.

## Objetivo

Entregar uma plataforma local funcional para inventário de sustentabilidade e economia circular, com API HTTP, interface web, SQLite, proveniência por indicador, cenários simulados e relatórios exportáveis.

## Etapas funcionais

| Etapa | Estado | Evidência concreta |
|---|---|---|
| 1. Esquema e dados sintéticos | Concluída | SQLite versionado, relações, restrições, índices e seed idempotente |
| 2. Organização, instalações e catálogo | Concluída | Cadastro de organizações, instalações, produtos, fornecedores e materiais pela API e interface |
| 3. Origem de materiais | Concluída | Associação de produto, quantidade, unidade, fornecedor e declaração de origem |
| 4. Fatores e indicadores | Concluída | Fator UK 2026 citado; unidade, período, origem, método, versão e qualidade no contrato do indicador |
| 5. Evidências e permissões | Concluída | Referências submetidas, revisão independente, papéis, sessão, CSRF, expiração e revogação |
| 6. Histórico e certificações | Concluída | Histórico transacional; validade de certificado depende de evidência aprovada e não sintética |
| 7. Inventário e metas | Concluída | Categorias ambientais, instalações, metas e estados de qualidade persistidos |
| 8. Cenários e relatórios | Concluída | Indicadores selecionados explicitamente, validação de período/unidade, snapshots, lacunas e exportação JSON/CSV |
| 9. Interface responsiva | Concluída | Fluxos web em português, status de cenário, cadastros, revisão e downloads |
| 10. Testes e verificadores | Concluída | 95 testes aprovados; compilação Python, sintaxe JavaScript e auditoria executadas |
| 11. Documentação multilíngue | Concluída | README em inglês, português e espanhol, mais dicionário, registro de fatores e progresso |
| 12. Escala de 1.001 arquivos próprios | Não atingida | Auditoria comprova 18 arquivos elegíveis e 983 arquivos faltantes; nenhum conteúdo artificial foi contado |

## Contagem verificada

Auditoria executada ao final das alterações:

```powershell
python tools/audit_scale.py --output reports/SCALE_AUDIT.tsv
```

| Medida | Resultado reproduzível |
|---|---:|
| Arquivos próprios de código, teste e script no escopo | 18 |
| Linhas efetivas somadas nesses arquivos | 3.977 |
| Arquivos com pelo menos 101 linhas efetivas | 18 |
| Arquivos abaixo de 101 linhas efetivas | 0 |
| Arquivos exigidos pelo usuário | 1.001 |
| Diferença para o requisito de escala | 983 arquivos |
| Requisito de escala cumprido | Não |

O relatório `reports/SCALE_AUDIT.tsv` lista cada caminho, as linhas efetivas e sua classificação, além dos totais. O auditor exclui documentação, configuração, dependências, arquivos gerados/minificados, caches, bancos, binários, recursos e saídas de build. Python exclui linhas vazias, comentários e docstrings; os outros arquivos de código excluem linhas vazias e comentários reconhecidos pelo lexer do auditor.

Nenhuma estimativa substitui a saída da ferramenta. Os 18 arquivos passaram o limite individual de 101 linhas. O número exigido de arquivos não passou de 18 para 1.001; portanto, o requisito completo permanece pendente e não é declarado cumprido.

## Verificações finais

| Verificação | Resultado |
|---|---|
| Testes automatizados | `python -m unittest discover -s tests -q`: 95 testes, aprovados |
| Sintaxe e bytecode Python | `python -m compileall -q app.py auth.py database.py domain.py reporting.py seed.py services.py tests tools`: aprovado |
| Sintaxe JavaScript | `node --check static/app.js`: aprovado |
| Auditoria de escala | 18 de 18 arquivos passam o piso individual; total alvo de 1.001 não atingido |
| Fluxos HTTP ponta a ponta | Exercitados pela suíte de testes sobre servidor e banco temporários |
| Dependências/build | Não há build frontend ou dependências externas de execução |

## Limites e pendências funcionais

- O cenário multiplica atividade compatível por fatores documentados; não é uma avaliação completa do ciclo de vida.
- O seed contém um fator ambiental documentado: gás natural britânico de 2026.
- Não há fatores carregados para materiais, eletricidade, transporte, água, resíduos ou fim de vida.
- Referências e checksums de evidência são informados pelo usuário; anexos não são armazenados e hashes não são recalculados.
- SQLite é local, sem criptografia em repouso, replicação ou isolamento multi-tenant por organização.
- A aplicação não tem implantação remota; o servidor usa loopback.
- A exigência de 1.001 arquivos de primeira parte com 101 linhas efetivas cada não foi atendida. Não se adicionaram arquivos repetidos, wrappers, stubs ou código gerado para inflar a contagem.
