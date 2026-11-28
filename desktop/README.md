# Ultra Manager para computador

O app de computador é gerado automaticamente pelo GitHub a cada atualização do jogo
(Actions → "App para computador"). Os instaladores ficam em **Releases** → "Ultra Manager (app para computador)":

- **Windows:** `UltraManager-…-win-x64.exe` (instalador, cria atalho na área de trabalho) ou `UltraManager-…-portatil.exe` (abre direto, sem instalar).
- **Mac:** `UltraManager-…-mac-universal.dmg` (na primeira vez: clique com o botão direito → Abrir).
- **Linux:** `UltraManager-…-linux-x86_64.AppImage`.

Teclas do app: **F11** tela cheia, **F5** recarregar. Controles de PS5/PS4/Xbox funcionam por cabo ou Bluetooth.

Para rodar localmente (com Node.js instalado):

```
cd desktop
mkdir app && cp ../index.html ../app.js ../three.min.js ../manifest.webmanifest ../sw.js app/ && cp -r ../data ../icons app/
npm install
npm start          # abre o jogo
npm run dist       # gera o instalador em desktop/dist
```
