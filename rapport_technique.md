# Rapport Technique : Système de Détection d'Anomalies Réseau Basé sur l'Entropie et la Divergence

## 1. Introduction à la cybersécurité et aux IDS

### La cybersécurité et ses enjeux
Avec la numérisation croissante des systèmes industriels et des infrastructures, la cybersécurité est devenue un enjeu critique. La protection de la confidentialité, de l'intégrité et de la disponibilité des données face à des menaces sophistiquées (botnets, menaces persistantes avancées) nécessite des méthodes de détection proactives.

### Définition d'un IDS
Un **IDS** (Intrusion Detection System) est un dispositif ou logiciel chargé d'analyser le trafic réseau pour identifier des activités suspectes. Contrairement à un IPS (Intrusion Prevention System) qui bloque le trafic, l'IDS se concentre sur l'émission d'alertes. On distingue deux grandes familles : les IDS par signature (détectant des bases virales connues) et les IDS par détection d'anomalies.

### L'importance de la détection d'anomalies
Les pirates informatiques modifient constamment leurs outils pour échapper aux signatures antivirales (attaques "zero-day"). La détection d'anomalies, en revanche, établit un seuil mathématique ou comportemental représentant un trafic sain. Toute déviation stochastique par rapport à ce modèle de référence (baseline) est signalée. C'est la méthode privilégiée pour détecter les attaques inédites.

---

## 2. Rappels sur la théorie de l'information

### L'entropie de Shannon
Proposée par Claude Shannon en 1948, l'entropie mesure le niveau d'incertitude ou de désordre dans une variable aléatoire. 
Pour une variable $X$ prenant des états distincts $x_i$ avec une probabilité $P(x_i)$, l'entropie $H(X)$ s'exprime ainsi :
$$ H(X) = - \sum_{i} P(x_i) \log_2 P(x_i) $$

### Interprétation dans un contexte réseau
Dans un réseau sain, les paquets échangés présentent des caractéristiques diversifiées (adresses IPs variées, multiplicité des ports de destination). L'entropie y est donc structurellement **élevée**. En cas de cyberattaque, des motifs organisés apparaissent : un Déni de Service (DoS) concentrera tout le trafic vers une IP unique, réduisant l'incertitude à néant et faisant chuter l'entropie.

### La notion de Divergence
L'entropie simple ne suffit pas toujours, car un réseau peut avoir une entropie stable, mais dont le comportement est modifié (exemple : les ports sollicités changent complétement). 
La **Divergence de Kullback-Leibler (KL)** mesure la "distance" entre deux distributions de probabilités $P$ (référence) et $Q$ (trafic actuel) :
$$ D_{KL}(P || Q) = \sum_{x} P(x) \log_2 \left( \frac{P(x)}{Q(x)} \right) $$

**Exemple d'illustration :** 
Si, un lundi normal ($P$), 90% du trafic cible le port 443 et 10% cible le port 80. Si le lendemain, sous une attaque ($Q$), 90% cible le port 22 (SSH) et 10% cible le port 21 (FTP). Bien que l'entropie totale $H$ soit identique les deux jours, la divergence $D_{KL}$ révélera mécaniquement un changement total de comportement.

---

## 3. Modèle de trafic réseau et variables observées

### Simulation et génération
Afin d'étudier l'efficacité de ces métriques, un prototype Python a été réalisé pour simuler en mémoire des flux TCP/IP. Le générateur synthétise des paquets incluant les attributs fondamentaux de la couche Transport et Réseau.

### Les variables étudiées
Les paquets interceptés sont regroupés pour extraire trois variables stochastiques principales :
- **IP Source** (`Src_IP`)
- **IP Destination** (`Dst_IP`)
- **Port Destination** (`Dst_Port`)

*(Note : le port source est souvent généré aléatoirement par le système d'exploitation de l'expéditeur, sa signification est donc considérée comme marginale dans ce modèle).*

### Raisonnement par "Lot" (Batching)
L'entropie et la divergence sont des propriétés de répartition. Il est mathématiquement impossible de calculer la dispersion sur un paquet unique. Les paquets sont donc accumulés en "lots" (batches) successifs (par exemple : 1000 paquets par lot). Le calcul s'opère par fenêtres temporelles régulières ou asynchrones. Ce fractionnement autorise un traitement des données en direct (Real-Time processing) optimal pour les algorithmes continus.

---

## 4. Méthode de détection basée sur l'entropie et la divergence

L'algorithme analyse chaque fenêtre de paquets entrants en calculant la divergence par rapport à l'historique et en étudiant les marges d'entropies instantanées.

### Exécution
1. Calcul des distributions probabilistes pour `Src_IP`, `Dst_IP`, `Dst_Port`.
2. Calcul de l'entropie de Shannon pour les 3 variables.
3. Si un algorithme prédictif en ligne est utilisé, calcul de la divergence KL par rapport au lot (T-1).
4. Validation vis-à-vis d'un seuil de tolérance statique ou glissant.

### Seuils de Détection Fixés par l'heuristique
Pour le prototype, des marqueurs sévères ont été configurés en fonction des chutes spécifiques des entités.

#### État Normal
- *Observation* : L'entropie de chaque élément varie doucement mais reste modérée.
- *Décision* : Divergence négligeable, aucune alerte déclenchée.

#### Attaque DoS (Déni de Service)
- *Comportement :* Une armada de bots bombarde une même adresse IP sur un même port. 
- *Observation :* L'entropie de `Dst_IP` et `Dst_Port` chute sous la barre d'1 bit, car les informations de destination perdent tout pluralisme.
- *Décision :* Déclenchement d'une alerte Critique (DoS) lorsque la corrélation de chute est validée sur les entités destination.

#### Balayage de ports (Port Scanning)
- *Comportement :* Une seule source interroge exhaustivement des centaines de ports sur un réseau cible pour repérer les failles (ex: Nmap scan).
- *Observation :* La variance des `Dst_Port` augmente exponentiellement, l'entropie associée crève les plafonds. L'entropie de l'`IP Source` quant à elle s'écroule (un seul attaquant).
- *Décision :* Déclenchement d'une alerte Avertissement face à la combinaison `Dst_Port élevé` / `Src_IP faible`.

---

## 5. Expérimentation et résultats

L'expérimentation a été menée via le générateur Python propulsé par l'interface Dashboard en Streamlit. Des lots de 1000 paquets ont été traités itérativement.

*(Insérez ci-dessous la capture du Dashboard montrant l'état de stabilité, puis les deux attaques successives)*
![Capture du Graphique Normal, DoS, Scan]([COPIEZ_VOTRE_IMAGE_ICI.png])
*Légende : Simulation des trois états successifs sous forme de variations d'Entropie (en bits).*

### Évaluation du Trafic Normal
Lors des premières itérations, l'absence de perturbation démontre que `IP Source` et `IP Destination` évoluent symétriquement autour de **~5.33 bits**. Le `Port Destination`, moins diversifié organiquement que les IP (HTTP, HTTPS, SSH, etc.), stagne autour de **~2.8 bits**.

### Évaluation du DoS
Dès que l'état *DoS* est enclenché, on assiste visuellement à une ligne de fracture instantanée. Les entropies `IP Destination` et `Port Destination` tombent conjointement à **~0.9 bits** et **~0.5 bits**. Le signal est vif, non ambigu, démontrant l'ultrasensibilité de l'algorithme sur le déni de service. L'IP source, trafiquée frauduleusement par botnet (spoofing), gagne au contraire en incertitude.

### Évaluation du Balayage de ports
Suite au passage en *Port Scan*, le phénomène s'inverse. La source de l'attaque s'unifie : l'entropie de l'`IP Source` passe de 5.3 à **1.8 bits**. Cependant, le balayage méthodique des dizaines de ports provoque une envolée de l'entropie du `Port Destination` qui frappe les cimes des **8.3 bits**. Le croisement contradictoire de ces indicateurs valide l'attaque de type Reconnaissance.

---

## 6. Limites et pistes d'amélioration

Bien que le postulat mathématique s'avère efficient lors de la simulation, des restrictions techniques demeurent pour un environnement industriel réel :
1. **La Taille du Lot** : Un batch trop court rend l'entropie extrêmement erratique. Un batch trop grand ralentit la détection. Le compromis introduira une latence obligatoire (Trade-off).
2. **Vulnérabilités aux attaques lentes** : Les attaques nommées « Low-and-Slow » (lentement différées dans le temps) noieront leur manque d'entropie dans le bruit de fond du flux normal (Faux Négatif). L'usage des mesures probabilistes à faible bruit comme la Divergence de Renyi est une alternative intéressante.
3. **Faux positifs** : Une augmentation légitime de requêtes (effets "Flash crowd" lors des soldes) causera une concentration sur un port 443 et le serveur Web, mimant parfaitement une attaque DoS au sens de l'entropie. Les seuils statiques sont donc inopérants dans le monde réel.

### Améliorations (Perspectives futures)
Pour palier à cela, l'injection de modèles basés sur l'Intelligence Artificielle (Machine Learning) est requise pour transformer ces seuils rudimentaires en **Algorithme d'ajustement dynamique**. En confiant le calcul permanent de l'entropie et des corrélations de Divergence à des réseaux de neurones LSTM (Long Short-Term Memory) aptes aux prédictions temporelles, le nombre de Faux Positif diminuerait substantiellement. L'ajout de couches d'inspection de flux profond (DPI - Deep Packet Inspection) compléterait d'ailleurs ce simple modèle probabiliste (Header-based).

---

## Conclusion
Le prototypage d'un système IDS comportemental reposant conjointement sur la théorie de Shannon et la divergence KL démontre de formidables atouts. En nous concentrant aveuglément sur la variation du désordre (entropie) régnant au sein des composants (IP/Ports) du trafic, l'expérience chiffre une distinction tranchée et immédiate entre un réseau organique, une paralysie forcée (DoS) et de la reconnaissance passive (Scan).
Bien que purement stochastique et nécessitant un réajustement permanent face aux faux positifs, cette couche de sécurité théorique, rapide et agnostique du contenu des paquets chiffrés, demeure incontournable pour assister la cyberdéfense face aux menaces "Zero-Day" modernes.
