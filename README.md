# ARA 583 · Segurança Patrimonial

![Demonstração do ARA 583](assets/demo.gif)

<img src="assets/logo.svg" width="120" alt="Logo do ARA 583 — guarita com monitor e livro de ocorrências">

> **A guarita organizada: rondas, acessos e ocorrências no livro certo —
> sem fingir que é câmera.**

> ⚠️ **Ressalva explícita:** o ARA 583 é um **registro organizacional** de
> rondas, acessos e ocorrências. **Não é um sistema de vigilância**: não
> captura vídeo, não monitora câmeras reais (as “câmeras” da interface são
> desenhos) e não substitui empresa de segurança, alarme monitorado ou as
> autoridades. Em emergência, ligue para os serviços oficiais.

Família **ARA 5xx** (agentes de domínio) · Python só com biblioteca padrão ·
100% local em `127.0.0.1:5830`, sem rede externa, sem telemetria.

## O que faz

- **Rondas e pontos** — cada ponto (portaria, garagem, salão…) tem intervalo
  esperado; o agente calcula última visita, próxima prevista, atraso em
  minutos, meta de visitas até agora, cumprimento % e cobertura do turno.
- **Acessos registrados** — entradas por tipo (morador, visitante, prestador,
  entrega), quem está dentro agora e há quanto tempo, saídas registradas,
  permanência média e alerta de visita longa (> 4 h) sem saída lançada.
- **Ocorrências** — livro com severidade (baixa/média/alta/crítica), status
  (aberta/em andamento/resolvida), SLA por severidade (2 h/8 h/24 h/72 h) e
  marcação de vencidas, ordenadas da mais grave para a menos grave.
- **Status do plantão** — nota 0–100 com **fatores transparentes**: cada
  desconto (ronda atrasada, ponto sem registro, ocorrência vencida, visita
  longa) aparece explicado, sem caixa-preta.

## A interface: a guarita

![Print da guarita](assets/print.png)

Parede de tijolos, verga de madeira com relógio do plantão, parede de
monitores **desenhados** (portão, garagem, corredor e pátio, com scanlines e
selo REC — ilustração, sem vídeo), livro de ocorrências espiral pautado com
carimbos de *vencida/resolvida*, lâmpada de status do plantão e, no balcão,
a prancheta de rondas e o caderno de acessos. Dá para lançar ocorrência,
carimbar passagem de ronda e registrar entrada — tudo recalculado na hora
pela API local.

## Exemplo conferido (demo determinística)

Dados fictícios, referência fixa **2026-12-15 às 22h**, turno desde as 18h no
“Residencial Horizonte (fictício)”:

```console
$ ./bin/ara583 demo
```

Saída real (trecho):

```json
{
  "agente": "ara583",
  "posto": "Residencial Horizonte (fictício)",
  "agora": "2026-12-15T22:00",
  "rondas": { "cobertura_pct": 60.0, "atrasados": ["quadra", "maquinas"],
              "visitas_total": 11 },
  "acessos": { "total_dentro": 3, "permanencia_media_min": 106.0 },
  "ocorrencias": { "vencidas": ["OC-104"] },
  "status_geral": { "nota": 54, "nivel": "alerta",
    "fatores": ["2 ponto(s) de ronda atrasado(s): -16",
                "ocorrência OC-104 (critica) vencida: -25",
                "1 visita(s) longa(s) sem saída: -5"] }
}
```

Ou seja: quadra atrasada 50 min e casa de máquinas 30 min; a cerca do fundo
(crítica, aberta às 19h15) estourou o SLA de 2 h; o técnico de elevador está
dentro há 330 min sem saída registrada. A demo completa traz todos os pontos,
acessos e ocorrências detalhados.

![Gráfico de rondas](assets/grafico.svg)

## Como rodar

Requer Python 3.10+. Sem dependências.

```bash
./bin/ara583 demo                          # demonstração offline
./bin/ara583 plantao exemplo/plantao.json  # analisa um plantão em JSON
./bin/ara583 grafico assets/grafico.svg    # SVG visitas × meta (determinístico)
./bin/ara583 serve                         # guarita em http://127.0.0.1:5830
./bin/ara583 --version
make check                                 # testes + demo + diff do gráfico
```

### Formato do plantão (JSON)

Veja [`exemplo/plantao.json`](exemplo/plantao.json): `posto`, `vigilante`,
`turno_inicio`, `agora`, `pontos` (`id`, `nome`, `intervalo_min`),
`registros_ronda` (`ponto_id`, `horario`, `observacao`), `acessos` (`nome`,
`tipo`, `entrada`, `saida` opcional, `destino`) e `ocorrencias` (`id`,
`titulo`, `local`, `severidade`, `status`, `aberta_em`, `resolvida_em`
opcional). Horários no formato `AAAA-MM-DDTHH:MM`.

## API local

| Rota | Descrição |
|---|---|
| `GET /` | a guarita (página) |
| `GET /api/health` | `{"ok": true, "agente": "ara583", "porta": 5830}` |
| `GET /api/demo` | análise da demo + plantão fictício |
| `POST /api/plantao` | corpo = plantão em JSON → análise completa |

Erros de validação voltam como `400 {"erro": "..."}` (ponto desconhecido,
ronda no futuro, saída antes da entrada, severidade inválida etc.).

## Testes

```bash
python3 -m unittest discover -s tests -v   # 18 testes, 100% offline
```

Cobrem rondas (cobertura, atraso, meta, sem registro), acessos (dentro,
permanência, alerta, validações), ocorrências/SLA, status transparente,
demo e gráfico determinísticos e o servidor (health exato, página, demo,
POST e erro 400). O CI (`.github/workflows/ci.yml`, ubuntu-24.04) roda
testes, demo, o comando principal no exemplo e o diff do gráfico.

## Privacidade

Tudo roda na sua máquina: servidor só em `127.0.0.1:5830`, nenhuma chamada de
rede externa, nenhum dado sai do computador. Nomes do livro de acessos são
sensíveis — guarde os arquivos do plantão com o mesmo cuidado do livro de
papel e só registre o necessário.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
