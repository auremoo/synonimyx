> Créé par Aurélien Moote - Moo - 2026. Logiciel libre (licence MIT) :
> réutilisable à condition de conserver la mention de l'auteur.

# Synonimyx

Un jeu de devinette sémantique en français, inspiré de [Cémantix](https://cemantix.certitudes.org/).

Un mot secret est choisi aléatoirement. À chaque essai, le jeu indique à quel point ton mot est **sémantiquement proche** du mot secret grâce à un modèle Word2Vec. Contrairement à Cémantix, tu peux jouer **autant de parties que tu veux** par jour.

## Règles du jeu

- Un mot secret est tiré au hasard parmi ~6400 mots français courants
- Tu proposes des mots, et le jeu te donne un **score de proximité** de 0% à 100%
- Le score est basé sur la similarité sémantique (Word2Vec), pas sur les lettres
- Un indicateur de **température** t'aide à te repérer :
  - 🧊 **Glacé** (0-10%) — très loin
  - ❄️ **Froid** (10-25%) — loin
  - 🌿 **Frais** (25-40%) — tu te rapproches
  - 🌤️ **Tiède** (40-55%) — sur la bonne piste
  - 🔥 **Chaud** (55-70%) — tout proche
  - 🌋 **Brûlant** (70-85%) — presque trouvé
  - 💥 **Feu** (85-100%) — quasi le mot
- **1 seul indice** par partie (bouton "Indice")
- Tu peux **abandonner** pour voir la réponse
- Clique **Nouvelle partie** pour recommencer à tout moment

## Installation

### Prérequis

- Python 3.11+
- pip

> Fonctionne sur **Windows**, **macOS** et **Linux**.

### 1. Cloner le projet

```bash
git clone https://github.com/auremoo/synonimyx.git
cd synonimyx
```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

> Sur **macOS/Linux**, utilise `pip3` si `pip` pointe vers Python 2.

### 3. Préparer le modèle Word2Vec

Cette étape télécharge le modèle fastText français (~1.2 Go) et en extrait les 50 000 mots les plus courants. À faire **une seule fois** :

```bash
python scripts/prepare_model.py
```

> Sur **macOS/Linux**, utilise `python3` si nécessaire.

Cela génère :
- `data/fr_word2vec_50k.bin` — le modèle compact (~58 Mo)
- `data/target_words.txt` — la liste des mots cibles

### 4. Lancer le serveur

```bash
python -m uvicorn main:app --port 8000
```

Ouvre **http://localhost:8000** dans ton navigateur et joue !

### Jouer depuis un téléphone (réseau local uniquement)

> **Attention** : le jeu tourne en local sur ton PC. Le téléphone doit être **connecté au même Wi-Fi** que le PC, et le **PC doit rester allumé** avec le serveur lancé. Ce n'est pas un site en ligne.

Lance le serveur en écoute sur le réseau local :

```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

Puis ouvre `http://<IP-DE-TON-PC>:8000` depuis le navigateur de ton téléphone.

Pour trouver l'IP de ton PC :
- **Windows** : `ipconfig` → adresse IPv4 (ex: `192.168.1.42`)
- **macOS** : Préférences Système → Réseau, ou `ifconfig en0`
- **Linux** : `ip a` ou `hostname -I`

## Stack technique

- **Backend** : FastAPI + Gensim (Word2Vec)
- **Frontend** : HTML/CSS/JS vanilla (dark theme, animations, responsive mobile)
- **Modèle** : fastText French (cc.fr.300.vec), filtré à 50k mots

## Auteur & licence

Créé par **Aurélien Moote - Moo - 2026**.

Distribué sous [licence MIT](LICENSE) — réutilisable librement à condition de conserver la mention de l'auteur.
