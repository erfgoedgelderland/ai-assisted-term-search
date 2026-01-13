# AI-ondersteund zoeken in erfgoed-termennetwerken (PoC)

## 1. Doel van dit project

Dit project is een proof of concept (PoC) voor een **AI-ondersteund zoekveld** voor erfgoed-termennetwerken, zoals het CHT (Cultuurhistorische Thesaurus).

Het uitgangspunt is een herkenbaar probleem in de praktijk:

- Gebruikers zoeken vaak met **vrije termen of vaktermen**  
  (bijv. `orgelmetaal`)
- Deze termen bestaan niet altijd letterlijk in een gecontroleerde termenbron
- De juiste term (bijv. `legering`) is dan lastig te vinden zonder
  kennis van de thesaurusstructuur

Het doel van deze PoC is om te onderzoeken:

> *In hoeverre kan AI helpen om gebruikersinvoer te vertalen naar  
> geschikte zoekstrategieën in bestaande erfgoed-termenbronnen,  
> zonder dat de AI zelf de bron of autoriteit wordt?*

Belangrijke uitgangspunten:
- De **termenbron blijft leidend** (bron van waarheid)
- AI ondersteunt het **zoekproces**, niet de definitie van termen
- Alle gesuggereerde termen moeten **daadwerkelijk bestaan** in de bron
- Resultaten moeten **herleidbaar en uitlegbaar** blijven (URI, bron)

---

## 2. Huidige stand van het project

De PoC bestaat uit een Python-script dat de volgende stappen uitvoert:

### a. Exact zoeken in CHT
- De gebruiker voert een vrije zoekterm in
- Het systeem zoekt deze term rechtstreeks in het CHT
- Bij een exacte match worden de resultaten en hun `broader`-relaties getoond

### b. Heuristische verbreding (zonder AI)
- Als er geen exacte match is, probeert het systeem automatisch
  bredere zoekingangen
- Dit gebeurt nu vooral op **materiaalniveau**
  (bijv. `orgelmetaal` → `metaal`)
- Deze stap is bewust eenvoudig gehouden

### c. AI-reflectiestap (optioneel)
- Als de gevonden termen te algemeen zijn, kan de gebruiker een
  **lokale LLM (via Ollama)** raadplegen
- De AI:
  - analyseert de oorspronkelijke invoer
  - suggereert mogelijke **alternatieve zoekingangen**
  - beslist niet zelf wat de juiste term is
- De output van de AI is **ondersteunend en ter beoordeling**

### d. Bewuste ontwerpkeuzes
- De AI heeft **geen directe toegang** tot de termenbron
- De AI wordt **niet getraind** op de termenbron
- Alle daadwerkelijke zoekacties verlopen via de
  NDE Termennetwerk GraphQL API
- Hiermee blijft het systeem transparant, controleerbaar en
  erfgoedkundig verantwoord

Deze PoC laat zien:
- waar AI kan helpen (interpretatie van gebruikersinvoer)
- waar AI tekortschiet (kennen van thesaurusstructuren)
- waarom een gecombineerde aanpak nodig is

---

## 3. Mogelijke vervolgstappen (op hoofdniveau)

Dit project is bewust gepauzeerd op een logisch evaluatiemoment.
Vanuit de huidige PoC zijn de volgende vervolgrichtingen denkbaar:

### 1. Van reflectie naar AI-gestuurde zoekstrategie
- De rol van de AI kan worden verschoven van:
  *“losse suggesties geven”*
  naar:
  *“zoekingangen voorstellen die het systeem automatisch test”*
- De AI fungeert dan als **zoekregisseur**, niet als kennisbron

### 2. Uitbreiding naar meerdere Nederlandse termenbronnen
- Naast CHT kunnen andere bronnen worden toegevoegd (bijv. ART)
- De AI kan helpen bepalen **welke bron relevant is**
- Resultaten kunnen bron-overstijgend worden gepresenteerd

### 3. Resultaten bundelen en rangschikken
- Zoekresultaten uit meerdere zoekingangen kunnen worden samengevoegd
- Eventueel kan AI helpen bij:
  - groeperen
  - prioriteren
  - verduidelijken voor de gebruiker
- De selectie blijft altijd gebaseerd op bestaande termen

### 4. Ontwerp van een gebruikersinterface
- Vertaling van dit script naar een zoekveld in een webomgeving
- Aandacht voor:
  - uitleg (“waarom zie ik deze suggesties?”)
  - vertrouwen en transparantie
  - keuzevrijheid voor de gebruiker

### 5. Inhoudelijke evaluatie met erfgoedprofessionals
- Testen met echte zoekvragen
- Bespreken of de AI-suggesties herkenbaar en behulpzaam zijn
- Vaststellen waar menselijke expertise noodzakelijk blijft

---

## Status

Dit project is momenteel **gepauzeerd**.
De code en documentatie zijn bedoeld als startpunt voor
verdere verkenning van AI-ondersteund zoeken in erfgoedcontexten.

De PoC is niet bedoeld als productiecode,
maar als denk- en ontwerpmiddel.
