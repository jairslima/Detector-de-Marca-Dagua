# AI Text Watermark Detector
## Complemento de engenharia ao roadmap principal

**Versão:** 2026-08-13  
**Documento base:** `AI_TEXT_WATERMARK_DETECTOR_ROADMAP.md`  
**Documento de melhorias analisado:** `AI_TEXT_WATERMARK_DETECTOR_MELHORIAS.md`  
**Status:** complemento pronto para incorporação ao roadmap principal  
**Escopo:** seções 66 a 81

---

# 66. Segurança e autenticação da API

O roadmap original protege adequadamente as chaves de watermark, mas o serviço público também precisa ser protegido como uma API exposta à Internet.

## 66.1 Requisitos mínimos

Implementar desde o MVP:

- autenticação para usuários registrados;
- API keys para integrações;
- rate limiting;
- limite de tamanho de entrada;
- limite de número de páginas;
- limite de número de tokens;
- timeout;
- limite de concorrência;
- fila de jobs quando necessário;
- proteção contra abuso automatizado;
- bloqueio temporário de clientes abusivos;
- logging de segurança sem registrar o conteúdo analisado.

Exemplo:

```python
from pydantic import BaseModel, Field

class VerifyTextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=50_000)
    detectors: list[str] = ["all"]
```

Política inicial sugerida:

```text
anonymous_requests_per_hour: 20
registered_requests_per_hour: 200
institutional_requests_per_hour: configurable
max_concurrent_jobs_per_account: 4
max_text_characters: 50_000
max_file_size_mb: 25
```

Esses valores são apenas defaults de desenvolvimento.

Devem ser calibrados em produção.

## 66.2 Proteção contra consultas adaptativas

O detector pode funcionar como um oráculo contra o próprio watermark.

Um atacante pode:

1. enviar um texto;
2. alterar uma palavra;
3. reenviar;
4. observar mudança no score;
5. repetir milhares de vezes;
6. tentar aprender características da marca.

Portanto:

- não expor scores internos com precisão maior que a necessária;
- aplicar rate limiting por usuário, IP, chave e documento;
- detectar grande volume de variações quase idênticas;
- limitar consultas correlacionadas;
- separar endpoints internos de calibração dos endpoints públicos;
- nunca expor configuração secreta do watermark;
- nunca retornar chaves;
- nunca retornar parâmetros que facilitem reconstrução da marca.

---

# 67. LGPD e governança de dados

O projeto deve tratar LGPD como requisito de arquitetura e não como documento jurídico criado apenas no lançamento.

## 67.1 Não "escolher" controlador ou operador

O papel depende da operação concreta.

Criar uma matriz por fluxo:

```text
Operação                         Papel a avaliar
------------------------------------------------------------
Cadastro de usuário              Controlador
Faturamento                      Controlador
Logs de segurança                Controlador
Telemetria                       Controlador
Texto enviado por cliente B2C    Avaliar finalidade e meios
Texto enviado por instituição    Avaliar contrato
API externa de verificação       Avaliar operador/suboperador
Suporte técnico                  Avaliar acesso a conteúdo
```

A decisão final deve ser documentada por operação.

## 67.2 Minimização

Princípio padrão:

```text
não armazenar o texto integral
```

Sempre que possível registrar apenas:

```text
input_hash
text_length
token_count
language
detector_version
result
timestamp
```

## 67.3 Retenção

Criar políticas explícitas:

```text
raw_text_retention = 0 por padrão
temporary_processing_buffer = somente durante a execução
verification_metadata_retention = configurável
audit_evidence_retention = conforme contrato
```

## 67.4 Dados pessoais de terceiros

O usuário pode enviar:

- e-mails;
- contratos;
- petições;
- relatórios médicos;
- atas;
- documentos acadêmicos;
- textos com dados de terceiros.

Portanto a interface deve informar antes do envio:

```text
Evite enviar dados pessoais desnecessários.
Use o modo confidencial quando possível.
```

## 67.5 RIPD

Avaliar Relatório de Impacto à Proteção de Dados Pessoais quando o processamento puder gerar alto risco.

Checklist:

```text
[ ] finalidade documentada
[ ] categorias de dados
[ ] titulares afetados
[ ] compartilhamentos externos
[ ] retenção
[ ] controles técnicos
[ ] riscos
[ ] medidas mitigadoras
[ ] necessidade de RIPD
```

## 67.6 Fontes brasileiras

Monitorar:

```text
https://www.gov.br/anpd/
https://www.camara.leg.br/
https://www25.senado.leg.br/
```

---

# 68. Threat Model específico de watermark

Criar:

```text
THREAT_MODEL.md
```

O documento deve ser revisado a cada nova classe de detector.

## 68.1 Ativos protegidos

- chaves de watermark;
- configurações;
- thresholds;
- datasets privados;
- modelos detectores;
- endpoints internos;
- credenciais de provedores;
- API keys de clientes;
- relatórios;
- hashes;
- trilhas de auditoria.

## 68.2 Atores

```text
usuário legítimo
pesquisador autorizado
cliente institucional
bot automatizado
atacante externo
insider
provedor externo comprometido
cliente tentando inferir configuração
```

## 68.3 Principais ameaças

- extração de chave;
- inferência de threshold;
- query oracle;
- brute force de variações;
- replay;
- enumeração de detectores;
- extração de modelos;
- abuso de API;
- vazamento de texto confidencial;
- manipulação de relatório;
- falsificação de evidência;
- supply chain attack;
- comprometimento de tokenizer;
- comprometimento de dependência Python.

## 68.4 Regra

O endpoint público deve expor apenas a informação necessária para o usuário tomar decisão.

Evitar respostas como:

```json
{
  "raw_z_score": 4.78391291,
  "secret_profile": "profile-prod-7",
  "ngram_len": 5,
  "key_count": 9
}
```

Preferir:

```json
{
  "status": "detected",
  "confidence_band": "high",
  "scope": "compatible_watermark_detected"
}
```

---

# 69. Segurança de arquivos e URLs

O suporte a DOCX, PDF e URL amplia muito a superfície de ataque.

## 69.1 Upload de arquivos

Validar:

- MIME type;
- magic bytes;
- extensão;
- tamanho;
- número de páginas;
- estrutura do arquivo;
- descompressão;
- tempo de parsing.

Nunca confiar apenas na extensão.

## 69.2 Sandboxing

Processar arquivos em ambiente isolado:

```text
upload
  |
scanner
  |
sandbox parser
  |
text extraction
  |
normalization
  |
detector
```

O processo de parsing deve:

- rodar sem privilégios;
- não acessar secrets;
- não acessar banco principal;
- ter filesystem temporário;
- ter timeout;
- ter limite de RAM;
- ter limite de CPU.

## 69.3 DOCX

Desabilitar qualquer execução de macro.

Não processar objetos externos.

Não abrir links incorporados automaticamente.

## 69.4 PDF

Tratar PDFs como conteúdo não confiável.

Aplicar:

- limite de páginas;
- limite de objetos;
- limite de imagens;
- limite de tempo;
- parser isolado;
- OCR em worker separado.

## 69.5 ZIP bombs

DOCX é um contêiner ZIP.

Implementar:

```text
max_uncompressed_size
max_compression_ratio
max_file_count
```

## 69.6 URLs e SSRF

Se `/verify/url` aceitar URLs fornecidas pelo usuário:

bloquear:

```text
localhost
127.0.0.0/8
::1
RFC1918
link-local
cloud metadata endpoints
file://
ftp://
gopher://
data:
```

Permitir inicialmente apenas:

```text
http
https
```

Revalidar o destino após redirects.

Resolver DNS e validar o IP efetivo antes da conexão.

---

# 70. Cadeia de custódia e evidência

Se o produto for usado por instituições, cada análise precisa ser reproduzível e auditável.

## 70.1 Hashes mínimos

Registrar:

```text
SHA-256 do arquivo original
SHA-256 do texto extraído
SHA-256 do texto normalizado
```

## 70.2 Metadados mínimos da análise

```text
request_id
input_hash
file_hash
extracted_text_hash
normalized_text_hash
detector_id
detector_version
tokenizer
tokenizer_version
watermark_profile_id
config_hash
threshold_version
normalization_profile
segment_size
language
token_count
timestamp
code_commit
```

## 70.3 Relatório assinável

Futuramente permitir:

```text
report.json
report.pdf
report.sig
```

A assinatura deve permitir verificar que o relatório não foi alterado após sua emissão.

## 70.4 Imutabilidade opcional

Para uso institucional:

- append-only audit log;
- WORM storage quando necessário;
- registro de hash externo;
- assinatura institucional.

## 70.5 Regra probatória

O relatório deve distinguir:

```text
conteúdo analisado
evidência encontrada
interpretação técnica
limitações
```

Nunca declarar autoria automaticamente.

---

# 71. Validação C2PA e Content Credentials

O suporte C2PA não deve se limitar à leitura de metadados.

## 71.1 Pipeline

```text
arquivo
  |
manifest encontrado?
  |
validar estrutura
  |
validar assinatura
  |
validar cadeia
  |
validar certificado
  |
validar trust list
  |
validar revogação
  |
extrair assertions
  |
relatório
```

## 71.2 Estados

```text
valid
invalid
untrusted
revoked
expired
missing
unsupported
error
```

## 71.3 Trust List

A Trust List deve ser atualizável.

Registrar:

```text
trust_list_version
trust_list_updated_at
validator_version
```

## 71.4 Não confundir

```text
C2PA validado
```

não significa automaticamente:

```text
texto gerado por IA
```

Ele demonstra proveniência declarada e assinada conforme o manifesto encontrado.

---

# 72. Observabilidade e resposta a incidentes

Além de medir precisão do detector, medir a saúde do serviço.

## 72.1 Métricas

```text
requests_total
requests_per_detector
latency_p50
latency_p95
latency_p99
error_rate
provider_timeout_rate
rate_limit_rate
queue_depth
cpu_usage
ram_usage
gpu_usage
model_load_time
tokenizer_latency
file_parse_latency
```

## 72.2 Logging

Logs estruturados em JSON.

Nunca logar texto integral por padrão.

Exemplo:

```json
{
  "request_id": "uuid",
  "detector": "synthid-local",
  "status": "detected",
  "latency_ms": 83,
  "input_chars": 18342
}
```

## 72.3 Health checks

Separar:

```text
/liveness
/readiness
```

`liveness`:

servidor está vivo?

`readiness`:

- tokenizer carregado?
- detector carregado?
- banco acessível?
- fila funcionando?
- dependências essenciais disponíveis?

## 72.4 Runbook

Criar:

```text
RUNBOOK.md
```

Cenários:

- atualização do Transformers muda resultado;
- tokenizer muda;
- detector deixa de carregar;
- provedor externo retorna erro;
- aumento de falso positivo;
- fila congestionada;
- vazamento de segredo;
- incidente de privacidade;
- regressão em C2PA.

---

# 73. Infraestrutura: separar geração de detecção

A arquitetura deve separar radicalmente:

```text
GERAÇÃO DE WATERMARK
```

de:

```text
DETECÇÃO DE WATERMARK
```

## 73.1 Laboratório de geração

Pode exigir:

- LLM;
- PyTorch;
- GPU;
- quantização;
- memória significativa.

Usado para:

- gerar corpus;
- calibrar detector;
- pesquisar robustez;
- validar integrações.

## 73.2 Produção de detecção

A verificação de SynthID pode ser muito mais leve que a geração.

Fluxo:

```text
texto
  |
tokenizer
  |
detector
  |
score
  |
policy
```

O serviço de produção não deve carregar o modelo causal completo sem necessidade.

## 73.3 Decisão de infraestrutura

Criar benchmark separado:

```text
generation_benchmark
detection_benchmark
```

Métricas:

```text
latency
RAM
CPU
GPU
throughput
cost_per_1000_checks
```

## 73.4 Princípio

Não dimensionar a infraestrutura de produção com base no custo de geração de corpus.

---

# 74. Governança de thresholds e calibração

Threshold não é constante solta no código.

É artefato versionado.

Exemplo:

```yaml
detector: synthid-local-a
detector_version: 1.3
language: pt-BR
token_range: 500-999
tokenizer: google/gemma-2-2b
threshold: 0.85
calibration_corpus: corpus-2026-09
target_fpr: 0.001
approved_at: 2026-09-15
```

## 74.1 Threshold Registry

Criar:

```text
app/calibration/
  threshold_registry.py
  profiles/
```

## 74.2 Por dimensão

Calibrar por:

- detector;
- versão;
- idioma;
- tokenizer;
- comprimento;
- domínio textual;
- normalização.

## 74.3 Mudança de threshold

Toda mudança exige:

```text
[ ] novo benchmark
[ ] comparação com versão anterior
[ ] relatório de FPR
[ ] relatório de FNR
[ ] aprovação
[ ] changelog
[ ] nova versão
```

---

# 75. Licenças de modelos e dependências

Criar:

```text
MODEL_LICENSES.md
DEPENDENCY_LICENSES.md
```

## 75.1 Registrar por modelo

```text
model
version
provider
license
commercial_use
redistribution
attribution
restricted_uses
source_url
review_date
```

## 75.2 Gemma

Antes de uso comercial:

- revisar termos da versão específica;
- revisar política de usos proibidos;
- verificar requisitos de redistribuição;
- registrar a versão exata usada.

Não assumir que todas as gerações da família Gemma possuem os mesmos termos.

## 75.3 Dependências

Registrar também:

- Transformers;
- PyTorch;
- bibliotecas C2PA;
- parsers PDF;
- bibliotecas OCR;
- SDKs de provedores.

---

# 76. Golden Test Vectors

Cada detector precisa de um conjunto imutável de vetores de teste.

Estrutura:

```text
tests/golden/
|
|-- synthid/
|   |-- positive/
|   |-- negative/
|   `-- uncertain/
|
|-- future-anthropic/
|-- future-openai/
`-- c2pa/
```

## 76.1 Cada vetor deve registrar

```text
input_hash
expected_status
expected_score_range
detector_version
tokenizer_version
watermark_profile
language
token_count
```

## 76.2 CI

Antes de merge:

```text
run golden vectors
```

Se um caso esperado como:

```text
detected
```

passar para:

```text
uncertain
```

bloquear o deploy até revisão.

## 76.3 Dependabot/Renovate

Toda atualização de:

```text
transformers
torch
tokenizers
numpy
scipy
```

deve executar os Golden Test Vectors.

---

# 77. Resiliência e estados dos providers

Não usar `unsupported` para falha temporária.

## 77.1 Estados padronizados

```text
detected
not_detected
uncertain
unsupported
temporarily_unavailable
rate_limited
invalid_input
authentication_error
provider_error
internal_error
```

## 77.2 Significado

### unsupported

O mecanismo não consegue verificar aquele conteúdo.

### temporarily_unavailable

O mecanismo existe, mas não está disponível agora.

### rate_limited

O provedor recusou devido a limite de uso.

### provider_error

Erro do serviço externo.

## 77.3 Adapter

```python
class ProviderAdapter:
    timeout_seconds: int = 10
    max_retries: int = 2

    def detect_with_fallback(self, text: str):
        try:
            return self._call_provider(text)

        except ProviderTimeout:
            return DetectionResult(
                status="temporarily_unavailable",
                details={"reason": "timeout"},
            )

        except ProviderRateLimited:
            return DetectionResult(
                status="rate_limited",
                details={"reason": "provider_rate_limit"},
            )

        except ProviderUnavailable:
            return DetectionResult(
                status="temporarily_unavailable",
                details={"reason": "provider_unavailable"},
            )
```

## 77.4 Circuit breaker

Adicionar futuramente:

```text
closed
open
half_open
```

para evitar bombardear um provedor fora do ar.

---

# 78. Contas, quotas e API keys

Se o sistema tiver uso público, o modelo de identidade deve entrar cedo.

## 78.1 Tabelas

```text
accounts
--------
id
email
tier
monthly_quota
status
created_at
```

```text
api_keys
--------
id
account_id
key_hash
prefix
created_at
last_used_at
revoked_at
```

```text
usage
-----
account_id
month
verification_count
file_count
provider_api_calls
```

## 78.2 Nunca salvar API key em texto puro

Guardar:

```text
prefix
hash
```

## 78.3 Tiers

Exemplo:

```text
anonymous
registered
research
institutional
internal
```

Não implementar monetização no núcleo.

Separar:

```text
capability
quota
billing
```

---

# 79. Acessibilidade

A interface deve nascer acessível.

Objetivo mínimo:

```text
WCAG 2.2 AA
```

## 79.1 Requisitos

- navegação por teclado;
- labels associados;
- foco visível;
- contraste adequado;
- leitor de tela;
- mensagens de erro acessíveis;
- status não indicado apenas por cor;
- tabelas semanticamente corretas;
- upload acessível;
- relatório HTML acessível.

## 79.2 Resultados

Evitar:

```text
verde = humano
vermelho = IA
```

Preferir:

```text
Status: marca compatível detectada
Confiança: alta
Evidência: watermark estatístico
```

---

# 80. Monitor jurídico e regulatório brasileiro

Adicionar uma seção brasileira ao review mensal.

## 80.1 Fontes

Monitorar:

```text
ANPD
Câmara dos Deputados
Senado Federal
Diário Oficial da União
MJSP quando aplicável
CGI.br quando relevante
```

## 80.2 Termos de busca

```text
inteligência artificial
conteúdo sintético
marca d'água
proveniência
watermark
rotulagem
deepfake
transparência algorítmica
detecção de IA
dados pessoais
```

## 80.3 Monthly Review

Adicionar:

```markdown
## Brasil

### ANPD
Changes:
Impact:

### Câmara
Changes:
Impact:

### Senado
Changes:
Impact:

### Regulation
Implementation required:
```

## 80.4 Regra

Não codificar obrigação regulatória apenas com base em notícia.

Sempre localizar:

- lei;
- regulamento;
- resolução;
- decisão;
- documento oficial.

---

# 81. Política de versionamento e compatibilidade

O produto precisa versionar:

```text
software
API
schema
detector
threshold
corpus
normalization profile
provider adapter
```

## 81.1 API

Usar:

```text
/v1/
```

Mudanças incompatíveis:

```text
/v2/
```

## 81.2 Schema

Resposta:

```json
{
  "schema_version": "1.0"
}
```

## 81.3 Janela de suporte

Definir posteriormente:

```text
current
supported
deprecated
end_of_support
```

## 81.4 Headers opcionais

```text
X-Detector-Version
X-Schema-Version
X-Request-ID
```

## 81.5 Deprecation

Antes de remover campo:

1. marcar deprecated;
2. documentar;
3. avisar clientes;
4. manter período de compatibilidade;
5. remover apenas em versão major.

---

# 82. Aviso técnico padrão dos relatórios

Adicionar este aviso em todos os relatórios não criptográficos:

> Este resultado indica a presença, ausência ou incerteza de uma marca técnica compatível com o detector e a configuração identificados no relatório. A detecção da marca não constitui, isoladamente, prova de autoria humana ou artificial, identidade do autor, fraude ou irregularidade. O resultado está sujeito às limitações técnicas, estatísticas e operacionais do detector utilizado.

Para prova criptográfica ou provenance oficial, usar aviso específico.

Nunca retornar:

```text
"IA escreveu este texto"
```

quando a evidência disponível comprova apenas:

```text
"marca compatível encontrada"
```

---

# 83. Política de remoção autorizada

O objetivo de longo prazo do projeto inclui remoção de marcações, mas apenas em fluxos autorizados.

## 83.1 Estados

```text
unsupported
authorized_method_available
authorization_required
provider_controlled
research_only
```

## 83.2 Remoção permitida

Pode ser implementada quando:

- o fornecedor oferece API oficial;
- o fornecedor oferece exportação sem marca;
- o conteúdo foi marcado pelo próprio laboratório;
- o usuário controla a chave;
- existe método oficial de revogação;
- existe autorização contratual explícita.

## 83.3 Remoção não permitida

Não implementar:

```text
rewrite_until_not_detected
paraphrase_until_score_drops
translate_until_marker_breaks
token_attack
threshold_attack
oracle_attack
```

## 83.4 Pesquisa de robustez

Permitida apenas em ambiente controlado com:

- modelos próprios;
- chaves próprias;
- corpus próprio;
- documentação;
- finalidade de avaliação defensiva;
- ausência de serviço público de evasão.

---

# 84. Prioridade revisada de implementação

A sequência original deve ser ajustada.

## Fase 0

Antes do primeiro endpoint público:

```text
[ ] licença do repositório
[ ] MODEL_LICENSES.md
[ ] THREAT_MODEL.md
[ ] política LGPD
[ ] API auth design
[ ] rate limiting
[ ] upload limits
[ ] legal disclaimer
```

## Fase 1

```text
[ ] FastAPI
[ ] detector interface
[ ] registry
[ ] capability registry
[ ] text-only endpoint
[ ] local-only mode
```

## Fase 2

```text
[ ] SynthID generation lab
[ ] known-profile detector
[ ] golden vectors
[ ] benchmark
[ ] threshold registry
```

## Fase 3

```text
[ ] DOCX sandbox
[ ] PDF sandbox
[ ] URL SSRF protection
[ ] chain of custody
```

## Fase 4

```text
[ ] web UI
[ ] accounts
[ ] API keys
[ ] quotas
[ ] observability
[ ] runbook
```

## Fase 5

```text
[ ] provider adapters
[ ] C2PA validation
[ ] EU/BR monitoring
[ ] institutional reports
```

---

# 85. Checklist de release pública

Antes de qualquer versão pública:

```text
[ ] licença revisada
[ ] modelos licenciados
[ ] privacy policy
[ ] terms of use
[ ] disclaimer
[ ] LGPD review
[ ] threat model
[ ] API authentication
[ ] rate limiting
[ ] file limits
[ ] SSRF protection
[ ] golden tests
[ ] FPR/FNR publicados
[ ] threshold versionado
[ ] logs sem conteúdo
[ ] secrets protegidos
[ ] backup
[ ] incident runbook
[ ] provider failures tratados
[ ] accessibility test
[ ] chain of custody validada
```

---

# 86. Fontes oficiais para este complemento

## Google / SynthID

```text
https://ai.google.dev/responsible/docs/safeguards/synthid
https://deepmind.google/models/synthid/
https://github.com/google-deepmind/synthid-text
https://huggingface.co/docs/transformers/
```

## C2PA

```text
https://c2pa.org/
https://spec.c2pa.org/
```

## OWASP

```text
https://owasp.org/API-Security/
https://cheatsheetseries.owasp.org/
```

## Brasil

```text
https://www.gov.br/anpd/
https://www.camara.leg.br/
https://www25.senado.leg.br/
```

## União Europeia

```text
https://digital-strategy.ec.europa.eu/en/policies/code-practice-ai-generated-content
https://digital-strategy.ec.europa.eu/en/policies/guidelines-ai-transparency-obligations
https://ai-act-service-desk.ec.europa.eu/
```

---

# 87. Definition of Done revisada

Um novo detector só pode ser publicado quando:

```text
[ ] fonte oficial identificada
[ ] implementação documentada
[ ] escopo definido
[ ] tokenizer definido
[ ] versão definida
[ ] threshold versionado
[ ] corpus positivo
[ ] corpus negativo
[ ] golden vectors
[ ] FPR medido
[ ] FNR medido
[ ] idiomas testados
[ ] comprimento mínimo documentado
[ ] normalização documentada
[ ] API segura
[ ] privacy review
[ ] threat model atualizado
[ ] licença revisada
[ ] observabilidade
[ ] chain of custody
[ ] relatório validado
[ ] changelog
```

Um novo módulo de remoção autorizada só pode ser publicado quando:

```text
[ ] método oficialmente permitido
[ ] autorização verificável
[ ] escopo definido
[ ] auditoria
[ ] teste de não evasão
[ ] documentação
[ ] revisão jurídica
```

---

# 88. Estado consolidado após este complemento

```text
NÚCLEO DE DETECÇÃO
READY TO BUILD

SYNTHID COM CONFIGURAÇÃO PRÓPRIA
READY TO BUILD

GEMINI DE PRODUÇÃO
DEPENDENT ON PROVIDER ACCESS

CLAUDE
WAITING FOR PUBLIC SPEC/API

OPENAI TEXT
WAITING FOR PUBLIC TEXT VERIFICATION

MULTIPROVIDER ARCHITECTURE
READY TO BUILD

API SECURITY
REQUIRED BEFORE PUBLIC RELEASE

LGPD
REQUIRED BEFORE PUBLIC RELEASE

FILE/URL SECURITY
REQUIRED BEFORE FILE/URL RELEASE

CHAIN OF CUSTODY
RECOMMENDED FOR INSTITUTIONAL USE

C2PA TRUST VALIDATION
PLANNED

AUTHORIZED REMOVAL
ARCHITECTURE ONLY

THIRD-PARTY WATERMARK EVASION
OUT OF SCOPE
```

---

# 89. Regra final para a equipe

A cada avanço tecnológico, regulatório ou comercial, responder:

1. O que mudou?
2. A fonte é oficial?
3. A mudança afeta detecção, proveniência, remoção autorizada ou apenas heurística?
4. Existe API, SDK, chave pública, protocolo ou especificação?
5. O mecanismo é reproduzível?
6. Há corpus positivo?
7. Há corpus negativo?
8. Há risco de falso positivo?
9. Há impacto de segurança?
10. Há impacto de privacidade?
11. Há impacto jurídico?
12. Há mudança de licença?
13. Há necessidade de novo threshold?
14. Há necessidade de novo Golden Test Vector?
15. O resultado pode ser reproduzido seis meses depois?

Somente depois disso incorporar o recurso ao produto.
