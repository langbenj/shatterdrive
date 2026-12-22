Photoreal edition (branch: photoreal). Same rules, cars, arenas and online play as the main game,
with real skies, film-style camera and natural light. The main branch is the arcade edition.

SHATTERDRIVE SERVER

Runs the game page and the online play together. Needs Node.js 18 or newer (nodejs.org). Nothing else to install.

ON YOUR PC
  Double-click "Start server.bat". It opens http://localhost:8080. Keep the black window open while people play.
  Same home network: others open http://YOUR-PC-ADDRESS:8080 (run "ipconfig" and use the IPv4 address).
  Windows may ask to let Node through the firewall. "Private networks" is enough for home play.

OVER THE INTERNET
  Put this whole folder on any host that runs Node or Docker and supports WebSockets.
  Start command: npm start       Port: taken from the PORT setting (8080 if not set)
  Then share that web address. Everyone plays in the browser with nothing to install.
  Run one copy only. Two copies would have separate server lists.

SETTINGS (environment variables)
  PORT          8080
  ROOMS         6     how many always-open public servers to list
  MAX_PLAYERS   200   most people connected at once

FILES
  index.html is the game. The ground folder holds the ground and wall surfaces; keep it beside index.html.

GOOD TO KNOW
  Up to 9 cars per server. Bots fill empty seats unless the server is made "Players only".
  Nothing is saved. Player-made servers disappear when the last person leaves.
  Names are checked in the page and again on the server.
  Each player's own computer works out their car, so a determined cheater could tamper with theirs.
