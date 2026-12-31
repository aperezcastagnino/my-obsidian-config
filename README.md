# my-obsidian-config

Mi configuración de Obsidian: ajustes, plugins con su configuración y el tema activo. No incluye notas.

## Instalar en otra PC

Requisitos: `git`, `make` y `python3` (en macOS vienen con `xcode-select --install`).

```bash
git clone <url-de-este-repo>
cd my-obsidian-config
make
```

Se instala en `~/Documents/pei-notes`. Para usar otra carpeta: `make VAULT=~/Documents/otro-vault`.

Después, en Obsidian:

1. **Open folder as vault** y elige esa carpeta.
2. Acepta **Trust author and enable plugins**.
3. Pon tu API key en **Settings > Granola Sync**.

Si el vault ya tenía configuración, se guarda una copia en `.obsidian.backup-<fecha>` dentro del vault.
Los plugins que ya estuvieran instalados y no estén en este repo se conservan, pero quedan desactivados.

## Guardar cambios de configuración

```bash
make export
git diff --stat
git commit -am "Update config"   # usa `git add -A` antes si hay plugins nuevos
```

## Qué no se guarda

- API keys y tokens: `make export` los vacía y `make check` falla si encuentra alguno.
- Pestañas abiertas, disposición de paneles, notas recientes y posiciones del cursor.
- Los temas instalados que no estén en uso.
- Las notas.
