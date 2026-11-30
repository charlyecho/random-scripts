# random-scripts

Petits scripts indépendants, sans rapport les uns avec les autres.

Chaque script vit dans son propre dossier, avec un README qui explique à quoi il
sert, ses dépendances et comment l'installer.

## Scripts

| Script | Description |
|---|---|
| [xfce4-now-playing](xfce4-now-playing/) | Musique en cours de lecture dans un panneau XFCE (genmon + MPRIS), lecture/pause au clic, piste suivante au double clic |

## Ajouter un script

```
nom-du-script/
├── README.md          # but, dépendances, installation, réglages
├── nom-du-script.ext  # le script, exécutable (chmod +x) avec shebang
└── ...                # fichiers annexes éventuels (config d'exemple, etc.)
```

- un dossier par script, nommé en `kebab-case` ;
- pas de dépendance entre dossiers : chaque script doit pouvoir être copié seul ;
- pas de chemin personnel ni de secret en dur : utiliser des variables ou des
  fichiers `*.example` ;
- ajouter une ligne au tableau ci-dessus.

## Licence

[MIT](LICENSE)
