# AI-assisted term search for heritage vocabularies (PoC)

## 1. Doel van dit project

Dit project is een proof of concept (PoC) voor een **AI-ondersteund zoekveld** voor erfgoed-termennetwerken, zoals het CHT (Cultuurhistorische Thesaurus).

Het uitgangspunt is een herkenbaar probleem in de erfgoedpraktijk:

- Gebruikers zoeken met **vrije termen, vaktermen of informele benamingen**
  (bijv. `orgelmetaal`)
- Deze termen bestaan niet altijd letterlijk in een gecontroleerde termenbron
- De juiste term (bijv. `legering`) is dan lastig te vinden zonder
  kennis van de thesaurusstructuur

Het doel van deze PoC is om te verkennen:

> *In hoeverre kan AI helpen om gebruikersinvoer te vertalen naar  
> geschikte zoekstrategieën in bestaande erfgoed-termenbronnen,  
> zonder dat de AI zelf de bron of autoriteit wordt?*

Belangrijke uitgangspunten:
- De **termenbron blijft leidend** (bron van waarheid)
- AI ondersteunt het **zoekproces**, niet de definitie van termen
- Alle gesuggereerde termen moeten **daadwerkelijk bestaan** in de bron
- Resultaten blijven **herleidbaar en uitlegbaar** (URI, bron)

---

## 2. Huidige stand van het project

De PoC bestaat uit een Python-script dat de volgende stappen doorloopt:

### a. Exact zoeken in de termenbron
- De gebruiker voert een zoekterm in
- Het systeem zoekt deze term rechtstreeks in het CHT via de
  NDE Termennetwerk GraphQL API
- Bij een match worden de gevonden termen en hun `broader`-relaties getoond

### b. Heuristische verbreding (zonder AI)
- Als er geen exacte match is, probeert het systeem automatisch
  bredere zoekingangen
- Dit gebeurt nu vooral op **materiaalniveau**
  (bijv. `orgelmetaal` → `metaal`)
- Deze stap is bewust eenvoudig en transparant gehouden

### c. AI-ondersteunde reflectie (optioneel)
- De gebruiker kan ervoor kiezen een **lokale LLM** te raadplegen
- De AI analyseert de oorspronkelijke invoer en:
  - suggereert alternatieve zoekingangen
  - benoemt mogelijke conceptuele tussenniveaus
- De AI **beslist niets zelfstandig** en vervangt geen thesauruslogica

### d. Bewuste ontwerpkeuzes
- De AI heeft **geen directe toegang** tot de termenbron
- De AI wordt **niet getraind** op de termenbron
- Alle zoekacties verlopen via live queries op de termenbron
- Hiermee blijft het systeem:
  - controleerbaar
  - uitlegbaar
  - erfgoedkundig verantwoord

Deze PoC laat expliciet zien:
- waar AI kan helpen (interpretatie van gebruikersinvoer)
- waar AI tekortschiet (kennen van thesaurusstructuren)
- waarom een gecombineerde aanpak nodig is

---

## 3. Vereisten voor verdere ontwikkeling met AI

De AI-functionaliteit in deze PoC maakt gebruik van een **lokale LLM via Ollama**.
Dit is bewust zo opgezet, zodat:

- de AI lokaal draait (geen cloud-API’s)
- er geen data naar externe diensten wordt gestuurd
- de termenbron altijd leidend blijft

Voor het verder ontwikkelen of testen van de AI-ondersteunde stappen is nodig:

1. Installatie van **Ollama**  
   https://ollama.com/

2. Downloaden van een geschikt taalmodel, bijvoorbeeld:
   ```bash
   ollama pull gemma:2b
   ```

3. Ollama moet actief zijn tijdens het draaien van het script  
   (standaard beschikbaar op `http://localhost:11434`)

Zonder Ollama werkt het script nog steeds voor:
- exact zoeken in de termenbron
- heuristische verbreding van zoektermen

De AI-stap is **optioneel** en bedoeld als aanvullende ondersteuning.

---

## 4. Mogelijke vervolgstappen (op hoofdniveau)

Dit project is bewust gepauzeerd op een logisch evaluatiemoment.
Vanuit de huidige PoC zijn de volgende vervolgstappen denkbaar:

### 1. Van reflectie naar AI-gestuurde zoekstrategie
- De rol van de AI kan verschuiven van:
  *“losse suggesties geven”*
  naar:
  *“zoekingangen voorstellen die automatisch worden getest”*
- De AI fungeert dan als **zoekregisseur**, niet als kennisbron

### 2. Uitbreiding naar meerdere Nederlandse termenbronnen
- Naast CHT kunnen andere bronnen worden toegevoegd (bijv. ART)
- De AI kan helpen bepalen **welke bron relevant is**
- Resultaten kunnen bron-overstijgend worden gepresenteerd

### 3. Bundelen en presenteren van zoekresultaten
- Resultaten uit meerdere zoekingangen kunnen worden samengevoegd
- Eventueel kan AI helpen bij:
  - groeperen
  - ordenen
  - toelichten voor de gebruiker
- De selectie blijft altijd gebaseerd op bestaande termen

### 4. Ontwerp van een gebruikersinterface
- Vertaling van dit script naar een zoekveld in een webomgeving
- Aandacht voor:
  - transparantie (“waarom zie ik deze suggesties?”)
  - vertrouwen
  - keuzevrijheid voor de gebruiker

### 5. Inhoudelijke evaluatie met erfgoedprofessionals
- Testen met realistische zoekvragen
- Bespreken of de AI-suggesties herkenbaar en behulpzaam zijn
- Vaststellen waar menselijke expertise noodzakelijk blijft

---

## Status

Dit project is momenteel **gepauzeerd**.

De code en documentatie zijn bedoeld als:
- denkmodel
- ontwerpexperiment
- startpunt voor verdere verkenning

De PoC is **niet bedoeld als productiecode**, maar als hulpmiddel
om te onderzoeken hoe AI verantwoord kan bijdragen aan
het zoeken in erfgoed-termennetwerken.
