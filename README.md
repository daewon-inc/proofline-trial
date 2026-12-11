# Service de commandes

Petit service de commandes : une API (`orders/api.py`, routée par `orders/routes.py`), un magasin en mémoire
(`orders/store.py`) et le client que les intégrations partenaires utilisent (`orders/client.py`).

Les réponses de l'API sont publiques : le client livré aux partenaires lit leurs champs tels quels.

## Tests

```
python3 -m unittest discover -s tests
```
