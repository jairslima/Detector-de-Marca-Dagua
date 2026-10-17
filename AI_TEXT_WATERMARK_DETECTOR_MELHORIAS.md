# AI Text Watermark Detector
## Análise do roadmap e sugestões de melhoria

**Documento de referência analisado:** `AI_TEXT_WATERMARK_DETECTOR_ROADMAP.md`
**Data da análise:** 2026-08-13
**Objetivo deste arquivo:** complementar o roadmap original com pontos que ele ainda não cobre, sem alterar o que já está escrito lá.

---

## 1. O que o roadmap já resolve bem

Antes das sugestões, vale registrar o que já está sólido, porque isso define o padrão de qualidade que as melhorias abaixo devem manter:

- separação clara entre evidência técnica e heurística de estilo (seção 2);
- arquitetura em plugins por fornecedor, que permite crescer sem reescrever o núcleo (seções 11, 12, 63);
- postura ética explícita sobre o módulo de remoção, desabilitado por padrão e só ativável com autorização documentada (seções 1, 37, 38);
- rotina mensal de monitoramento de fontes oficiais, com checklist por fornecedor (seções 39 a 47);
- cuidado com a política de confiança, evitando traduzir score em "porcentagem de certeza de autoria" (seção 27);
- segurança de chaves de watermark bem descrita (seção 35).

As lacunas abaixo não contradizem nada disso. Elas cobrem áreas que o roadmap ainda não tocou.

---

## 2. Segurança da própria API, não das chaves de watermark

O roadmap protege bem as chaves de watermark, mas não trata a segurança do serviço que a equipe vai expor ao público. Isso é uma lacuna distinta.

Faltam, hoje:

- autenticação de quem chama `/v1/verify/text` e `/v1/verify/file`;
- limite de taxa (rate limiting), essencial já que a inferência com Transformers/PyTorch é cara em CPU e ainda mais em GPU compartilhada;
- limite de tamanho de entrada, para impedir que alguém envie um PDF de 3.000 páginas e derrube o serviço;
- timeout e fila de processamento para pedidos que envolvem modelo local;
- proteção básica contra abuso automatizado (bots batendo na API para descobrir configurações de watermark por tentativa e erro).

Sugestão de contrato mínimo a adicionar na seção de API:

```python
class VerifyTextRequest(BaseModel):
    text: str = Field(max_length=50_000)
    detectors: list[str] = ["all"]

class RateLimitPolicy:
    anonymous_requests_per_hour: int = 20
    authenticated_requests_per_hour: int = 200
    max_concurrent_inference_jobs: int = 4
```

Isso deveria entrar antes da Semana 1 do cronograma original, porque muda a estrutura da camada `api/`.

---

## 3. Conformidade legal, com foco no Brasil

O roadmap monitora fontes da União Europeia com bastante disciplina, mas não menciona o Brasil em nenhum momento, apesar de o projeto provavelmente rodar com equipe, dados e usuários brasileiros.

Pontos a acrescentar:

- **LGPD (Lei 13.709/2018):** o texto colado por um usuário pode conter dados pessoais de terceiros. O projeto precisa decidir explicitamente se atua como controlador ou operador desses dados, e documentar base legal para o processamento, não só o princípio técnico "local-first" já descrito na seção 34.
- **ANPD** como autoridade a acompanhar, do mesmo jeito que o roadmap já acompanha o AI Act Service Desk europeu.
- **Termos de uso e política de privacidade públicos** do próprio produto, indo além dos princípios internos de privacidade já descritos. O usuário final precisa ver isso antes de colar um texto.
- **Licenciamento dos modelos usados no laboratório.** O Gemma, usado como exemplo na seção 15, tem termos de uso próprios (Gemma Terms of Use) com restrições específicas. Isso precisa ser revisado antes de qualquer uso comercial, não só técnico.
- **Cláusula de limitação de responsabilidade em cada relatório gerado.** Como o projeto pode ser usado por editoras, universidades e tribunais, como já foi cogitado em conversas anteriores sobre o produto, um resultado "detected" ou "not detected" pode acabar sendo usado como prova em processo disciplinar ou judicial. O relatório deveria trazer, sempre, um aviso padrão:

```text
Este resultado indica evidência técnica de processamento por um
sistema de IA específico e configurado. Não constitui prova de
autoria, não deve ser a única base para decisão disciplinar,
acadêmica ou judicial, e está sujeito às limitações descritas
na documentação do detector utilizado.
```

---

## 4. Observabilidade e operação

O roadmap descreve muito bem o que medir sobre os detectores (seção 29), mas não descreve o que medir sobre o próprio serviço em produção.

Faltam:

- logging estruturado do serviço, sem registrar o conteúdo do texto analisado, respeitando o modo confidencial já previsto;
- métricas operacionais (latência por detector, taxa de erro, uso de GPU/CPU, fila de espera);
- rastreamento de erros (algo como Sentry) para falhas de inferência, download de modelo ou timeout;
- health check indo além de `routes_health.py`, cobrindo se o modelo está carregado na memória e pronto para inferência, não só se o servidor HTTP responde;
- um runbook curto de incidente: o que fazer quando o detector SynthID começa a divergir do esperado após uma atualização do Transformers, cenário que a própria seção 10 já reconhece como risco.

---

## 5. Resiliência a falhas externas

A arquitetura de adapters (seção 11) prevê múltiplos fornecedores, mas não define o que acontece quando uma chamada externa falha, algo que vai importar assim que Anthropic ou OpenAI publicarem APIs de verificação.

Sugestão de padrão a adotar por adapter:

```python
class ProviderAdapter(ABC):
    timeout_seconds: int = 10
    max_retries: int = 2

    def detect_with_fallback(self, text: str) -> DetectionResult:
        try:
            return self._call_provider(text)
        except ProviderTimeout:
            return DetectionResult(status="error", details={"reason": "timeout"})
        except ProviderUnavailable:
            return DetectionResult(status="unsupported", details={"reason": "provider_down"})
```

Isso evita que a falha de um fornecedor derrube o relatório inteiro, algo que a estrutura de "evidence engine" (seção 26) já meio que assume, mas nunca declara explicitamente.

---

## 6. Custo e infraestrutura de inferência

O roadmap assume PyTorch e Transformers rodando localmente (seção 9), mas não discute o custo real disso. Gemma-2-2b e modelos parecidos rodam de forma aceitável em GPU, e de forma bem mais lenta em CPU.

Vale acrescentar uma decisão explícita de fase:

- **Fase de laboratório e MVP:** considerar inferência hospedada (Hugging Face Inference Endpoints, por exemplo) para não exigir investimento em GPU antes de validar a ideia.
- **Fase de produção com volume:** avaliar self-hosting com quantização (bitsandbytes, GGUF) para reduzir custo por requisição.
- Documentar, desde já, uma estimativa de custo por verificação, algo que hoje não existe em nenhuma seção do roadmap, apesar de ser decisivo para o modelo de negócio mencionado na seção 62.

---

## 7. Cobertura multilíngue além de português e inglês

A seção 28 já prevê corpus em pt-BR e inglês, com outros idiomas depois. Mas a seção 29, de métricas, não trata explicitamente um ponto que o próprio Google documenta: a eficácia do watermark varia com o idioma e com a granularidade do tokenizer.

Sugestão de adicionar como dimensão de métrica, não só como item de corpus:

```text
Detector: synthid-local-A
Idioma: pt-BR
Tokenizer granularity: subword
FPR por idioma:
FNR por idioma:
Efeito de idiomas aglutinantes ou com tokenização mais densa:
```

Isso importa porque um texto em português pode ter uma taxa de detecção diferente de um texto equivalente em inglês, mesmo usando o mesmo detector e a mesma configuração.

---

## 8. Modelo de acesso e contas de usuário

A seção 33 define tabelas para `detector_versions` e `verification_runs`, mas não existe nenhuma tabela de usuário, plano ou cota. Se o produto for além de ferramenta interna, isso precisa entrar no desenho do banco desde o início, e não depois, para evitar migração dolorosa.

Sugestão mínima:

```text
Tabela `accounts`:
id
tier (anonymous, registered, institutional)
monthly_quota
created_at

Tabela `api_keys`:
id
account_id
key_hash
created_at
revoked_at
```

---

## 9. Versionamento do contrato de API

O JSON de resposta já tem `schema_version` (seção 13), o que é ótimo, mas o roadmap não define uma política de quanto tempo cada versão do schema é suportada, nem como avisar quem consome a API sobre uma mudança que quebra compatibilidade. Vale tratar isso separado do `CHANGELOG.md` do código, porque um é sobre o produto e outro é sobre o contrato que terceiros dependem.

---

## 10. Governança do repositório

A estrutura de pastas (seção 8) não inclui `LICENSE` nem `CONTRIBUTING.md`. Como a "regra de ouro" do projeto (seção 63) já pressupõe que novos adapters vão ser adicionados continuamente, vale decidir cedo:

- o repositório será aberto ou proprietário;
- se aberto, sob qual licença, considerando que algumas dependências (modelos do Hugging Face, por exemplo) têm termos próprios que podem restringir redistribuição;
- se vai aceitar contribuição externa de adapters de novos fornecedores, e sob qual processo de revisão, dado o cuidado ético que o projeto já demonstra em relação a evasão de detectores.

---

## 11. Acessibilidade da interface web

A seção 31 descreve a tela inicial do MVP, mas não menciona acessibilidade. Como o público alvo já cogitado em conversas anteriores inclui universidades e instituições públicas, vale seguir diretrizes básicas de acessibilidade digital desde o MVP, o que custa pouco a mais nessa fase e fica caro para corrigir depois.

---

## 12. Prioridade sugerida, antes mesmo da Semana 1 do cronograma original

1. Decidir o modelo de licenciamento do repositório e revisar os termos de uso do Gemma antes de subir qualquer código de laboratório.
2. Definir autenticação mínima e rate limiting da API antes de expor qualquer endpoint publicamente, mesmo em MVP.
3. Redigir o texto padrão de aviso legal do relatório, e revisar com apoio jurídico antes do primeiro lançamento público.
4. Mapear explicitamente como o projeto trata dados pessoais de terceiros contidos nos textos analisados, à luz da LGPD, no desenho do banco de dados, e não como ajuste posterior.

---

## 13. Fechamento

Nenhum ponto acima muda a arquitetura central já definida no roadmap. São, em sua maioria, camadas que envolvem o núcleo já bem desenhado: segurança de borda, conformidade legal local, operação, custo e governança. A sugestão prática é anexar estes pontos como novas seções numeradas no documento original, por exemplo `# 66. Conformidade e Responsabilidade Legal` e `# 67. Operação, Observabilidade e Custos`, mantendo a numeração sequencial já usada nas 65 seções existentes.
