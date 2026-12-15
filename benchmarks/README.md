# Medição do detector de texto da Mistral em português

Feita em 14/12/2026 com `tools/benchmark.py`, 297 casos. Modelos: ministral-14b-latest, ministral-8b-latest, temperaturas 0,7, 1,0 e 1,2. Não vale para outros modelos ou para o aplicativo Vibe.

## Textos com marca, por temperatura (texto completo)

| Caso | Textos | Marca detectada | Sem veredito | Taxa |
|---|---|---|---|---|
| Temperatura 0.7 | 12 | 5 | 0 | 42% |
| Temperatura 1.0 | 12 | 10 | 0 | 83% |
| Temperatura 1.2 | 12 | 12 | 0 | 100% |

## Textos com marca, por modelo (texto completo)

| Caso | Textos | Marca detectada | Sem veredito | Taxa |
|---|---|---|---|---|
| ministral-14b-latest | 18 | 12 | 0 | 67% |
| ministral-8b-latest | 18 | 15 | 0 | 83% |

## Textos com marca, depois de cada alteração

| Caso | Textos | Marca detectada | Sem veredito | Taxa |
|---|---|---|---|---|
| Texto completo (cerca de 800 palavras) | 36 | 27 | 0 | 75% |
| Só as 400 primeiras palavras | 36 | 9 | 0 | 25% |
| Só as 200 primeiras palavras | 36 | 4 | 0 | 11% |
| Só as 100 primeiras palavras | 36 | 0 | 36 | 0% |
| Diagramado em PDF e extraído de volta | 36 | 26 | 0 | 72% |
| Uma frase em cada quatro removida | 36 | 20 | 0 | 56% |
| Reescrito por outro pedido ao modelo, sem marca | 12 | 3 | 0 | 25% |
| Traduzido para o inglês, sem marca | 12 | 0 | 0 | 0% |

## Textos sem marca (qualquer detecção é falso positivo)

| Caso | Textos | Marca detectada | Sem veredito | Taxa |
|---|---|---|---|---|
| Artigos publicados antes de 2025 | 5 | 0 | 0 | 0% |
| Passagens bíblicas (ACF) | 40 | 0 | 0 | 0% |
| Gerados pela Mistral sem pedir marca | 12 | 0 | 0 | 0% |

## Observações

- O tamanho pesa muito: abaixo de algumas centenas de palavras, um resultado negativo diz pouco.
- Em PDF, a versão 0.2.0 mantinha as quebras de linha da diagramação e detectava 20 de 36. A tabela acima mostra o resultado depois de religar as linhas.
- O PDF de teste foi diagramado com fonte sem alguns símbolos (emoji, subscrito), o que pode subestimar um pouco a taxa em PDF.
- São poucos casos por linha: trate as taxas como ordem de grandeza, não como precisão estatística.

O arquivo `mistral_ptbr.json` guarda só hashes, contagens e vereditos, sem nenhum texto.
