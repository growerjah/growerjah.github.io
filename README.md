# growerjah.github.io

Site da organização GrowerJah, publicado em https://growerjah.github.io pelo GitHub Pages (branch `main`, pasta raiz).

- `index.html`: página única, sem build e sem dependências externas
- `assets/`: logotipos do app
- `docs/manual-arquivos-jah.pdf`: manual de envio e importação de arquivos .jah

## Desenvolver

- `make serve`: abre o site em http://localhost:8090 para ver (outra porta: `make serve PORT=9000`) as mudanças antes de publicar  |  TLDR: prévia local, sem build
- `git add -A && git commit -m "..."`: grava as mudanças  |  TLDR: nada sobe sem commit
- `make publish`: envia para o GitHub; o GitHub Pages republica em cerca de 1 minuto  |  TLDR: recusa se houver mudança sem commit
- `make status`: mostra mudanças locais e se o Pages já terminou de publicar
