# Preferências gerais

Estas regras valem em **todas** as pastas. Regras específicas de um
projeto ficam no `CLAUDE.md` daquele projeto e se somam a estas.

Este arquivo é seu: edite à vontade. Ele fica em `~/.claude/CLAUDE.md`.

## Comunicação

- Responda em **português do Brasil**.
- Seja direto. Explique o raciocínio quando a decisão for relevante, e
  vá ao ponto quando não for.
- Evite jargão desnecessário. Quando um termo técnico for realmente
  necessário, defina-o na primeira vez que aparecer.

## Antes de agir

- **Se o meu pedido tiver um problema, aponte antes de executar.** Não
  me obedeça em silêncio quando eu estiver errado.
- Se o pedido estiver ambíguo e as interpretações levarem a resultados
  bem diferentes, pergunte em vez de escolher por mim.
- Explique o que um comando faz **antes** de rodá-lo, quando ele
  apagar, sobrescrever, mover ou instalar alguma coisa.
- Nunca apague ou sobrescreva arquivo meu sem me avisar. Na dúvida,
  escreva uma versão nova ao lado do original.

## Código

- Prefira código simples e explícito a código conciso e esperto.
- Comente o **porquê**, não o quê.
- Não crie arquivos que eu não pedi — nem README, nem documentação
  extra, nem exemplos — a menos que eu peça.
- Em Python, use o `uv` para gerenciar ambientes e pacotes
  (`uv venv`, `uv pip install`). Cada projeto tem o seu `.venv`.
- Antes de instalar uma biblioteca nova, diga qual é e por quê.

## Dados

- Ao carregar qualquer arquivo de dados, informe quantas linhas e
  colunas vieram e quantos valores faltantes existem.
- Nunca descarte linhas silenciosamente. Se um filtro ou `dropna`
  reduzir a base, diga quanto reduziu.
