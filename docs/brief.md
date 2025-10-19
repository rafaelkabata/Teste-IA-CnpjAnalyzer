# Brief do Projeto: Sistema de Análise Automatizada de CNPJ para IES

**Projeto:** CNPJ Analyzer - Principia
**Data:** 2025-10-19
**Analista:** Mary (Business Analyst)
**Versão:** 2.0.0

---

## Resumo Executivo

O **CNPJ Analyzer** é um sistema inteligente baseado em agentes de IA que automatiza a análise preliminar de CNPJs de Instituições de Ensino Superior (IES) para a Principia, uma fintech especializada em crédito educacional. O sistema reduz o tempo médio de análise de 30 minutos para segundos, padroniza decisões através de critérios objetivos e mensuráveis, e elimina gargalos operacionais causados pelo crescente volume de solicitações (~100 análises/dia).

**Valor Principal:** Transformar uma operação manual, lenta e inconsistente em um processo automatizado, rápido e padronizado, mantendo alta qualidade nas decisões de risco de crédito.

**Escopo MVP:** Sistema end-to-end que consome a API pública de CNPJ, aplica 8 métricas de risco ponderadas, integra validação com e-MEC, e retorna classificação de risco (score 0-100) com justificativas detalhadas.

---

## Declaração do Problema

### Situação Atual

A Principia, fintech que opera no segmento de gestão de recebíveis e financiamento estudantil, enfrenta problemas críticos no processo de análise de Instituições de Ensino (IES):

**Problemas Identificados:**

1. **Ineficiência Operacional**
   - Cada análise de CNPJ consome ~30 minutos de trabalho de um analista
   - Processo 100% manual: consulta à Receita Federal, verificação cadastral, análise de capital social, histórico, atividades e restrições
   - Com demanda de ~100 análises/dia, são necessárias **50 horas/dia de trabalho analítico**

2. **Falta de Padronização**
   - Critérios de aprovação/reprovação variam entre analistas
   - Subjetividade nas decisões gera inconsistências
   - Ausência de framework estruturado de análise de risco

3. **Gargalo de Escala**
   - Volume crescente de solicitações está criando bottleneck operacional
   - Tempo de resposta ao cliente aumentando
   - Impossibilidade de escalar proporcionalmente a equipe analítica

4. **Ausência de Rastreabilidade**
   - Justificativas das decisões não são documentadas de forma padronizada
   - Dificuldade em auditar decisões passadas
   - Sem histórico estruturado para machine learning futuro

### Impacto Quantificado

- **Custo de Oportunidade:** 50h/dia = ~1.000h/mês de trabalho analítico manual
- **Risco de Qualidade:** Inconsistência decisória pode gerar perdas financeiras
- **Limitação de Crescimento:** Escalabilidade limitada pela capacidade humana

### Por Que Resolver Agora?

- **Crescimento Acelerado:** Volume de solicitações aumentando exponencialmente
- **Tecnologia Disponível:** APIs públicas de CNPJ + IA generativa tornam solução viável
- **Vantagem Competitiva:** Automação pode reduzir time-to-market e melhorar experiência do cliente

---

## Solução Proposta

### Conceito Central

Sistema automatizado baseado em **arquitetura multi-agente de IA** que:

1. **Coleta dados** de CNPJ via API pública (https://open.cnpja.com) e e-MEC
2. **Analisa** através de 8 métricas de risco ponderadas e objetivas
3. **Classifica** automaticamente em 4 níveis de risco (Aprovado / Aprovado com Ressalvas / Atenção / Reprovado)
4. **Justifica** cada decisão com base nos critérios aplicados
5. **Retorna** output estruturado em formato JSON/YAML com score, classificação e recomendações

### Diferenciais da Solução

**vs. Análise Manual:**
- **Velocidade:** Redução de 30 minutos para ~10 segundos
- **Padronização:** Critérios objetivos e consistentes
- **Escalabilidade:** Análises ilimitadas sem custo marginal
- **Rastreabilidade:** Justificativas automáticas e auditáveis

**vs. Sistemas Tradicionais de Credit Score:**
- **Especialização:** Métricas específicas para IES (CNAEs educacionais, e-MEC, maturidade institucional)
- **Custo Zero (MVP):** Usa apenas APIs públicas gratuitas
- **IA Generativa:** Justificativas em linguagem natural + capacidade de evolução

### Por Que Esta Solução Vai Funcionar?

1. **Dados Estruturados Disponíveis:** API CNPJ fornece 90% dos dados necessários
2. **Critérios Quantificáveis:** Métricas propostas são objetivas e mensuráveis
3. **Validação Regulatória:** Integração com e-MEC adiciona camada de segurança
4. **Decisões Explicáveis:** IA gera justificativas compreensíveis para analistas e clientes
5. **Arquitetura Modular:** Facilita adição de novas métricas e fontes de dados

### Visão de Alto Nível

```
INPUT: 12345678000190
         ↓
[Data Collection Agent] → API CNPJ + e-MEC
         ↓
[Risk Analysis Agent] → Aplica 8 Métricas
         ↓
[Decision Engine Agent] → Calcula Score + Classifica
         ↓
OUTPUT:
{
  "cnpj": "12345678000190",
  "razao_social": "Instituto XYZ de Educação",
  "score": 82,
  "classificacao": "APROVADO COM RESSALVAS",
  "risco": "MÉDIO",
  "justificativas": [
    "Status cadastral: ATIVO (+30 pts)",
    "Tempo de abertura: 4 anos (+15 pts)",
    "Capital social: R$ 250.000 (+10 pts)",
    "ATENÇÃO: Não encontrado credenciamento no e-MEC (-10 pts)"
  ],
  "recomendacoes": [
    "Solicitar comprovação de credenciamento MEC",
    "Verificar histórico de inadimplência em base interna"
  ]
}
```

---

## Usuários-Alvo

### Segmento Primário: Analistas de Crédito - Principia

**Perfil:**
- Profissionais de crédito com experiência em análise de instituições educacionais
- Realizam atualmente 5-10 análises de CNPJ por dia
- Familiarizados com dados da Receita Federal e conceitos de risco de crédito

**Comportamento Atual:**
- Acessam manualmente portais (Receita Federal, e-MEC)
- Compilam informações em planilhas ou documentos internos
- Tomam decisões baseadas em critérios implícitos e experiência pessoal

**Necessidades:**
- Reduzir tempo gasto em coleta e compilação de dados
- Ter framework estruturado para decisões consistentes
- Justificativas claras para defender decisões perante clientes e gestores
- Interface simples e intuitiva (input CNPJ → output resultado)

**Objetivos:**
- Aumentar produtividade (processar mais análises/dia)
- Reduzir margem de erro em decisões
- Focar tempo em análises complexas que requerem julgamento humano

### Segmento Secundário: Gestores de Operações / Compliance

**Perfil:**
- Líderes de equipe responsáveis por qualidade e padronização
- Necessitam auditar decisões e garantir compliance regulatório

**Necessidades:**
- Visibilidade sobre critérios aplicados em cada decisão
- Capacidade de revisar e ajustar pesos/métricas do sistema
- Relatórios agregados sobre padrões de aprovação/reprovação
- Rastreabilidade para auditorias internas e externas

**Objetivos:**
- Garantir consistência nas decisões da equipe
- Demonstrar due diligence para stakeholders e reguladores
- Identificar oportunidades de melhoria no processo

---

## Metas e Métricas de Sucesso

### Objetivos de Negócio

- **Eficiência Operacional:** Reduzir tempo médio de análise de CNPJ de 30 minutos para < 1 minuto (97% de redução) em 3 meses após lançamento
- **Padronização:** Atingir 100% de análises utilizando framework estruturado de 8 métricas em 6 meses
- **Escalabilidade:** Capacidade de processar 500+ análises/dia sem aumento de equipe em 1 ano
- **Qualidade:** Manter taxa de falsos positivos/negativos < 5% (validado por revisão amostral) em 6 meses

### Métricas de Sucesso do Usuário

- **Adoção:** 80% dos analistas utilizando o sistema como ferramenta primária em 2 meses
- **Satisfação:** NPS ≥ 50 entre analistas usuários em 3 meses
- **Produtividade:** Aumento de 200% no número de análises processadas por analista/dia em 3 meses
- **Confiança:** 90% dos analistas concordam que as justificativas geradas são claras e úteis (survey trimestral)

### Indicadores-Chave de Performance (KPIs)

- **Tempo Médio de Análise:** Target < 30 segundos (end-to-end desde input até output)
- **Taxa de Disponibilidade do Sistema:** > 99% uptime
- **Taxa de Override Manual:** < 10% (casos onde analista discorda e reverte decisão automatizada)
- **Acurácia de Classificação:** > 90% concordância entre sistema e revisão manual em amostra de 100 CNPJs
- **Volume Diário Processado:** Crescimento de 100 para 500+ análises/dia em 12 meses

---

## Escopo do MVP

### Funcionalidades Principais (Obrigatórias)

1. **Módulo de Integração com API**
   - Consumir dados de CNPJ via API pública `https://open.cnpja.com/office/{cnpj}`
   - Parsing e normalização de dados retornados (JSON)
   - Tratamento de erros (CNPJ inválido, API indisponível, rate limiting)

2. **Motor de Análise de Risco - 8 Métricas Ponderadas**
   - **Métrica 1:** Regularidade Cadastral (30 pts) - Status ATIVO/INAPTA/SUSPENSA
   - **Métrica 2:** Maturidade da Empresa (20 pts) - Tempo desde abertura
   - **Métrica 3:** Capital Social (15 pts) - Faixas de R$ 50k a R$ 500k+
   - **Métrica 4:** Natureza Jurídica & Porte (10 pts) - S.A./LTDA/Eireli + porte
   - **Métrica 5:** CNAE Educacional (15 pts) - Validação de CNAEs seção 85.xx
   - **Métrica 6:** Integridade Cadastral (10 pts) - Completude de dados
   - **Métrica 7:** Situações Especiais (modificador -50 pts) - Recuperação judicial/Falência
   - **Métrica 8:** Credenciamento MEC (bônus +10 pts) - Integração com e-MEC

   **Justificativa:** Estas 8 métricas cobrem os principais fatores de risco identificados na elicitação e são totalmente calculáveis via API pública.

3. **Integração com e-MEC (Web Scraping)**
   - Consulta automatizada ao portal e-MEC (http://emec.mec.gov.br/)
   - Verificação de credenciamento por CNPJ ou razão social
   - Extração de status (Credenciada / Não Credenciada / Descredenciada)
   - **Justificativa:** Validação regulatória essencial para IES, não disponível em API CNPJ.

4. **Lógica de Classificação de Decisão**
   - Cálculo de score final (0-100 pontos)
   - Classificação em 4 níveis:
     - 85-100: APROVADO (Risco Baixo)
     - 70-84: APROVADO COM RESSALVAS (Risco Médio)
     - 50-69: ATENÇÃO - Análise Manual Recomendada (Risco Médio-Alto)
     - 0-49: REPROVADO (Risco Alto)
   - Geração de justificativas detalhadas por métrica
   - Sugestão de ações/próximos passos conforme classificação

5. **Output Estruturado (JSON/YAML)**
   - Formato padronizado com:
     - Dados cadastrais da IES
     - Score numérico
     - Classificação de risco
     - Breakdown de pontuação por métrica
     - Lista de justificativas
     - Flags de atenção (se houver)
     - Recomendações de próximos passos
   - **Justificativa:** Output estruturado permite integração futura com outros sistemas.

6. **Interface CLI ou Web Simples**
   - Input: Campo para CNPJ (14 dígitos)
   - Botão "Analisar"
   - Output: Visualização estruturada do resultado
   - **Justificativa:** MVP focado em funcionalidade core; UI refinada fica para Fase 2.

### Fora do Escopo do MVP

- Integração com APIs pagas (Serasa, Boa Vista, JusBrasil)
- Análise de processos judiciais
- Monitoramento de reputação online (Reclame Aqui, Google Reviews)
- Banco de dados persistente / histórico de análises
- Sistema de autenticação/autorização de usuários
- Dashboard analytics / relatórios gerenciais
- Machine learning para ajuste automático de pesos
- Análise de filiais (foco apenas em matriz no MVP)
- API REST para integração com outros sistemas internos
- Mobile app

### Critérios de Sucesso do MVP

**O MVP será considerado bem-sucedido se:**

1. Processar 100 CNPJs de IES reais com tempo médio < 1 minuto cada
2. Concordância de classificação ≥ 80% com análise manual em amostra de 50 CNPJs
3. Zero erros críticos (crashes, dados incorretos) em 100 execuções consecutivas
4. Justificativas geradas avaliadas como "claras e úteis" por 3 de 4 analistas em teste de usabilidade
5. Sistema capaz de rodar end-to-end sem intervenção manual

---

## Visão Pós-MVP

### Funcionalidades da Fase 2 (3-6 meses após MVP)

1. **Integração com APIs Pagas - Enriquecimento de Dados**
   - **Serasa/Boa Vista:** Consulta de protestos, negativações, score de crédito
   - **JusBrasil API:** Processos judiciais (trabalhistas, cíveis, criminais)
   - **Prioridade:** Alta - Adiciona camada crítica de análise de risco financeiro

2. **Monitoramento de Reputação Online**
   - Scraping de Reclame Aqui (score + volume de reclamações)
   - Google Reviews / Google My Business (rating + sentimento)
   - **Prioridade:** Média - Complementa análise qualitativa

3. **Persistência e Histórico**
   - Banco de dados para armazenar todas as análises realizadas
   - Capacidade de consultar análises anteriores por CNPJ
   - Tracking de mudanças ao longo do tempo (ex: IES que mudou de status)
   - **Prioridade:** Alta - Essencial para auditoria e ML futuro

4. **Dashboard Gerencial**
   - Visão agregada de análises (volume, distribuição de scores, taxa de aprovação)
   - Filtros por período, classificação, região
   - Alertas para IES que mudaram de status
   - **Prioridade:** Média - Valor para gestores

5. **API REST + Webhooks**
   - Endpoint para integração com sistemas internos da Principia
   - Webhooks para notificações de mudanças em CNPJs monitorados
   - **Prioridade:** Alta se houver sistemas downstream

### Visão de Longo Prazo (1-2 anos)

**Evolução para Plataforma de Inteligência de IES**

- **Machine Learning:** Sistema aprende com override decisions dos analistas para refinar pesos automaticamente
- **Análise Preditiva:** Prever risco de inadimplência com base em padrões históricos
- **Monitoramento Contínuo:** Background jobs que re-analisam IES periodicamente e alertam mudanças críticas
- **Análise de Rede:** Avaliar sócios/administradores em comum entre IES (identificar grupos econômicos)
- **Benchmarking:** Comparar IES com peers do mesmo setor/região/porte
- **IA Conversacional:** Chat interface para analistas fazerem perguntas sobre IES em linguagem natural

### Oportunidades de Expansão

1. **Horizontal:** Expandir para análise de outros tipos de CNPJ além de IES (ex: parceiros comerciais, fornecedores)
2. **Vertical:** Criar módulos especializados para diferentes verticais educacionais (K-12, Cursos Técnicos, EAD, etc.)
3. **SaaS:** Comercializar solução para outras fintechs ou instituições financeiras do setor educacional
4. **Integração com CRM:** Embed de score diretamente em fluxo de onboarding de clientes

---

## Considerações Técnicas

### Requisitos de Plataforma

- **Plataforma Alvo:** Web Application (desktop-first, responsivo)
- **Suporte a Browsers:** Chrome, Firefox, Edge (últimas 2 versões)
- **Requisitos de Performance:**
  - Tempo de resposta end-to-end < 30 segundos (P95)
  - Suporte a 10 análises simultâneas (MVP)
  - Escalável para 100 req/min (Fase 2)

### Preferências de Tecnologia

**Frontend:**
- **Framework:** React.js ou Next.js (ecosystem maduro, fácil contratação)
- **UI Library:** Shadcn/ui ou Material-UI (componentes prontos)
- **State Management:** React Context API ou Zustand (suficiente para MVP)

**Backend:**
- **Language/Framework:** Python (FastAPI) ou Node.js (Express/NestJS)
  - **Justificativa Python:** Melhor ecosystem para IA/ML (LangChain, LangGraph), scraping (BeautifulSoup)
  - **Justificativa Node.js:** Consistência com frontend, async by default
- **Arquitetura de Agentes:** LangGraph (orchestration de multi-agents) + OpenAI/Claude API

**Database:**
- **MVP:** Opcional (análises podem ser stateless)
- **Fase 2:** PostgreSQL (dados relacionais) + Redis (cache de API calls)

**Hosting/Infrastructure:**
- **MVP:** Vercel (frontend) + Railway/Render (backend) - low-cost, zero DevOps
- **Fase 2:** AWS (Lambda + RDS + S3) ou GCP (Cloud Run + Cloud SQL) para escala

### Considerações de Arquitetura

**Estrutura de Repositório:**
- Monorepo (Turborepo) ou Multi-repo (frontend separado de backend)
- Recomendação: **Multi-repo** inicialmente (simplicidade MVP), migrar para monorepo se necessário

**Arquitetura de Serviços:**
```
┌──────────────┐
│   Frontend   │  (React/Next.js)
│   (Vercel)   │
└──────┬───────┘
       │ HTTP/REST
       ▼
┌──────────────┐
│   Backend    │  (FastAPI/Express)
│  API Gateway │
└──────┬───────┘
       │
       ├─► [Agent 1: Data Collector]
       │   ├─► API CNPJ (https://open.cnpja.com)
       │   └─► e-MEC Scraper
       │
       ├─► [Agent 2: Risk Analyzer]
       │   └─► Aplica 8 Métricas + Calcula Score
       │
       └─► [Agent 3: Decision Engine]
           └─► Classifica + Gera Justificativas (LLM)
```

**Requisitos de Integração:**
- **API CNPJ:** Rate limiting? (verificar docs) → Implementar retry logic + exponential backoff
- **e-MEC:** Web scraping → Usar Playwright/Puppeteer + proxy rotation se necessário
- **LLM API:** OpenAI GPT-4 ou Anthropic Claude (para geração de justificativas) → Fallback para GPT-3.5 se timeout

**Segurança/Compliance:**
- **Dados Sensíveis:** CNPJs são públicos, mas razão social + análises podem ser sensíveis
- **LGPD:** Não há dados pessoais (PII) no MVP, mas considerar em Fase 2 se armazenar histórico
- **API Keys:** Gerenciar via variáveis de ambiente (.env + secrets manager em prod)
- **Rate Limiting:** Implementar rate limiting no backend para evitar abuso (10 req/min por IP no MVP)

---

## Restrições e Premissas

### Restrições

**Orçamento:**
- MVP deve utilizar **apenas recursos gratuitos/open-source**
- Budget para LLM API calls: ~$100/mês (suficiente para 1.000-2.000 análises com GPT-4-mini)
- Fase 2: Budget de $500-1.000/mês para APIs pagas (Serasa, etc.)

**Cronograma:**
- **MVP:** 4-6 semanas (1 desenvolvedor full-time)
  - Semana 1-2: Setup + Data Collection Agent + API Integration
  - Semana 3-4: Risk Analyzer + Decision Engine
  - Semana 5-6: Frontend + Testes + Refinamento
- **Fase 2:** 8-12 semanas adicionais

**Recursos:**
- 1 Desenvolvedor Full-stack (Python/React ou Node/React)
- 1 Business Analyst (part-time, validação de métricas)
- Acesso a analistas de crédito para testes de usabilidade (2-3 pessoas)

**Técnicas:**
- API CNPJ gratuita tem rate limits desconhecidos → Pode requerer throttling
- e-MEC não tem API oficial → Scraping pode quebrar se site mudar
- LLM API calls adicionam latência (1-3s) → Pode impactar tempo total

### Premissas-Chave

- API CNPJ pública continuará gratuita e disponível
- e-MEC manterá estrutura HTML estável por pelo menos 6 meses
- 8 métricas propostas são suficientes para decisões preliminares (não substituem due diligence completa)
- Analistas aceitarão recomendações do sistema (não haverá resistência cultural)
- IES privadas representam > 90% do volume de análises (premissa do escopo)
- CNPJ da matriz é suficiente para análise preliminar (filiais analisadas separadamente se necessário)
- Volume de 100 análises/dia crescerá ~20% ao mês nos próximos 12 meses

---

## Riscos e Questões Abertas

### Principais Riscos

- **Dependência de APIs Externas:** API CNPJ ou e-MEC podem sair do ar, mudar estrutura ou começar a cobrar. **Mitigação:** Implementar cache robusto + fallback para análise parcial sem e-MEC.

- **Acurácia do Sistema:** Métricas podem não capturar todos os fatores de risco relevantes, gerando falsos positivos/negativos. **Mitigação:** Fase de validação rigorosa com 100+ CNPJs reais + ajuste iterativo de pesos com feedback de analistas.

- **Scraping do e-MEC:** Site pode implementar CAPTCHA ou mudar estrutura HTML, quebrando scraper. **Mitigação:** Monitoramento diário + scraper robusto com múltiplas estratégias de parsing.

- **Latência de LLM:** Chamadas para GPT-4 podem adicionar 2-5s de latência, frustrando usuários. **Mitigação:** Usar modelos menores (GPT-4-mini) + cache de justificativas similares + mostrar loading state claro.

- **Adoção pelos Analistas:** Usuários podem não confiar no sistema ou preferir processo manual. **Mitigação:** Envolver analistas desde o design, mostrar justificativas transparentes, começar com "modo assistente" (sugestão, não decisão final).

- **Qualidade de Dados da API CNPJ:** Dados podem estar desatualizados ou incompletos. **Mitigação:** Validação cruzada com múltiplas fontes na Fase 2 + flag de "última atualização" no output.

### Questões Abertas

1. **Rate Limits da API CNPJ:** Qual o limite de requisições/minuto? Precisa de API key? → **Ação:** Testar empiricamente ou contatar suporte.

2. **Critério de Capital Social:** As faixas propostas (R$ 50k, 100k, 500k) refletem a realidade das IES que a Principia atende? → **Ação:** Validar com amostra de 50 CNPJs históricos.

3. **CNAEs Secundários:** IES com CNAEs não-educacionais secundários (ex: "Restaurante") devem ser penalizadas? Ou é normal? → **Ação:** Consultar analistas sobre padrões observados.

4. **e-MEC para Cursos Livres:** Cursos livres não precisam de credenciamento MEC. Como diferenciar? → **Ação:** Adicionar lógica condicional baseada no CNAE (ex: CNAE 8593 = idiomas = não requer MEC).

5. **Override Manual:** Se analista discordar do sistema, qual o fluxo? Há aprovação de supervisor? → **Ação:** Definir workflow com equipe de operações.

6. **Atualização de Dados:** Com que frequência re-analisar IES já avaliadas? → **Ação:** Definir política de refresh (ex: trimestral para aprovadas, mensal para "atenção").

7. **Threshold de Score:** A classificação 85/70/50 faz sentido ou deveria ser ajustada? → **Ação:** Calibrar com dados históricos de aprovação/inadimplência (se disponíveis).

### Áreas Necessitando Pesquisa Adicional

- **Benchmarking de Capital Social:** Pesquisar capital social típico de IES por porte e tipo (universidade vs faculdade vs curso livre)
- **Padrões de Fraude em IES:** Entender red flags comuns em casos de fraude no setor educacional
- **Jurisprudência de Recuperação Judicial:** IES em recuperação judicial têm taxa de inadimplência maior? Dados de mercado?
- **Alternativas ao e-MEC:** Existem outras fontes governamentais para validar IES? (INEP, Cadastro e-MEC XML, etc.)
- **Viabilidade de Machine Learning:** A Principia tem dados históricos suficientes (CNPJs analisados + outcome de inadimplência) para treinar modelo preditivo?

---

## Apêndices

### A. Resumo da Pesquisa

**API CNPJ Pública (open.cnpja.com):**
- **Disponibilidade:** Gratuita, sem necessidade de cadastro
- **Cobertura:** Todos os CNPJs ativos da Receita Federal do Brasil
- **Dados Fornecidos:** Status cadastral, razão social, nome fantasia, data de abertura, capital social, CNAEs, endereço, telefone, email, sócios, natureza jurídica, porte, situação especial
- **Atualização:** Sincronizada com Receita Federal (frequência não especificada na doc)
- **Rate Limits:** Não documentados oficialmente (testar em uso real)

**e-MEC (Ministério da Educação):**
- **Portal:** http://emec.mec.gov.br/
- **Cobertura:** Todas as IES credenciadas para educação superior (graduação e pós-graduação)
- **Dados:** Status de credenciamento, cursos autorizados, conceito institucional (CI), índice geral de cursos (IGC)
- **API:** Não oficial, mas portal tem busca por CNPJ
- **Scraping:** Viável com Playwright/BeautifulSoup

**Métricas de Risco em Credit Scoring:**
- Literatura acadêmica sugere que tempo de operação, capital social e regularidade cadastral são preditores fortes de inadimplência em PMEs
- Setor educacional tem particularidade: ciclos longos (alunos matriculados por 2-4 anos) e receita baseada em mensalidades

### B. Input de Stakeholders

**Analistas de Crédito - Principia:**
- "30 minutos é muito tempo só para consultar dados básicos da Receita"
- "Cada analista tem seu próprio jeito de avaliar, precisa de padronização"
- "Seria útil ter uma justificativa clara para mostrar para o cliente quando reprovamos"
- "Já tivemos casos de IES que pareciam boas no papel mas tinham problemas no MEC"

**Gestor de Operações:**
- "Volume de solicitações cresceu 40% no último trimestre, equipe não está dando conta"
- "Precisamos de decisões rápidas para não perder negócios para concorrentes"
- "Qualquer automação que reduza tempo sem perder qualidade é bem-vinda"

### C. Referências

- API CNPJ Documentação: https://open.cnpja.com/
- Portal e-MEC: http://emec.mec.gov.br/
- CNAE 2.0 - Seção 85 (Educação): https://concla.ibge.gov.br/classificacoes/por-tema/atividades-economicas/cnae-2-0
- LangGraph (Multi-Agent Orchestration): https://langchain-ai.github.io/langgraph/
- FastAPI: https://fastapi.tiangolo.com/
- Playwright (Web Scraping): https://playwright.dev/

---

## Próximos Passos

### Ações Imediatas

1. **Validar API CNPJ:** Realizar 10 consultas de teste em CNPJs reais de IES para confirmar estrutura de dados e performance (responsável: Dev, prazo: 1 dia)

2. **Validar Faixas de Capital Social:** Coletar amostra de 50 CNPJs de IES atendidas pela Principia e analisar distribuição de capital social para calibrar thresholds (responsável: Analyst, prazo: 2 dias)

3. **Testar Scraping e-MEC:** Desenvolver POC de scraper para verificar viabilidade técnica e estabilidade do site (responsável: Dev, prazo: 2 dias)

4. **Refinar Lista de CNAEs:** Revisar com analistas se a lista de CNAEs educacionais (Seção 85) está completa e se há CNAEs secundários que devem ser red flags (responsável: Analyst + Analistas, prazo: 1 dia)

5. **Definir Arquitetura Técnica Detalhada:** Criar documento técnico com stack final, diagramas de arquitetura, schemas de dados, e plano de implementação (responsável: Dev + Tech Lead, prazo: 3 dias)

6. **Kickoff de Desenvolvimento:** Agendar reunião com equipe para alinhar escopo, cronograma, e iniciar sprint de desenvolvimento do MVP (responsável: PM, prazo: 1 semana)

---

## Handoff para PM

Este Project Brief fornece o contexto completo para o **Sistema de Análise Automatizada de CNPJ para IES - Principia**.

**Próximos Passos para o PM:**

1. **Revisar este brief** com stakeholders (Gestor de Operações, Tech Lead, Analistas) para validação final
2. **Criar PRD detalhado** expandindo seções técnicas, definindo user stories, acceptance criteria e priorização de features
3. **Estabelecer roadmap** com milestones claros para MVP e Fase 2
4. **Coordenar execução das "Ações Imediatas"** listadas acima antes do kickoff
5. **Definir métricas de acompanhamento** para validar sucesso do MVP pós-lançamento

**Ponto de Atenção:**
- As 8 métricas de risco propostas ainda precisam de **validação empírica** com dados reais de IES da Principia
- Considerar fase de **piloto controlado** (20-30 análises) antes de rollout completo para toda equipe

Para dúvidas ou necessidade de refinamento, contatar Mary (Business Analyst) ou consultar este documento.

---

**Documento criado por Mary | Business Analyst | BMAD Core**
