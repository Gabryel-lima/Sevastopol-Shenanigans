# Sons provisórios

Gerados por `gerar.py`, sem gravações nem material de terceiros. Servem para testar até os sons finais serem escolhidos.

| Evento | Intenção |
|---|---|
| `FC_TEST_01` | Duas batidas em um duto de metal |
| `FC_TEST_02` | Quatro passos pesados |
| `FC_TEST_03` | Sibilo |
| `FC_TEST_04` | Rangido |
| `FC_TEST_05` | Buzina de palhaço (o absurdo) |

Para testar o grafo do ritmo, `sound_event` de cada entidade `Sound`:

| Entidade | Evento provisório | Duração |
|---|---|---|
| `FC_Som_Plausivel` | `FC_TEST_01` | 1,1 s |
| `FC_Som_Absurdo` | `FC_TEST_05` | 0,8 s |
