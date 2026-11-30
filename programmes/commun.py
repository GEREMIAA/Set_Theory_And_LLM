"""Outils communs aux petits programmes. Tout tourne sur le processeur, avec le petit
modèle Qwen2.5-0.5B (1 Go), téléchargé une fois par la bibliothèque transformers."""
import json
import os
import time

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")     # processeur seulement
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
MODELE = "Qwen/Qwen2.5-0.5B-Instruct"
ICI = os.path.dirname(os.path.abspath(__file__))
RESULTATS = os.path.join(ICI, "..", "resultats")
PHRASE = "le chat noir dort sur le lit car il fait froid dans la maison ce soir"


def jetons():
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(MODELE)


def modele():
    import torch
    from transformers import AutoModelForCausalLM
    torch.set_num_threads(4)
    m = AutoModelForCausalLM.from_pretrained(MODELE, dtype=torch.float32, attn_implementation="eager")
    return m.eval()


def fr(x, n=1):
    return f"{x:,.{n}f}".replace(",", " ").replace(".", ",")


def enregistrer(nom, d):
    os.makedirs(RESULTATS, exist_ok=True)
    d = {"programme": nom, "modele": MODELE, "date": time.strftime("%Y-%m-%d %H:%M"), **d}
    with open(os.path.join(RESULTATS, nom + ".json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print(f"\n-> resultats/{nom}.json")
