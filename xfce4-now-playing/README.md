# xfce4-now-playing

Affiche la musique en cours de lecture (artiste – titre) dans un panneau XFCE,
via le plugin **Moniteur générique** (`xfce4-genmon-plugin`).

Fonctionne avec tout lecteur compatible MPRIS : Rhythmbox, VLC, Spotify,
Firefox, etc.

- `▶ Artiste – Titre` en lecture, `⏸` en pause, rien si aucun lecteur n'est ouvert
- infobulle : titre, artiste, album
- **clic simple** : lecture / pause
- **double clic** : piste suivante

## Dépendances

- `xfce4-genmon-plugin`
- Python 3 avec PyGObject (`python3-gi`), présent par défaut sur Ubuntu/Xubuntu

## Installation

1. Copier `xfce4-now-playing.py` quelque part et le rendre exécutable :
   `chmod +x xfce4-now-playing.py`
2. Clic droit sur le panneau → *Panneau* → *Ajouter de nouveaux éléments* →
   *Moniteur générique*.
3. Dans les propriétés de l'élément :
   - Commande : chemin absolu vers `xfce4-now-playing.py`
   - décocher *Étiquette*
   - Période : 2 s

   (voir `genmon.rc.example`, l'équivalent dans `~/.config/xfce4/panel/genmon-<id>.rc`)

## Réglages

Dans le script :

- `MAX_LEN` : longueur maximale du texte affiché (60 par défaut)
- `DOUBLE_CLICK_DELAY` : délai de détection du double clic (0,4 s par défaut)

## Fonctionnement

genmon exécute le script à intervalle régulier et lit ses balises
`<txt>`, `<tool>` et `<txtclick>`. Le script interroge les lecteurs MPRIS
sur D-Bus et privilégie celui qui est en lecture.

genmon ne distinguant pas le double clic, le script le détecte lui-même :
le premier clic dépose un horodatage dans `$XDG_RUNTIME_DIR` et attend
`DOUBLE_CLICK_DELAY` ; si un second clic arrive entre-temps, il passe à la piste
suivante, sinon le premier fait lecture/pause.
