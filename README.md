# projeto-netflix

Package Python para carregar, organizar, pesquisar e analisar o catálogo da Netflix nos Estados Unidos
(dataset *Netflix Movies and TV Shows*, Kaggle, recolhido do JustWatch em março de 2023).

O projeto usa apenas a biblioteca standard do Python: não usa pandas, numpy nem bibliotecas de machine learning.

## O que o package faz

- **Leitura de dados**: carrega `titles.csv` (6137 títulos) e `credits.csv` (81 355 créditos), retira linhas mal formadas e confirma as colunas.
- **Organização**: converte cada coluna para o tipo certo e guarda o catálogo num dicionário `{id: título}`; os créditos ficam num índice `{id: [créditos]}`.
- **Motor de pesquisa**: critérios combináveis (título, tipo, anos, género, classificação etária, rating, país, duração).
- **Análise do catálogo**: filmes e séries, géneros e países mais frequentes, distribuição dos ratings IMDb.
- **Rede de atores e realizadores**: atores com mais participações, realizadores com mais títulos, rating médio por realizador, atores em vários géneros, pessoas que foram atores e realizadores.
- **Recomendação**: `recommend(catalogo, title, n)` devolve os `n` títulos mais semelhantes a um título.
- **Análise temporal**: títulos, filmes e séries por ano; evolução dos géneros, dos ratings, da duração e dos países.
- **Preferências do público**: géneros, países, atores e realizadores mais bem avaliados no IMDb, os títulos favoritos por país e por período, o género, o realizador e o ator favoritos de cada país, o género preferido em cada período, a comparação entre as notas do IMDb e do TMDB (no geral, por género e por país), a popularidade contra a nota, a nota por número de temporadas, duração e classificação etária, as combinações de géneros e o título mais votado de cada género.
- **Relações entre pessoas e géneros**: género principal de cada pessoa, quem domina e quem é favorito em cada género, os pares ator + realizador que trabalham juntos mais vezes, a evolução das carreiras, quanto da nota se explica pelo realizador ou pelo ator, as personagens mais comuns e a verificação de documentários que parecem ficção.
- **Exceções e logs**: os erros (ficheiro em falta, dados mal formatados) são tratados e tudo fica registado em `logs/netflix.log`.

## Estrutura

```
projeto-netflix/
├── data/
│   ├── titles.csv
│   └── credits.csv
├── netflix/
│   ├── __init__.py
│   ├── carregamento.py   # leitura dos CSV e validação das colunas
│   ├── organizacao.py    # conversão de tipos, catálogo e índice de créditos
│   ├── pesquisa.py       # motor de pesquisa com critérios combináveis
│   ├── analise.py        # contagens e distribuições do catálogo
│   ├── pessoas.py        # atores e realizadores
│   ├── recomendacao.py   # sistema de recomendação
│   ├── temporal.py       # evolução do catálogo ao longo dos anos
│   ├── preferencias.py   # o que o público avalia melhor e vota mais
│   ├── relacoes.py       # ligações entre atores, realizadores e géneros
│   └── registo.py        # configuração e leitura do log
├── logs/                 # criado ao correr o programa
├── main.py               # exemplo de utilização do package
├── relatorio.ipynb       # relatório final
└── README.md
```

## Instalação

1. Ter o **Python 3.10 ou superior** instalado (`python --version`).
2. Clonar o repositório:
   ```
   git clone https://github.com/GuilhermeLima1097/projeto-netflix.git
   cd projeto-netflix
   ```
3. Confirmar que `titles.csv` e `credits.csv` estão na pasta `data/`.

Não é preciso instalar mais nada. Para abrir o relatório é preciso o Jupyter (`pip install notebook matplotlib`; o matplotlib só desenha os gráficos).

## Utilização

Correr o exemplo completo a partir da pasta do projeto:

```
python main.py
```

Usar o package noutro script ou no notebook:

```python
from netflix import carregamento, organizacao, pesquisa, temporal, registo

registo.configurar_log()
catalogo = organizacao.construir_catalogo(carregamento.carregar_titulos())

# filmes de ação lançados depois de 2015 com rating IMDb de pelo menos 7.5
filmes = pesquisa.pesquisar(catalogo, [
    pesquisa.criterio_tipo("MOVIE"),
    pesquisa.criterio_genero("action"),
    pesquisa.criterio_anos(minimo=2016),
    pesquisa.criterio_rating(minimo=7.5),
])

# títulos lançados por ano
print(temporal.titulos_por_ano(catalogo))
```

Os caminhos dos ficheiros são relativos, por isso os comandos devem ser corridos a partir da pasta `projeto-netflix`.

## Notas sobre os dados

- O catálogo é o dos Estados Unidos em março de 2023: 2023 está incompleto e os dados não representam o catálogo atual.
- Valores em falta (por exemplo 'imdb_score', 'age_certification', 'seasons' nos filmes) ficam como 'None' e são ignorados nas médias.
- Nas séries, 'runtime' é a duração de um episódio, por isso a evolução da duração é calculada só para filmes.
- 'imdb_score' e 'tmdb_score' são notas de dois sites com públicos diferentes. O TMDB não traz o número de votos, por isso as análises usam o IMDb como nota principal e só juntam as duas notas em títulos com pelo menos 10 000 votos no IMDb.
- Há géneros mal atribuídos: alguns filmes de ficção estão marcados como 'documentation' (ex: 'Road to Perdition'). A função 'documentarios_suspeitos' encontra os candidatos (documentários em que nenhum ator faz de si próprio), mas não os corrige.
