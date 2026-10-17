# Matriz de Infraestrutura e Custos

## Separacao obrigatoria

Geracao de corpus e deteccao sao cargas distintas. O ambiente de producao nao deve carregar o modelo causal completo quando tokenizer e detector forem suficientes.

## Metas iniciais para o benchmark

Estas metas sao criterios de medicao. A aprovacao final depende do hardware e do teto financeiro definidos pelo responsavel do projeto.

| Carga | Perfil | RAM alvo | CPU alvo | GPU | Latencia alvo | Observacao |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Deteccao curta | ate 1.000 tokens | ate 2 GiB adicionais | ate 2 nucleos | nao obrigatoria | p95 ate 2 s | processo aquecido |
| Deteccao longa | 1.001 a 8.000 tokens | ate 4 GiB adicionais | ate 4 nucleos | nao obrigatoria | p95 ate 10 s | segmentacao permitida |
| Geracao de corpus | modelo escolhido | medir | medir | preferencial | sem SLO publico | ambiente isolado |

## Hardware local aprovado

Levantamento realizado em 13 de agosto de 2026:

| Componente | Configuracao |
| :--- | :--- |
| Sistema | Windows 11 Pro 64 bits |
| CPU | Intel Core i7-7700, 4 nucleos e 8 processadores logicos |
| RAM | 31,95 GiB |
| GPU | NVIDIA GeForce GTX 1060, 6 GiB de VRAM, compute capability 6.1 |
| Driver NVIDIA | 582.66 |
| Disco C | 258 GiB livres no levantamento |

## Perfil de execucao escolhido

1. Deteccao em CPU como caminho padrao do MVP.
2. GPU local reservada a experimentos pequenos e quantizados que caibam em 6 GiB de VRAM.
3. Geracao de corpus executada localmente quando o modelo e a configuracao couberem sem paginacao excessiva.
4. Inferencia hospedada permanece alternativa para geracao ou calibracao que exceda o hardware local.
5. O primeiro benchmark deve medir CPU e GPU separadamente.

## Limites operacionais locais

1. Reservar no minimo 8 GiB de RAM para o sistema operacional e demais processos.
2. Nao iniciar cargas que exijam mais de 24 GiB de RAM do host.
3. Nao assumir que os 6 GiB de VRAM estarao totalmente livres.
4. Manter pelo menos 50 GiB livres no disco usado para modelos, caches e corpus.
5. Interromper o benchmark se houver paginacao persistente, erro de memoria ou aquecimento anormal.

## Metricas obrigatorias

```text
latency_p50_ms
latency_p95_ms
peak_ram_mib
cpu_time_ms
gpu_memory_mib
throughput_checks_per_minute
cost_per_1000_checks
model_load_time_ms
tokenizer_latency_ms
```

## Portoes de decisao

1. Medir deteccao em CPU antes de contratar endpoint ou GPU.
2. Comparar precisao antes e depois de qualquer quantizacao.
3. Rejeitar otimizacao que altere vetores dourados fora das faixas aprovadas.
4. Registrar preco, regiao, data e moeda para custos hospedados.
5. Nao misturar custo de geracao do corpus com custo por verificacao.

## Valores pendentes

```text
LAB_HARDWARE=
MONTHLY_TEST_BUDGET_BRL=
MAX_COST_PER_1000_CHECKS_BRL=
HOSTED_INFERENCE_ALLOWED=
TARGET_CONCURRENT_REQUESTS=
```

Valores definidos:

```text
LAB_HARDWARE=local_i7_7700_32gb_gtx1060_6gb
TARGET_CONCURRENT_REQUESTS=1 durante a calibracao inicial
MONTHLY_TEST_BUDGET_BRL=0
MAX_COST_PER_1000_CHECKS_BRL=0
HOSTED_INFERENCE_ALLOWED=false durante o bootstrap
```
