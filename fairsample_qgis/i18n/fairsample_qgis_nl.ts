<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="nl_NL">
<context>
    <name>FairSample</name>
    <message>
        <location filename="../core/audit_fields.py" line="36"/>
        <source>How much a drawn shape must overlap the checked shape to count as the same building. A looser overlap (25 %) counts more buildings as found, so both missed and invented buildings go down and some lights can look better. A stricter overlap (75 %) does the opposite. The report always also shows 25, 50 and 75 %, so you can see how much this matters.</source>
        <translation>Hoeveel een getekende vorm moet overlappen met de gecontroleerde vorm om als hetzelfde gebouw te tellen. Een ruimere overlap (25 %) telt meer gebouwen als gevonden, zodat zowel gemiste als verzonnen gebouwen afnemen en sommige lichten er beter uit kunnen zien. Een strengere overlap (75 %) doet het tegenovergestelde. Het rapport toont altijd ook 25, 50 en 75 %, zodat u ziet hoeveel dit uitmaakt.</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="42"/>
        <source>Names of the two columns in your labels file that hold the dataset's class and the checked class of each place. Change them only if your file does not use the standard names (map_label, ref_label).</source>
        <translation>Namen van de twee kolommen in uw labelbestand met de klasse van de dataset en de gecontroleerde klasse van elke plek. Wijzig ze alleen als uw bestand niet de standaardnamen gebruikt (map_label, ref_label).</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="46"/>
        <source>Choose 'around the sample' if the PC runs out of memory: only the parts of the dataset and the reference near the sampled places are read.</source>
        <translation>Kies 'rond de steekproef' als de pc te weinig geheugen heeft: alleen de delen van de dataset en de referentie bij de bemonsterde plekken worden gelezen.</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="49"/>
        <source>Around the whole area</source>
        <translation>Rond het hele gebied</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="50"/>
        <source>Around the sample only</source>
        <translation>Alleen rond de steekproef</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="29"/>
        <source>These numbers are an estimate from your settings. The exact figures come from the library once the sample is drawn.</source>
        <translation>Deze aantallen zijn een schatting op basis van uw instellingen. De exacte cijfers komen van de bibliotheek zodra de steekproef is getrokken.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="32"/>
        <source>Give the number of places as a whole number above 0, or choose Recommended.</source>
        <translation>Geef het aantal plekken als geheel getal groter dan 0, of kies Aanbevolen.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="43"/>
        <source>How narrow the margin of error should be for each group. It sets how many places the Recommended size asks for. It also decides when the results call a group 'too few places to say' (grey, not a verdict): the narrower you ask, the more groups end up grey. It never changes a measured value.</source>
        <translation>Hoe smal de foutmarge voor elke groep moet zijn. Ze bepaalt hoeveel plekken de aanbevolen grootte vraagt. Ze bepaalt ook wanneer de resultaten een groep 'te weinig plekken om te oordelen' noemen (grijs, geen oordeel): hoe smaller u vraagt, hoe meer groepen grijs worden. Ze verandert nooit een gemeten waarde.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="49"/>
        <source>A guess, used only to work out how many places to check. The intervals in the results are measured from your checked places and do not use it.</source>
        <translation>Een gok, alleen gebruikt om te berekenen hoeveel plekken u moet controleren. De intervallen in de resultaten worden gemeten aan de hand van uw gecontroleerde plekken en gebruiken haar niet.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="52"/>
        <source>With one guess for every group, 'Optimal allocation (Neyman)' gives the same split as 'In proportion to their size'; this guess does not make it better. The guess still sets the Recommended number of places.</source>
        <translation>Met één gok voor alle groepen geeft 'Optimale verdeling (Neyman)' dezelfde verdeling als 'Naar verhouding van hun grootte'; deze gok maakt haar niet beter. Ze bepaalt wel het aanbevolen aantal plekken.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="76"/>
        <source>Reserve places are a share of each group's sample between 0 and 100 %.</source>
        <translation>Reserveplekken zijn een aandeel van de steekproef van elke groep, tussen 0 en 100 %.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="78"/>
        <source>With reserve places, each group's places are drawn in a random order instead of being spread out over the area. Use them when field teams may not reach some places (unsafe, private, flooded). A place that cannot be reached is then replaced by the next reserve place of its group, strictly in order. 0 % means no reserve places.</source>
        <translation>Met reserveplekken worden de plekken van elke groep in een willekeurige volgorde getrokken in plaats van over het gebied gespreid. Gebruik ze als veldteams sommige plekken misschien niet bereiken (onveilig, privé, overstroomd). Een plek die niet bereikbaar is, wordt dan vervangen door de volgende reserveplek van de groep, strikt op volgorde. 0 % betekent geen reserveplekken.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="25"/>
        <source>Same number for every group</source>
        <translation>Evenveel voor elke groep</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="26"/>
        <source>In proportion to their size</source>
        <translation>Naar verhouding van hun grootte</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="27"/>
        <source>Optimal allocation (Neyman)</source>
        <translation>Optimale verdeling (Neyman)</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="32"/>
        <source>Results from a training sample can't be used to report accuracy.</source>
        <translation>Resultaten van een trainingssteekproef kunnen niet worden gebruikt om de nauwkeurigheid te rapporteren.</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="34"/>
        <source>Give the size of one place in metres (a number above 0).</source>
        <translation>Geef de grootte van één plek in meters (een getal groter dan 0).</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="49"/>
        <source>Only fill this in if your dataset is not in the list. Say what it was made from (for example vhr_imagery or google_open_buildings_v3). FairSample then warns if a group layer was made from the same source. This can only add warnings, never remove one.</source>
        <translation>Vul dit alleen in als uw dataset niet in de lijst staat. Geef aan waarvan hij is gemaakt (bijvoorbeeld vhr_imagery of google_open_buildings_v3). FairSample waarschuwt dan als een groepslaag van dezelfde bron is gemaakt. Dit kan alleen waarschuwingen toevoegen, nooit weghalen.</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="26"/>
        <source>Buildings</source>
        <translation>Gebouwen</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="26"/>
        <source>Land cover</source>
        <translation>Landbedekking</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="27"/>
        <source>Damage</source>
        <translation>Schade</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="28"/>
        <source>To check accuracy</source>
        <translation>Om de nauwkeurigheid te controleren</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="29"/>
        <source>To collect training data</source>
        <translation>Om trainingsdata te verzamelen</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="30"/>
        <source>Small</source>
        <translation>Klein</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="30"/>
        <source>Standard</source>
        <translation>Standaard</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="30"/>
        <source>Large</source>
        <translation>Groot</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="119"/>
        <source>The sample's settings file has no CRS or tile size. Run the design again.</source>
        <translation>Het instellingenbestand van de steekproef heeft geen CRS of plekgrootte. Voer het ontwerp opnieuw uit.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="187"/>
        <source>The outlines file has no CRS.</source>
        <translation>Het omtrekkenbestand heeft geen CRS.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="260"/>
        <source>Drawing outlines is for the Buildings audit only.</source>
        <translation>Omtrekken tekenen is alleen voor de audit van Gebouwen.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="264"/>
        <source>Run the design first to get the places to draw in.</source>
        <translation>Voer eerst het ontwerp uit om de plekken te krijgen waarin u tekent.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="275"/>
        <source>The saved labelling is for another kind of audit. Move inputs/labelling.json out of the study folder to start again.</source>
        <translation>Het opgeslagen labelwerk hoort bij een ander soort audit. Verplaats inputs/labelling.json uit de studiemap om opnieuw te beginnen.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="395"/>
        <source>The labels file is open in another program (often Excel). Close it and save again.</source>
        <translation>Het labelbestand is geopend in een ander programma (vaak Excel). Sluit het en sla opnieuw op.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="431"/>
        <source>Your reference file has no CRS.</source>
        <translation>Uw referentiebestand heeft geen CRS.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="529"/>
        <source>Your outlines are copied into the study. Draw the buildings in the %1 places still to label on the Label step, then run the audit again.</source>
        <translation>Uw contouren zijn naar de studie gekopieerd. Teken de gebouwen in de %1 plaatsen die nog gelabeld moeten worden bij de stap Labelen en voer de audit daarna opnieuw uit.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="113"/>
        <source>The sample was not found. Run the design first.</source>
        <translation>De steekproef is niet gevonden. Voer eerst het ontwerp uit.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="116"/>
        <source>The sample's settings file could not be read. Run the design again.</source>
        <translation>Het instellingenbestand van de steekproef kon niet worden gelezen. Voer het ontwerp opnieuw uit.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="135"/>
        <source>The sample file could not be read. Run the design again.</source>
        <translation>Het steekproefbestand kon niet worden gelezen. Voer het ontwerp opnieuw uit.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="177"/>
        <source>The outlines file is open in another program. Close it and try again.</source>
        <translation>Het omtrekkenbestand is geopend in een ander programma. Sluit het en probeer opnieuw.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="233"/>
        <source>No outline is inside this place yet. Draw the buildings, or press 'No buildings here'.</source>
        <translation>Er ligt nog geen omtrek in deze plek. Teken de gebouwen, of druk op 'Hier geen gebouwen'.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="356"/>
        <source>Places not finished yet: %1. Finish them, or mark them 'No buildings here'.</source>
        <translation>Plekken nog niet klaar: %1. Rond ze af, of markeer ze als 'Hier geen gebouwen'.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="428"/>
        <source>Your reference file could not be read.</source>
        <translation>Uw referentiebestand kon niet worden gelezen.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="474"/>
        <source>Drawing the missing places is for the Buildings audit only.</source>
        <translation>De ontbrekende plaatsen tekenen kan alleen bij de audit van Gebouwen.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="482"/>
        <source>This study's reference does not cover only some places, so there is nothing to add.</source>
        <translation>De referentie van deze studie dekt niet maar een deel van de plaatsen, dus er is niets toe te voegen.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="489"/>
        <source>The groups of this study are counted from your reference, so changing the reference would change the sample. Add the missing buildings to your own reference file instead, then set the reference to 'The whole area'.</source>
        <translation>De groepen van deze studie worden geteld uit uw referentie, dus een andere referentie zou de steekproef veranderen. Voeg de ontbrekende gebouwen liever toe aan uw eigen referentiebestand en zet de referentie daarna op 'Het hele gebied'.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="496"/>
        <source>The study already has outlines drawn in FairSample (inputs/reference_buildings.gpkg). Move that file out of the study folder first, so nothing drawn is lost.</source>
        <translation>De studie heeft al contouren die in FairSample zijn getekend (inputs/reference_buildings.gpkg). Verplaats dat bestand eerst uit de studiemap, zodat er niets getekends verloren gaat.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="506"/>
        <source>These results are from another sample. Run the audit again first.</source>
        <translation>Deze resultaten horen bij een andere steekproef. Voer eerst de audit opnieuw uit.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="240"/>
        <source>This place has %1 outline(s). Delete them first, or press 'Mark place done'.</source>
        <translation>Deze plek heeft %1 omtrek(ken). Verwijder ze eerst, of druk op 'Plek als klaar markeren'.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="56"/>
        <source>Every labelled place is marked "Can't tell", so there is nothing to check. Label at least some places on the Label step, with other imagery if needed.</source>
        <translation>Elke gelabelde plek is gemarkeerd als "Kan ik niet zeggen", dus er valt niets te controleren. Label ten minste enkele plekken bij de stap 'Labels', zo nodig met andere beelden.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="101"/>
        <source>This kind of audit has no place-by-place labels.</source>
        <translation>Dit soort audit heeft geen labels per plek.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="94"/>
        <source>For Buildings the checked reference is the outlines of the buildings you draw in each place, not a class. Place-by-place class labels do not apply.</source>
        <translation>Voor Gebouwen is de gecontroleerde referentie de omtrek van de gebouwen die u in elke plek tekent, geen klasse. Klassenlabels per plek zijn niet van toepassing.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="98"/>
        <source>For Land cover you give a class to each of the points in every place (the point grid), not one class per place. Place-by-place class buttons do not apply.</source>
        <translation>Voor Landbedekking geeft u een klasse aan elk van de punten in elke plek (het puntenraster), niet één klasse per plek. Klassenknoppen per plek zijn niet van toepassing.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="568"/>
        <source>Label the sampled places on the Label step (or load labels made elsewhere) first.</source>
        <translation>Label eerst de getrokken plekken bij de stap 'Labels' (of laad elders gemaakte labels).</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="153"/>
        <source>The sample file has no usable 'unit_id' column.</source>
        <translation>Het steekproefbestand heeft geen bruikbare kolom 'unit_id'.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="156"/>
        <source>The sample file lists a place more than once.</source>
        <translation>Het steekproefbestand vermeldt een plek meer dan één keer.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="485"/>
        <source>Give the list of classes first (at least two) under 'Dataset and reference', then come back to label.</source>
        <translation>Geef eerst de lijst met klassen (minstens twee) onder 'Dataset en referentie', en kom dan terug om te labelen.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="641"/>
        <source>Some labels are not in the class list.</source>
        <translation>Sommige labels staan niet in de klassenlijst.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="644"/>
        <source>Nothing is labelled yet.</source>
        <translation>Er is nog niets gelabeld.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="145"/>
        <source>The sample file was not found. Run the design first.</source>
        <translation>Het steekproefbestand is niet gevonden. Voer eerst het ontwerp uit.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="148"/>
        <source>The sample file is open in another program (often Excel). Close it and try again.</source>
        <translation>Het steekproefbestand is geopend in een ander programma (vaak Excel). Sluit het en probeer opnieuw.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="199"/>
        <source>The reserve places file is open in another program (often Excel). Close it and try again.</source>
        <translation>Het bestand met reserveplekken is geopend in een ander programma (vaak Excel). Sluit het en probeer het opnieuw.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="203"/>
        <source>The reserve places file could not be read. Run the design again.</source>
        <translation>Het bestand met reserveplekken kon niet worden gelezen. Voer het ontwerp opnieuw uit.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="431"/>
        <source>No place to save the labelling.</source>
        <translation>Er is geen plek om het labelwerk op te slaan.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="467"/>
        <source>The saved labelling has places that are not in this sample (the design was probably drawn again). Move inputs/labelling.json out of the study folder to start again.</source>
        <translation>Het opgeslagen labelwerk bevat plekken die niet in deze steekproef zitten (het ontwerp is waarschijnlijk opnieuw getrokken). Verplaats inputs/labelling.json uit de studiemap om opnieuw te beginnen.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="571"/>
        <source>Places with no class yet: %1. Give every place a class on the Label step.</source>
        <translation>Plekken nog zonder klasse: %1. Geef elke plek een klasse bij de stap 'Labels'.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="444"/>
        <source>The labelling file is open in another program. Close it and try again.</source>
        <translation>Het labelwerkbestand is geopend in een ander programma. Sluit het en probeer opnieuw.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="458"/>
        <source>The saved labelling could not be read. Move inputs/labelling.json out of the study folder to start again.</source>
        <translation>Het opgeslagen labelwerk kon niet worden gelezen. Verplaats inputs/labelling.json uit de studiemap om opnieuw te beginnen.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="494"/>
        <source>Some saved labels use classes that are no longer in the study's list: %1.</source>
        <translation>Sommige opgeslagen labels gebruiken klassen die niet meer in de lijst van de studie staan: %1.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="556"/>
        <source>The labels file could not be found: %1. Load it again under 'Labels made elsewhere'.</source>
        <translation>Het labelbestand is niet gevonden: %1. Laad het opnieuw onder 'Elders gemaakte labels'.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="613"/>
        <source>The dataset's class of the sampled places could not be read: %1</source>
        <translation>De klasse van de dataset voor de getrokken plekken kon niet worden gelezen: %1</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="345"/>
        <source>Place %1 is not in the sample. Places cannot be added after the draw.</source>
        <translation>Plek %1 zit niet in de steekproef. Na de trekking kunnen geen plekken worden toegevoegd.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="395"/>
        <source>'%1' is not one of this study's classes.</source>
        <translation>'%1' is geen van de klassen van deze studie.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="651"/>
        <source>Labelled places with no dataset class: %1. The dataset has nothing there (a dataset of building outlines, for example, leaves most ground empty). Choose what 'Ground the dataset leaves empty counts as', then save again.</source>
        <translation>Gelabelde plekken zonder klasse van de dataset: %1. De dataset heeft daar niets (een dataset met gebouwomtrekken laat bijvoorbeeld de meeste grond leeg). Kies 'Grond die de dataset leeg laat telt als' en sla opnieuw op.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="324"/>
        <source>Reserve place %1 of this group is already labelled. Clear it first, then change this place.</source>
        <translation>Reserveplek %1 van deze groep heeft al een label. Wis dat eerst en wijzig daarna deze plek.</translation>
    </message>
    <message>
        <location filename="../core/freshness.py" line="23"/>
        <source>FairSample was updated after QGIS loaded it (loaded {loaded}, installed {disk}). This run would use the old version. Restart QGIS to use the new one.</source>
        <translation>FairSample is bijgewerkt nadat QGIS het had geladen (geladen {loaded}, geïnstalleerd {disk}). Deze run zou de oude versie gebruiken. Start QGIS opnieuw om de nieuwe te gebruiken.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="41"/>
        <source>The sample needs at least one way to split the area. Keep at least one group set to 'Sampling and results'.</source>
        <translation>De steekproef heeft minstens één manier nodig om het gebied te verdelen. Houd minstens één groep op 'Steekproef en resultaten'.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="300"/>
        <source>A place belongs to</source>
        <translation>Een plek behoort tot</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="301"/>
        <source>Only if the layer was made from another dataset or model (for example google_open_buildings_v3). FairSample then warns if it is too close to the dataset you audit. This can only add warnings.</source>
        <translation>Alleen als de laag is gemaakt van een andere dataset of een ander model (bijvoorbeeld google_open_buildings_v3). FairSample waarschuwt dan als ze te dicht bij de dataset ligt die u auditeert. Dit kan alleen waarschuwingen toevoegen.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="305"/>
        <source>Your settings file sets strata.min_units to {n}. That number decides which groups are merged and overrides this one. Change or remove it in the settings file.</source>
        <translation>Uw instellingenbestand zet strata.min_units op {n}. Dat getal bepaalt welke groepen worden samengevoegd en vervangt dit getal. Wijzig of verwijder het in het instellingenbestand.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="308"/>
        <source>Give the smallest group size as a whole number, 1 or more.</source>
        <translation>Geef de kleinste groepsgrootte als geheel getal, 1 of meer.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="40"/>
        <source>Sampling and results</source>
        <translation>Steekproef en resultaten</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="40"/>
        <source>Results only</source>
        <translation>Alleen resultaten</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="34"/>
        <source>no clear gap</source>
        <translation>geen duidelijk verschil</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="35"/>
        <source>possible gap</source>
        <translation>mogelijk verschil</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="36"/>
        <source>clear gap</source>
        <translation>duidelijk verschil</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="37"/>
        <source>not enough data</source>
        <translation>te weinig gegevens</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="38"/>
        <source>see technical report</source>
        <translation>zie het technische rapport</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="43"/>
        <source>No clear gap: within {pp} points of the best group, or the difference cannot be told apart from chance.</source>
        <translation>Geen duidelijk verschil: binnen {pp} punten van de beste groep, of het verschil is niet van toeval te onderscheiden.</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="45"/>
        <source>Possible gap: {pp} points or more worse than the best group, but not certain. More samples would tell.</source>
        <translation>Mogelijk verschil: {pp} punten of meer slechter dan de beste groep, maar niet zeker. Meer steekproefplekken zouden dat duidelijk maken.</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="47"/>
        <source>Clear gap: worse than the best group, and the 95 % interval on the difference excludes zero.</source>
        <translation>Duidelijk verschil: slechter dan de beste groep, en het 95 %-interval van het verschil sluit nul uit.</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="49"/>
        <source>Not enough data: too few places to tell. This is not the same as low accuracy.</source>
        <translation>Te weinig gegevens: te weinig plekken om te oordelen. Dit is niet hetzelfde als een lage nauwkeurigheid.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="137"/>
        <source>List the dataset's classes (press 'Read classes from the dataset').</source>
        <translation>Geef de klassen van de dataset (druk op 'Klassen uit de dataset lezen').</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="141"/>
        <source>Every class needs a name.</source>
        <translation>Elke klasse heeft een naam nodig.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="97"/>
        <source>Choose the dataset you want to audit first.</source>
        <translation>Kies eerst de dataset die u wilt auditen.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="148"/>
        <source>Every class needs the dataset's value (a number).</source>
        <translation>Elke klasse heeft de waarde van de dataset nodig (een getal).</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="239"/>
        <source>The dataset does not cover the whole study area (%1% of it is outside the dataset). Places drawn there have no dataset class, so the audit will refuse them. Use a dataset that covers the whole study area, or a smaller study area, before you run the design.</source>
        <translation>De dataset dekt niet het hele studiegebied (%1% ervan ligt buiten de dataset). Plekken die daar getrokken worden hebben geen klasse van de dataset, dus de audit weigert ze. Gebruik een dataset die het hele studiegebied dekt, of een kleiner studiegebied, voordat u het ontwerp uitvoert.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="104"/>
        <source>Choose the field with the dataset's class first.</source>
        <translation>Kies eerst het veld met de klasse van de dataset.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="144"/>
        <source>Each class name may be used once: %1</source>
        <translation>Elke klassenaam mag maar één keer voorkomen: %1</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="152"/>
        <source>Each dataset value may be used once: %1</source>
        <translation>Elke waarde van de dataset mag maar één keer voorkomen: %1</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="122"/>
        <source>The field has more than %1 different values, so it does not look like a class field.</source>
        <translation>Het veld heeft meer dan %1 verschillende waarden, dus het lijkt geen klassenveld.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="130"/>
        <source>The dataset's classes could not be read: %1</source>
        <translation>De klassen van de dataset konden niet worden gelezen: %1</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="67"/>
        <source>The dataset has more than %1 different values, so it does not look like a dataset of classes.</source>
        <translation>De dataset heeft meer dan %1 verschillende waarden, dus het lijkt geen dataset van klassen.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="77"/>
        <source>Choose how the dataset's class of a place is read.</source>
        <translation>Kies hoe de klasse van de dataset op een plek wordt gelezen.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="137"/>
        <source>Choose the dataset you want to audit first (under 'Dataset and reference').</source>
        <translation>Kies eerst de dataset die u wilt auditen (onder 'Dataset en referentie').</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="161"/>
        <source>Run the design first to get the places to label.</source>
        <translation>Voer eerst het ontwerp uit om de te labelen plekken te krijgen.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="85"/>
        <source>The settings file is open in another program. Close it and try again.</source>
        <translation>Het instellingenbestand is geopend in een ander programma. Sluit het en probeer het opnieuw.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="146"/>
        <source>The dataset is a raster: give the dataset value of each class under 'Classes' on the Product step first.</source>
        <translation>De dataset is een raster: geef eerst de waarde van de dataset voor elke klasse onder 'Klassen' bij de stap 'Product'.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="151"/>
        <source>Choose the field with the dataset's class under 'Classes' on the Product step.</source>
        <translation>Kies het veld met de klasse van de dataset onder 'Klassen' bij de stap 'Product'.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="140"/>
        <source>The dataset file could not be found: %1</source>
        <translation>Het datasetbestand is niet gevonden: %1</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="155"/>
        <source>The dataset has no field '%1'. Choose the field that holds its class.</source>
        <translation>De dataset heeft geen veld '%1'. Kies het veld dat de klasse bevat.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="192"/>
        <source>Places with no value in the dataset: %1 (for example unit_id %2). The dataset does not reach them. Use a dataset that covers the whole study area, then run the design again. If the dataset leaves this ground empty on purpose, choose what 'Ground the dataset leaves empty counts as' on the Label step.</source>
        <translation>Plekken zonder waarde in de dataset: %1 (bijvoorbeeld unit_id %2). De dataset reikt niet tot daar. Gebruik een dataset die het hele studiegebied dekt en voer het ontwerp opnieuw uit. Laat de dataset die grond met opzet leeg, kies dan 'Grond die de dataset leeg laat telt als' bij de stap 'Labels'.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="116"/>
        <source>This place has no points.</source>
        <translation>Deze plek heeft geen punten.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="118"/>
        <source>Every point needs one of the study's classes first.</source>
        <translation>Elk punt heeft eerst een van de klassen van de studie nodig.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="285"/>
        <source>The point grid is for the Land cover audit only.</source>
        <translation>Het puntenraster is alleen voor de audit van Landbedekking.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="340"/>
        <source>No place is complete yet.</source>
        <translation>Er is nog geen plek compleet.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="143"/>
        <source>The points file is open in another program. Close it and try again.</source>
        <translation>Het puntenbestand is geopend in een ander programma. Sluit het en probeer opnieuw.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="155"/>
        <source>The points file could not be read.</source>
        <translation>Het puntenbestand kon niet worden gelezen.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="346"/>
        <source>%1 finished places have no dataset shares.</source>
        <translation>%1 afgeronde plekken hebben geen datasetaandelen.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="421"/>
        <source>Places not finished yet: %1. Give every point of every place a class.</source>
        <translation>Plekken nog niet klaar: %1. Geef elk punt van elke plek een klasse.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="39"/>
        <source>Choose the FairSample offline pack</source>
        <translation>Kies het offline-pakket van FairSample</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="47"/>
        <source>FairSample: installation</source>
        <translation>FairSample: installatie</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="56"/>
        <source>Install missing packages</source>
        <translation>Ontbrekende pakketten installeren</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="59"/>
        <source>Install from file...</source>
        <translation>Installeren vanuit bestand...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="60"/>
        <source>For PCs without internet: choose the FairSample offline pack (.zip).</source>
        <translation>Voor pc's zonder internet: kies het offline-pakket van FairSample (.zip).</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="73"/>
        <source>Everything FairSample needs is installed.</source>
        <translation>Alles wat FairSample nodig heeft is geïnstalleerd.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="74"/>
        <source>FairSample needs a few extra packages. They go into a folder in your QGIS profile; nothing else on your PC changes.</source>
        <translation>FairSample heeft een paar extra pakketten nodig. Ze komen in een map in uw QGIS-profiel; verder verandert er niets op uw pc.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="77"/>
        <source>Folder: {folder}</source>
        <translation>Map: {folder}</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="52"/>
        <source>FairSample: check installation</source>
        <translation>FairSample: installatie controleren</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="58"/>
        <source>Checking ...</source>
        <translation>Bezig met controleren ...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="64"/>
        <source>Check again</source>
        <translation>Opnieuw controleren</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="66"/>
        <source>Copy report for support</source>
        <translation>Rapport kopiëren voor ondersteuning</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="89"/>
        <source>Checking ... this can take up to a minute.</source>
        <translation>Bezig met controleren ... dit kan tot een minuut duren.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="113"/>
        <source>The check did not finish. Use Check again.</source>
        <translation>De controle is niet voltooid. Gebruik Opnieuw controleren.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="135"/>
        <source>Report copied.</source>
        <translation>Rapport gekopieerd.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="119"/>
        <source>Everything FairSample needs is installed and working.</source>
        <translation>Alles wat FairSample nodig heeft is geïnstalleerd en werkt.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="115"/>
        <source>{n} problem(s) found. Suggested: {actions}.</source>
        <translation>{n} probleem/problemen gevonden. Suggestie: {actions}.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="22"/>
        <source>Reinstall</source>
        <translation>Opnieuw installeren</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="23"/>
        <source>Download and install rasterio and the FairSample library again into the plugin's own folder.</source>
        <translation>Downloadt en installeert rasterio en de FairSample-bibliotheek opnieuw in de eigen map van de plug-in.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="27"/>
        <source>For PCs without internet: choose the FairSample offline pack (.zip). Nothing is downloaded.</source>
        <translation>Voor pc's zonder internet: kies het offline-pakket van FairSample (.zip). Er wordt niets gedownload.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="46"/>
        <source>rasterio</source>
        <translation>rasterio</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="47"/>
        <source>the FairSample library</source>
        <translation>de FairSample-bibliotheek</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="51"/>
        <source>This downloads again into the plugin's own folder: %1. Nothing else on your PC changes. Continue?</source>
        <translation>Dit downloadt opnieuw naar de eigen map van de plugin: %1. Verder verandert er niets op uw pc. Doorgaan?</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="53"/>
        <source> and </source>
        <translation> en </translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="26"/>
        <source>FairSample: download the dataset</source>
        <translation>FairSample: de dataset downloaden</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="29"/>
        <source>FairSample downloads only the tiles over your area and keeps the buildings in it. Check the size before you start.</source>
        <translation>FairSample downloadt alleen de tegels boven uw gebied en houdt de gebouwen daarin. Controleer de grootte voordat u begint.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="39"/>
        <source>Dataset</source>
        <translation>Dataset</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="57"/>
        <source>Download</source>
        <translation>Downloaden</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="60"/>
        <source>Cancel</source>
        <translation>Annuleren</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="74"/>
        <source>Checking the size of the download...</source>
        <translation>De grootte van de download wordt gecontroleerd...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="108"/>
        <source>Downloading...</source>
        <translation>Bezig met downloaden...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="131"/>
        <source>Cancelling...</source>
        <translation>Bezig met annuleren...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="92"/>
        <source>Release: {release}&lt;br&gt;Size: {size} in {n} tile(s)&lt;br&gt;Licence: {licence}&lt;br&gt;Credit: {attr}</source>
        <translation>Versie: {release}&lt;br&gt;Grootte: {size} in {n} tegel(s)&lt;br&gt;Licentie: {licence}&lt;br&gt;Bron: {attr}</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="97"/>
        <source>Warning: {w}</source>
        <translation>Let op: {w}</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="38"/>
        <source>e.g. Kigali 2026</source>
        <translation>bijv. Kigali 2026</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="41"/>
        <source>e.g. SAM3 roofs Kigali 30 cm</source>
        <translation>bijv. SAM3 daken Kigali 30 cm</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="49"/>
        <source>Study name *</source>
        <translation>Naam van de studie *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="50"/>
        <source>Folder *</source>
        <translation>Map *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="80"/>
        <source>Study folder</source>
        <translation>Studiemap</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="29"/>
        <source>New study: plan where to collect samples</source>
        <translation>Nieuwe studie: plannen waar steekproeven worden verzameld</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="31"/>
        <source>New study: audit an existing dataset</source>
        <translation>Nieuwe studie: een bestaande dataset auditen</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="51"/>
        <source>Name of the dataset the samples are for *</source>
        <translation>Naam van de dataset waarvoor de steekproeven zijn *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="52"/>
        <source>Name of the dataset being audited *</source>
        <translation>Naam van de geauditeerde dataset *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="55"/>
        <source>The samples will be used to audit (or train) this dataset. FairSample uses its name to warn you when the dataset and the groups come from the same data.</source>
        <translation>De steekproeven worden gebruikt om deze dataset te auditen (of te trainen). FairSample gebruikt de naam om u te waarschuwen als de dataset en de groepen uit dezelfde gegevens komen.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="22"/>
        <source>FairSample: notes</source>
        <translation>FairSample: notities</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="31"/>
        <source>A group</source>
        <translation>Een groep</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="32"/>
        <source>A place</source>
        <translation>Een plek</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="42"/>
        <source>Write the note here</source>
        <translation>Schrijf de notitie hier</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="46"/>
        <source>Save note</source>
        <translation>Notitie opslaan</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="48"/>
        <source>Remove note</source>
        <translation>Notitie verwijderen</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="64"/>
        <source>Close</source>
        <translation>Sluiten</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="26"/>
        <source>Notes are for you and your readers. They never change a number or the sample.</source>
        <translation>Notities zijn voor u en uw lezers. Ze veranderen nooit een getal of de steekproef.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="36"/>
        <source>Note on</source>
        <translation>Notitie bij</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="59"/>
        <source>&lt;b&gt;Notes so far&lt;/b&gt;</source>
        <translation>&lt;b&gt;Notities tot nu toe&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="92"/>
        <source>Place number (unit_id)</source>
        <translation>Plaatsnummer (unit_id)</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="125"/>
        <source>Saved the note on {kind} {key}.</source>
        <translation>Notitie opgeslagen bij {kind} {key}.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="72"/>
        <source>Could not read the groups: {error}</source>
        <translation>De groepen konden niet worden gelezen: {error}</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Area</source>
        <translation>Gebied</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Product</source>
        <translation>Product</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Groups</source>
        <translation>Groepen</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Size</source>
        <translation>Omvang</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="35"/>
        <source>Sample</source>
        <translation>Steekproef</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="35"/>
        <source>Label</source>
        <translation>Labels</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="35"/>
        <source>Results</source>
        <translation>Resultaten</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="52"/>
        <source>Settings file</source>
        <translation>Instellingenbestand</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="94"/>
        <source>Show</source>
        <translation>Tonen</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="262"/>
        <source>Validate checks the settings; Budget shows how many places to label.</source>
        <translation>Valideren controleert de instellingen; Budget toont hoeveel plekken u moet labelen.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="267"/>
        <source>Validate</source>
        <translation>Valideren</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="268"/>
        <source>Check the settings file. Refusals cannot be overridden.</source>
        <translation>Controleer het instellingenbestand. Weigeringen kunnen niet worden overschreven.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="271"/>
        <source>Budget</source>
        <translation>Budget</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="273"/>
        <source>How many places you will need to label</source>
        <translation>Hoeveel plekken u moet labelen</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="280"/>
        <source>Back</source>
        <translation>Terug</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="281"/>
        <source>Next</source>
        <translation>Volgende</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="284"/>
        <source>Run audit</source>
        <translation>Audit uitvoeren</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="285"/>
        <source>Measure the dataset against the reference (runs in the background; Cancel in the task list)</source>
        <translation>De dataset meten tegen de referentie (draait op de achtergrond; Annuleren in de takenlijst)</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="289"/>
        <source>Run design</source>
        <translation>Ontwerp uitvoeren</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="290"/>
        <source>Draw the sample (runs in the background; Cancel in the task list)</source>
        <translation>De steekproef trekken (draait op de achtergrond; Annuleren in de takenlijst)</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="376"/>
        <source>Working...</source>
        <translation>Bezig...</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="429"/>
        <source>Restart QGIS</source>
        <translation>QGIS opnieuw starten</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="431"/>
        <source>Run anyway</source>
        <translation>Toch uitvoeren</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="507"/>
        <source>Your drawn outlines are filled in as the reference. Choose the dataset you are auditing, then save.</source>
        <translation>Uw getekende omtrekken zijn ingevuld als referentie. Kies de dataset die u auditeert en sla daarna op.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="533"/>
        <source>FairSample</source>
        <translation>FairSample</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="608"/>
        <source>Open study</source>
        <translation>Studie openen</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="623"/>
        <source>How do you want to work with this study?</source>
        <translation>Hoe wilt u met deze studie werken?</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="624"/>
        <source>Audit an existing dataset</source>
        <translation>Een bestaande kaart auditen</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="626"/>
        <source>Plan where to collect samples</source>
        <translation>Plannen waar steekproefgegevens worden verzameld</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="373"/>
        <source>Open a study settings file first.</source>
        <translation>Open eerst een instellingenbestand van een studie.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="480"/>
        <source>Audit</source>
        <translation>Auditen</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="480"/>
        <source>Plan</source>
        <translation>Plannen</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="483"/>
        <source>Switch to Plan mode</source>
        <translation>Overschakelen naar Plannen</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="484"/>
        <source>Switch to Audit mode</source>
        <translation>Overschakelen naar Auditen</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="249"/>
        <source>&lt;b&gt;Step {n}: {name}&lt;/b&gt;&lt;br&gt;Not built yet.</source>
        <translation>&lt;b&gt;Stap {n}: {name}&lt;/b&gt;&lt;br&gt;Nog niet gebouwd.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="79"/>
        <source>Could not open the file: {error}</source>
        <translation>Het bestand kon niet worden geopend: {error}</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="76"/>
        <source>STUDY</source>
        <translation>STUDIE</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="79"/>
        <source>No study open</source>
        <translation>Geen studie geopend</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="92"/>
        <source>Studies</source>
        <translation>Studies</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="98"/>
        <source>Back to the start screen: open or create another study</source>
        <translation>Terug naar het startscherm: een andere studie openen of maken</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="122"/>
        <source>Settings: check installation</source>
        <translation>Instellingen: installatie controleren</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="233"/>
        <source>Step {n} of {total}</source>
        <translation>Stap {n} van {total}</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="253"/>
        <source>{step}: create a sample first.</source>
        <translation>{step}: maak eerst een steekproef.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="25"/>
        <source>&lt;b&gt;Only audit inside these areas (optional)&lt;/b&gt;. Add one row per area, with the reason. With several rows, places inside any of them are kept.</source>
        <translation>&lt;b&gt;Alleen binnen deze gebieden auditen (optioneel)&lt;/b&gt;. Voeg één rij per gebied toe, met de reden. Bij meerdere rijen blijven plekken binnen één van die gebieden behouden.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="28"/>
        <source>&lt;b&gt;Only sample inside these areas (optional)&lt;/b&gt;. Add one row per area, with the reason. With several rows, places inside any of them are kept.</source>
        <translation>&lt;b&gt;Alleen binnen deze gebieden bemonsteren (optioneel)&lt;/b&gt;. Voeg per gebied een rij toe, met de reden. Met meerdere rijen worden plekken binnen een van die gebieden gehouden.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="46"/>
        <source>Where do you want to check the dataset? Choose the area your team will cover.</source>
        <translation>Waar wilt u de dataset controleren? Kies het gebied dat uw team gaat bestrijken.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="51"/>
        <source>A layer in this project</source>
        <translation>Een laag in dit project</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="52"/>
        <source>A file on my computer</source>
        <translation>Een bestand op mijn computer</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="59"/>
        <source>Shapefile, GeoPackage or GeoJSON</source>
        <translation>Shapefile, GeoPackage of GeoJSON</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="69"/>
        <source>Copy files into the study folder (recommended, keeps the study portable)</source>
        <translation>Bestanden naar de studiemap kopiëren (aanbevolen, houdt de studie draagbaar)</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="80"/>
        <source>Add an area to keep...</source>
        <translation>Een te behouden gebied toevoegen...</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="83"/>
        <source>Places outside every area you keep are left out. Marking areas to leave out (for example unsafe places) is not available yet. This is decided before the places are drawn. You cannot add places by hand afterwards.</source>
        <translation>Plekken buiten alle gebieden die u behoudt, worden weggelaten. Gebieden aanwijzen die worden uitgesloten (bijvoorbeeld onveilige plekken) kan nog niet. Dit wordt beslist voordat de plekken worden getrokken. Achteraf kunt u geen plekken met de hand toevoegen.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="90"/>
        <source>Check and save</source>
        <translation>Controleren en opslaan</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="163"/>
        <source>Why only this area? (e.g. 'built-up area 2020', 'project districts')</source>
        <translation>Waarom alleen dit gebied? (bijv. 'bebouwd gebied 2020', 'projectdistricten')</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="165"/>
        <source>Remove</source>
        <translation>Verwijderen</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="198"/>
        <source>Choose the area</source>
        <translation>Gebied kiezen</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="100"/>
        <source>Where do you want to audit the dataset? Choose the area your team will cover.</source>
        <translation>Waar wilt u de dataset auditen? Kies het gebied dat uw team gaat bestrijken.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="102"/>
        <source>Where do you want to collect samples? Choose the area your team will cover.</source>
        <translation>Waar wilt u steekproeven verzamelen? Kies het gebied dat uw team bestrijkt.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="219"/>
        <source>Create or open a study first.</source>
        <translation>Maak of open eerst een studie.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="232"/>
        <source>Note: {note}</source>
        <translation>Opmerking: {note}</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="48"/>
        <source>Zoom to place</source>
        <translation>Inzoomen op plek</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="53"/>
        <source>Start drawing</source>
        <translation>Beginnen met tekenen</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="57"/>
        <source>Mark place done</source>
        <translation>Plek als klaar markeren</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="58"/>
        <source>No buildings here</source>
        <translation>Hier geen gebouwen</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="59"/>
        <source>Can't tell</source>
        <translation>Kan ik niet zeggen</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="63"/>
        <source>Could not reach this place</source>
        <translation>Deze plek was niet bereikbaar</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="64"/>
        <source>The place cannot be visited (unsafe, private, flooded). The next reserve place of its group is added to the end of the list.</source>
        <translation>De plek kan niet worden bezocht (onveilig, privé, overstroomd). De volgende reserveplek van de groep wordt achteraan de lijst toegevoegd.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="71"/>
        <source>Use my outlines as the reference</source>
        <translation>Mijn omtrekken als referentie gebruiken</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="74"/>
        <source>Show my outlines on the map</source>
        <translation>Mijn omtrekken op de kaart tonen</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="75"/>
        <source>Adds the layer 'Buildings you draw' again if it was removed, turns it on and zooms to your outlines</source>
        <translation>Voegt de laag 'Buildings you draw' opnieuw toe als die verwijderd is, zet hem aan en zoomt naar uw omtrekken</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="95"/>
        <source>These outlines are training data: they are saved in the study folder (inputs/reference_buildings.gpkg). Never use them to audit a dataset trained on them.</source>
        <translation>Deze omtrekken zijn trainingsdata: ze zijn opgeslagen in de studiemap (inputs/reference_buildings.gpkg). Gebruik ze nooit om een dataset te auditen die ermee getraind is.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="308"/>
        <source>done</source>
        <translation>klaar</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="308"/>
        <source>no buildings here</source>
        <translation>hier geen gebouwen</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="309"/>
        <source>can't tell</source>
        <translation>kan ik niet zeggen</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="309"/>
        <source>not yet</source>
        <translation>nog niet</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="310"/>
        <source>could not reach</source>
        <translation>niet bereikbaar</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="117"/>
        <source>Audit a dataset against these outlines</source>
        <translation>Een dataset auditen met deze omtrekken</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="118"/>
        <source>Your outlines are saved in the study folder. This opens the study in Audit mode with them as the reference; you then choose the dataset you are auditing.</source>
        <translation>Uw omtrekken zijn opgeslagen in de studiemap. Dit opent de studie in de modus Auditen met deze als referentie; daarna kiest u de dataset die u auditeert.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="183"/>
        <source>The outlines file could not be opened.</source>
        <translation>Het omtrekkenbestand kon niet worden geopend.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="240"/>
        <source>No outlines drawn yet. The layer 'Buildings you draw' is on the map, ready for drawing.</source>
        <translation>Nog geen omtrekken getekend. De laag 'Buildings you draw' staat op de kaart, klaar om te tekenen.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="256"/>
        <source>Stop drawing</source>
        <translation>Stoppen met tekenen</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="389"/>
        <source>Choose the dataset you are auditing under 'Dataset and reference' on the Product step first, then use your outlines as the reference.</source>
        <translation>Kies eerst de dataset die u auditeert onder 'Dataset en referentie' bij de stap 'Product' en gebruik daarna uw omtrekken als referentie.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="394"/>
        <source>Saved: the audit now uses your outlines as the reference.</source>
        <translation>Opgeslagen: de audit gebruikt nu uw omtrekken als referentie.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="141"/>
        <source>Draw the outline of every building you see in each place, then press 'Mark place done'. If there are none, press 'No buildings here'. Keep the dataset's own buildings hidden while you draw. </source>
        <translation>Teken de omtrek van elk gebouw dat u in elke plek ziet en druk dan op 'Plek als klaar markeren'. Zijn er geen, druk dan op 'Hier geen gebouwen'. Houd de gebouwen van de dataset zelf verborgen terwijl u tekent. </translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="268"/>
        <source>The outlines could not be saved. Is the file open in another program?</source>
        <translation>De omtrekken konden niet worden opgeslagen. Is het bestand geopend in een ander programma?</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="238"/>
        <source>Your outlines are on the map in the layer 'Buildings you draw': %1 drawn.</source>
        <translation>Uw omtrekken staan op de kaart in de laag 'Buildings you draw': %1 getekend.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="156"/>
        <source>Drawing outlines is not available: %1</source>
        <translation>Omtrekken tekenen is niet beschikbaar: %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="311"/>
        <source>Place %1 of %2 (unit_id %3): %4</source>
        <translation>Plek %1 van %2 (unit_id %3): %4</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="319"/>
        <source>drawn %1, no buildings %2, can't tell %3, not yet %4 of %5</source>
        <translation>getekend %1, geen gebouwen %2, kan ik niet zeggen %3, nog niet %4 van %5</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="395"/>
        <source>This place is marked as not reached. Its group has no reserve place left, so the audit counts it as missing in its group.</source>
        <translation>Deze plek is gemarkeerd als niet bereikt. De groep heeft geen reserveplek meer, dus de audit telt hem als ontbrekend in zijn groep.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="69"/>
        <source>Next unfinished</source>
        <translation>Volgende onafgemaakte</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="70"/>
        <source>Go to the next place with no class yet or marked "Can't tell".</source>
        <translation>Ga naar de volgende plek zonder klasse of gemarkeerd als "Kan ik niet zeggen".</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="84"/>
        <source>Save a copy of the labels...</source>
        <translation>Een kopie van de labels opslaan...</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="85"/>
        <source>Optional. Run audit writes the labels file itself from your labelling.</source>
        <translation>Optioneel. "Audit uitvoeren" schrijft het labelbestand zelf op basis van uw labels.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="126"/>
        <source>Label each sampled place. Look only at the image; the dataset's own answer is not shown.</source>
        <translation>Label elke bemonsterde plek. Kijk alleen naar het beeld; het eigen antwoord van de dataset wordt niet getoond.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="335"/>
        <source>Save a copy of the labels</source>
        <translation>Een kopie van de labels opslaan</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="388"/>
        <source>Could not reach: %1. Reserve places in use: %2.</source>
        <translation>Niet bereikt: %1. Reserveplekken in gebruik: %2.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="363"/>
        <source>Saved %1 labelled places to %2. Places marked "Can't tell" or not reached are in the file with no class; the audit leaves them out.</source>
        <translation>%1 gelabelde plekken opgeslagen in %2. Plekken gemarkeerd als "Kan ik niet zeggen" of niet bereikt staan zonder klasse in het bestand; de audit laat ze weg.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="368"/>
        <source>The dataset's class is NOT in the file: %1</source>
        <translation>De klasse van de dataset staat NIET in het bestand: %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="382"/>
        <source>(reserve %1 of group %2)</source>
        <translation>(reserve %1 van groep %2)</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="189"/>
        <source>no class yet</source>
        <translation>nog geen klasse</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="398"/>
        <source>This place is marked as not reached. Reserve place %1 of its group was added as place %2 of %3.</source>
        <translation>Deze plek is gemarkeerd als niet bereikt. Reserveplek %1 van de groep is toegevoegd als plek %2 van %3.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="217"/>
        <source>Unfinished: place %1</source>
        <translation>Onafgemaakt: plek %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="205"/>
        <source>done %1, skipped %2, remaining %3 of %4</source>
        <translation>klaar %1, overgeslagen %2, resterend %3 van %4</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="190"/>
        <source>Place %1 of %2 (unit_id %3)</source>
        <translation>Plek %1 van %2 (unit_id %3)</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="124"/>
        <source>Your own layer</source>
        <translation>Uw eigen laag</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="148"/>
        <source>Split the numbers into:</source>
        <translation>De cijfers verdelen naar:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="171"/>
        <source>Advanced</source>
        <translation>Geavanceerd</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="191"/>
        <source>only if it came from another dataset</source>
        <translation>alleen als ze van een andere dataset komt</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="311"/>
        <source>Advanced: smallest group size</source>
        <translation>Geavanceerd: kleinste groepsgrootte</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="61"/>
        <source>Use for:</source>
        <translation>Gebruiken voor:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="127"/>
        <source>Any polygon layer: districts, remoteness, damage, assistance received.</source>
        <translation>Elke polygonenlaag: districten, afgelegenheid, schade, ontvangen hulp.</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="133"/>
        <source>Layer:</source>
        <translation>Laag:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="139"/>
        <source>Field:</source>
        <translation>Veld:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="189"/>
        <source>What was this layer made from?</source>
        <translation>Waarvan is deze laag gemaakt?</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="293"/>
        <source>Which socio-economic or geographic areas do you want to compare?&lt;br&gt;The sample will cover each group fairly, and results are reported per group.</source>
        <translation>Welke sociaal-economische of geografische gebieden wilt u vergelijken?&lt;br&gt;De steekproef bestrijkt elke groep eerlijk en de resultaten worden per groep gerapporteerd.</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="319"/>
        <source>Smallest group size (places); smaller groups are merged</source>
        <translation>Kleinste groepsgrootte (plekken); kleinere groepen worden samengevoegd</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="73"/>
        <source>Detail:</source>
        <translation>Detail:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="53"/>
        <source>How is this group made, and what are its limits?</source>
        <translation>Hoe is deze groep gemaakt en wat zijn de beperkingen?</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="34"/>
        <source>Only needed if you have no reference for the sampled places. With a reference file chosen on the Product step, go straight to Run audit.</source>
        <translation>Alleen nodig als u geen referentie hebt voor de steekproefplekken. Met een referentiebestand gekozen bij de stap 'Product' gaat u meteen naar "Audit uitvoeren".</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="46"/>
        <source>What to show under the places while you label. Choosing one hides the other backgrounds in the list.</source>
        <translation>Wat onder de plekken wordt getoond terwijl u labelt. Als u er een kiest, worden de andere achtergronden in de lijst verborgen.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="52"/>
        <source>For satellite imagery, add it to the project as an XYZ layer (Browser panel: XYZ Tiles, New Connection), then choose it here. Use only imagery whose terms allow your use.</source>
        <translation>Voeg satellietbeelden toe aan het project als XYZ-laag (Browserpaneel: XYZ Tiles, Nieuwe verbinding) en kies ze hier. Gebruik alleen beelden waarvan de voorwaarden uw gebruik toestaan.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="63"/>
        <source>OpenStreetMap is for finding your way. Draw what you see on the imagery, not the OpenStreetMap outlines. If the dataset you audit comes from OpenStreetMap, do not use it here.</source>
        <translation>OpenStreetMap is om de weg te vinden. Teken wat u op de beelden ziet, niet de contouren van OpenStreetMap. Als de dataset die u audit uit OpenStreetMap komt, gebruik het hier dan niet.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="85"/>
        <source>Labels made elsewhere</source>
        <translation>Elders gemaakte labels</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="110"/>
        <source>Column with the dataset's class</source>
        <translation>Kolom met de klasse van de dataset</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="111"/>
        <source>Column with the checked class</source>
        <translation>Kolom met de gecontroleerde klasse</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="117"/>
        <source>Load labels</source>
        <translation>Labels laden</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="140"/>
        <source>Choose file</source>
        <translation>Bestand kiezen</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="204"/>
        <source>None</source>
        <translation>Geen</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="293"/>
        <source>Loading...</source>
        <translation>Laden...</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="322"/>
        <source>The audit will use this file.</source>
        <translation>De audit gebruikt dit bestand.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="44"/>
        <source>Background:</source>
        <translation>Achtergrond:</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="93"/>
        <source>Load the labels you interpreted for the sample tiles. Each row must keep the &lt;i&gt;unit_id&lt;/i&gt; from the sample file.</source>
        <translation>Laad de labels die u voor de steekproefplekken hebt geïnterpreteerd. Elke rij moet de &lt;i&gt;unit_id&lt;/i&gt; uit het steekproefbestand behouden.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="220"/>
        <source>The background could not be added. Check the internet connection, or add your own imagery layer.</source>
        <translation>De achtergrond kon niet worden toegevoegd. Controleer de internetverbinding of voeg uw eigen beeldlaag toe.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="231"/>
        <source>Credit: %1. Keep this credit on screenshots or maps you share.</source>
        <translation>Bron: %1. Houd deze bronvermelding op schermafbeeldingen of kaarten die u deelt.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="289"/>
        <source>Not loaded.</source>
        <translation>Niet geladen.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="89"/>
        <source>Click a point on the map</source>
        <translation>Klik op een punt op de kaart</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="97"/>
        <source>Save labels file...</source>
        <translation>Labelbestand opslaan...</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="346"/>
        <source>in progress</source>
        <translation>bezig</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="405"/>
        <source>The class could not be saved. Is the points file open in another program?</source>
        <translation>De klasse kon niet worden opgeslagen. Is het puntenbestand geopend in een ander programma?</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="530"/>
        <source>Save labels file</source>
        <translation>Labelbestand opslaan</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="132"/>
        <source>Look at each point on the image and give it one class: click the point, then a class button or the class's number key. A place is finished when all its points have a class; if you cannot tell, press "Can't tell" for the whole place. Only the image is shown, not the dataset's own answer.</source>
        <translation>Bekijk elk punt op het beeld en geef het één klasse: klik op het punt en dan op een klassenknop of op de cijfertoets van de klasse. Een plek is klaar als al haar punten een klasse hebben; als u het niet kunt zeggen, druk dan op 'Kan ik niet zeggen' voor de hele plek. Alleen het beeld wordt getoond, niet het eigen antwoord van de dataset.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="179"/>
        <source>The points file could not be opened.</source>
        <translation>Het puntenbestand kon niet worden geopend.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="199"/>
        <source>not set</source>
        <translation>niet ingesteld</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="556"/>
        <source>Saved the class shares of %1 finished places to %2. Places marked "Can't tell" are in the file with no shares; the audit leaves them out. Places not finished are not in the file.</source>
        <translation>Klasse-aandelen van %1 afgeronde plekken opgeslagen in %2. Plekken gemarkeerd als "Kan ik niet zeggen" staan in het bestand zonder aandelen; de audit laat ze weg. Niet afgeronde plekken staan niet in het bestand.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="562"/>
        <source>The dataset's shares are NOT in the file, so the audit cannot use it yet: %1</source>
        <translation>De aandelen van de dataset staan NIET in het bestand, dus de audit kan het nog niet gebruiken: %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="149"/>
        <source>The point grid is not available: %1</source>
        <translation>Het puntenraster is niet beschikbaar: %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="354"/>
        <source>Point %1 of %2: %3 (points with a class: %4)</source>
        <translation>Punt %1 van %2: %3 (punten met een klasse: %4)</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="369"/>
        <source>done %1, can't tell %2, remaining %3 of %4</source>
        <translation>klaar %1, kan ik niet zeggen %2, resterend %3 van %4</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="21"/>
        <source>The dataset's class (read when you run the audit)</source>
        <translation>De klasse van de dataset (gelezen bij het uitvoeren van de audit)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="31"/>
        <source>Field with the dataset's class</source>
        <translation>Veld met de klasse van de dataset</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="34"/>
        <source>At the centre of the place</source>
        <translation>In het midden van de plek</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="35"/>
        <source>Covering most of the place</source>
        <translation>Die het grootste deel van de plek bedekt</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="36"/>
        <source>The dataset's class of a place is</source>
        <translation>De klasse van de dataset op een plek is</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="41"/>
        <source>Ground the dataset leaves empty counts as</source>
        <translation>Grond die de dataset leeg laat telt als</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="71"/>
        <source>(not counted: refuse)</source>
        <translation>(niet meegeteld: weigeren)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="72"/>
        <source>(no class)</source>
        <translation>(geen klasse)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="79"/>
        <source>Choose the dataset under 'Dataset and reference' first.</source>
        <translation>Kies eerst de dataset onder 'Dataset en referentie'.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="82"/>
        <source>The dataset is a raster: the dataset value of each class is set under 'Classes' on the Product step.</source>
        <translation>De dataset is een raster: de waarde van de dataset voor elke klasse staat onder 'Klassen' bij de stap 'Product'.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="86"/>
        <source>Only read when you run the audit, so the dataset's answer is never shown while you label.</source>
        <translation>Alleen gelezen bij het uitvoeren van de audit, dus het antwoord van de dataset wordt nooit getoond terwijl u labelt.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="252"/>
        <source>The class buttons on the Label step follow this order.</source>
        <translation>De klasseknoppen bij de stap 'Labels' volgen deze volgorde.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="57"/>
        <source>I don't have this dataset: download it for my area</source>
        <translation>Ik heb deze dataset niet: download hem voor mijn gebied</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="64"/>
        <source>Name for the report *</source>
        <translation>Naam voor het rapport *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="67"/>
        <source>column name (optional)</source>
        <translation>kolomnaam (optioneel)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="69"/>
        <source>e.g. 0.5</source>
        <translation>bijv. 0.5</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="70"/>
        <source>Confidence column</source>
        <translation>Betrouwbaarheidskolom</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="71"/>
        <source>Minimum confidence</source>
        <translation>Minimale betrouwbaarheid</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="96"/>
        <source>I will draw the buildings in FairSample (Label step)</source>
        <translation>Ik teken de gebouwen in FairSample (stap 'Labels')</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="97"/>
        <source>I have a reference file</source>
        <translation>Ik heb een referentiebestand</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="112"/>
        <source>Checked reference *</source>
        <translation>Gecontroleerde referentie *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="114"/>
        <source>The checked class of each place is given on the Label step: label the sampled places in FairSample, or load labels made elsewhere.</source>
        <translation>De gecontroleerde klasse van elke plek wordt bij de stap 'Labels' gegeven: label de getrokken plekken in FairSample, of laad elders gemaakte labels.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="132"/>
        <source>The whole area</source>
        <translation>Het hele gebied</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="133"/>
        <source>It is complete in some zones only</source>
        <translation>Ze is alleen in sommige zones volledig</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="134"/>
        <source>Only some places, collected where it was convenient</source>
        <translation>Alleen sommige plaatsen, verzameld waar het uitkwam</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="155"/>
        <source>Who made it and when, e.g. 'drawn by the 2025 field team'</source>
        <translation>Wie heeft ze gemaakt en wanneer, bv. 'getekend door het veldteam van 2025'</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="190"/>
        <source>Where is the reference complete?</source>
        <translation>Waar is de referentie volledig?</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="246"/>
        <source>Read classes from the dataset</source>
        <translation>Klassen uit de dataset lezen</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="248"/>
        <source>Add</source>
        <translation>Toevoegen</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="253"/>
        <source>Move up</source>
        <translation>Omhoog</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="256"/>
        <source>Move down</source>
        <translation>Omlaag</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="306"/>
        <source>Choose the dataset first, then press 'Read classes from the dataset'.</source>
        <translation>Kies eerst de dataset en druk dan op 'Klassen uit de dataset lezen'.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="396"/>
        <source>Advanced settings</source>
        <translation>Geavanceerde instellingen</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="436"/>
        <source>Check and save below saves these too.</source>
        <translation>'Controleren en opslaan' hieronder slaat deze ook op.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="604"/>
        <source>Product settings saved.</source>
        <translation>Productinstellingen opgeslagen.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="613"/>
        <source>The confidence limit must be a number, for example 0.5.</source>
        <translation>De betrouwbaarheidsgrens moet een getal zijn, bijvoorbeeld 0.5.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="621"/>
        <source>Checking...</source>
        <translation>Bezig met controleren...</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="50"/>
        <source>&lt;b&gt;Dataset and reference&lt;/b&gt;&lt;br&gt;Which dataset are you auditing, and what is it compared with?</source>
        <translation>&lt;b&gt;Dataset en referentie&lt;/b&gt;&lt;br&gt;Welke dataset auditeert u, en waartegen?</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="130"/>
        <source>Does your reference cover the whole area, or only some places?</source>
        <translation>Dekt uw referentie het hele gebied, of alleen sommige plaatsen?</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="144"/>
        <source>Where is the reference complete? *</source>
        <translation>Waar is de referentie volledig? *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="157"/>
        <source>Describe it for the report *</source>
        <translation>Beschrijf ze voor het rapport *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="175"/>
        <source>Only places wholly inside these zones are sampled and audited. The report says so.</source>
        <translation>Alleen plaatsen die helemaal binnen deze zones liggen, worden bemonsterd en gecontroleerd. Het rapport vermeldt dat.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="177"/>
        <source>No lights: FairSample shows where your reference is, what it shows there, and which sampled places still need it. Draw those in FairSample to get a full audit.</source>
        <translation>Geen stoplichten: FairSample toont waar uw referentie is, wat ze daar laat zien en welke bemonsterde plaatsen ze nog nodig hebben. Teken die in FairSample voor een volledige audit.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="225"/>
        <source>&lt;b&gt;Classes&lt;/b&gt;&lt;br&gt;The classes the dataset uses. You give each sampled place one of them on the Label step.</source>
        <translation>&lt;b&gt;Klassen&lt;/b&gt;&lt;br&gt;De klassen die de dataset gebruikt. Bij de stap 'Labels' geeft u elke getrokken plek een van deze klassen.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="237"/>
        <source>Class</source>
        <translation>Klasse</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="237"/>
        <source>Dataset value</source>
        <translation>Waarde in de dataset</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="309"/>
        <source>The dataset stores each class as a number (its dataset value). Rename a class if you like; keep its value.</source>
        <translation>De dataset slaat elke klasse op als een getal (de waarde in de dataset). Hernoem een klasse als u wilt; houd de waarde.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="312"/>
        <source>The dataset stores the class names in this field. Keep the names as the dataset writes them.</source>
        <translation>De dataset slaat de klassenamen in dit veld op. Houd de namen zoals de dataset ze schrijft.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="412"/>
        <source>How much overlap counts as a match</source>
        <translation>Hoeveel overlap als overeenkomst telt</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="424"/>
        <source>Where to read the dataset and the reference</source>
        <translation>Waar de dataset en de referentie worden gelezen</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="524"/>
        <source>Open or create a study first.</source>
        <translation>Open of maak eerst een studie.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="379"/>
        <source>%1 classes read from the dataset. Check the names, then press Check and save.</source>
        <translation>%1 klassen uit de dataset gelezen. Controleer de namen en druk dan op 'Controleren en opslaan'.</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="19"/>
        <source>outlines of buildings</source>
        <translation>omtrekken van gebouwen</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="20"/>
        <source>a dataset of classes</source>
        <translation>een dataset van klassen</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="21"/>
        <source>damage levels per building</source>
        <translation>schadeniveaus per gebouw</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="47"/>
        <source>What dataset are you checking?</source>
        <translation>Welke dataset controleert u?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="74"/>
        <source>Why are you sampling?</source>
        <translation>Waarom neemt u een steekproef?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="93"/>
        <source>How big is one place to check?</source>
        <translation>Hoe groot is één te controleren plek?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="102"/>
        <source>Custom</source>
        <translation>Aangepast</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="117"/>
        <source>Advanced: random seed, dataset sources, cores</source>
        <translation>Geavanceerd: willekeurige seed, datasetbronnen, kernen</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="130"/>
        <source>New random seed</source>
        <translation>Nieuwe willekeurige seed</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="132"/>
        <source>Seed</source>
        <translation>Seed</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="142"/>
        <source>e.g. vhr_imagery, another_model</source>
        <translation>bijv. vhr_imagery, een_ander_model</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="252"/>
        <source>Advanced: random seed, dataset sources</source>
        <translation>Geavanceerd: willekeurige seed, datasetbronnen</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="139"/>
        <source>What was this dataset made from? (only if not in the list)</source>
        <translation>Waarvan is deze dataset gemaakt? (alleen als ze niet in de lijst staat)</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="156"/>
        <source>Use up to</source>
        <translation>Gebruik maximaal</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="158"/>
        <source>cores</source>
        <translation>kernen</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="205"/>
        <source>What dataset are you auditing?</source>
        <translation>Welke dataset auditeert u?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="207"/>
        <source>What kind of dataset are the samples for?</source>
        <translation>Voor wat voor dataset zijn de steekproeven?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="210"/>
        <source>How big is one place to sample?</source>
        <translation>Hoe groot is één plek om te bemonsteren?</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="65"/>
        <source>&lt;b&gt;Results&lt;/b&gt;</source>
        <translation>&lt;b&gt;Resultaten&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="66"/>
        <source>Open results folder...</source>
        <translation>Resultatenmap openen...</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="72"/>
        <source>No results yet. Run the audit first, or open a results folder.</source>
        <translation>Nog geen resultaten. Voer eerst de audit uit, of open een resultatenmap.</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="78"/>
        <source>Groups by</source>
        <translation>Groepen naar</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="101"/>
        <source>ⓘ What do the colours mean?</source>
        <translation>ⓘ Wat betekenen de kleuren?</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="122"/>
        <source>Show the design on the map</source>
        <translation>Het ontwerp op de kaart tonen</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="123"/>
        <source>Adds all places coloured by group and the sampled places outlined</source>
        <translation>Voegt alle plekken toe, gekleurd per groep, en de bemonsterde plekken omlijnd</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="126"/>
        <source>Full technical report (HTML)</source>
        <translation>Volledig technisch rapport (HTML)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="128"/>
        <source>Notes...</source>
        <translation>Notities...</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="129"/>
        <source>Write notes on a group or a place. Notes never change a number.</source>
        <translation>Schrijf notities bij een groep of een plek. Notities veranderen nooit een getal.</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="132"/>
        <source>Save a copy...</source>
        <translation>Een kopie opslaan...</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="133"/>
        <source>Save the results or the design as CSV or GeoJSON. PDF comes later.</source>
        <translation>Sla de resultaten of het ontwerp op als CSV of GeoJSON. PDF komt later.</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="156"/>
        <source>&lt;b&gt;1. Where the reference is&lt;/b&gt;</source>
        <translation>&lt;b&gt;1. Waar de referentie is&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="163"/>
        <source>&lt;b&gt;2. What it shows there&lt;/b&gt; (not representative; not an estimate)</source>
        <translation>&lt;b&gt;2. Wat ze daar laat zien&lt;/b&gt; (niet representatief; geen schatting)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="178"/>
        <source>Show places to label on the map</source>
        <translation>Toon de te labelen plaatsen op de kaart</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="180"/>
        <source>Draw the missing buildings</source>
        <translation>Teken de ontbrekende gebouwen</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="181"/>
        <source>Copies your outlines into the study and opens the Label step with the places still to label</source>
        <translation>Kopieert uw contouren naar de studie en opent de stap Labelen met de plaatsen die nog gelabeld moeten worden</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="413"/>
        <source>Open results folder</source>
        <translation>Resultatenmap openen</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="170"/>
        <source>&lt;b&gt;3. What is missing for a real audit&lt;/b&gt;</source>
        <translation>&lt;b&gt;3. Wat ontbreekt voor een echte audit&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="375"/>
        <source>Group</source>
        <translation>Groep</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="375"/>
        <source>Share of the area</source>
        <translation>Aandeel van het gebied</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="376"/>
        <source>Places with the reference</source>
        <translation>Plaatsen met de referentie</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="377"/>
        <source>Share of those places</source>
        <translation>Aandeel van die plaatsen</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="387"/>
        <source>Places</source>
        <translation>Plaatsen</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="387"/>
        <source>Missed (omission)</source>
        <translation>Gemist (omissie)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="388"/>
        <source>Extra (commission)</source>
        <translation>Te veel (commissie)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="393"/>
        <source>Sampled</source>
        <translation>Bemonsterd</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="393"/>
        <source>Already there</source>
        <translation>Al aanwezig</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="394"/>
        <source>To label</source>
        <translation>Te labelen</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="436"/>
        <source>Places to label</source>
        <translation>Te labelen plaatsen</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="215"/>
        <source>&lt;b&gt;Results: {name}&lt;/b&gt;</source>
        <translation>&lt;b&gt;Resultaten: {name}&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="267"/>
        <source>&lt;b&gt;Design: {name}&lt;/b&gt;</source>
        <translation>&lt;b&gt;Ontwerp: {name}&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="467"/>
        <source>Could not save</source>
        <translation>Kon niet opslaan</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="469"/>
        <source>Saved {path}</source>
        <translation>{path} opgeslagen</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="286"/>
        <source>Next: on the Label step, label the sampled places, then press Run audit.</source>
        <translation>Volgende: label bij de stap 'Labels' de getrokken plekken en klik dan op "Audit uitvoeren".</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="406"/>
        <source>{n} places</source>
        <translation>{n} plekken</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="335"/>
        <source>Does the dataset work equally well for every group?</source>
        <translation>Werkt de dataset even goed voor elke groep?</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="17"/>
        <source>To change the area, the groups or the number of places, open this study in Plan mode and draw a new sample. Places already labelled will not match it.</source>
        <translation>Om het gebied, de groepen of het aantal plekken te wijzigen, opent u deze studie in de modus Plannen en trekt u een nieuwe steekproef. Plekken die al gelabeld zijn passen dan niet meer.</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="48"/>
        <source>To include an area, add it as a group (or keep only some areas) before the draw. Places cannot be added afterwards.</source>
        <translation>Om een gebied op te nemen, voegt u het toe als groep (of behoudt u alleen sommige gebieden) vóór de trekking. Achteraf kunnen geen plekken worden toegevoegd.</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="56"/>
        <source>Open in Plan mode</source>
        <translation>Openen in modus Plannen</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="96"/>
        <source>Advanced: extra files to save</source>
        <translation>Geavanceerd: extra bestanden om op te slaan</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="119"/>
        <source>Save this choice</source>
        <translation>Deze keuze opslaan</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="190"/>
        <source>A sample already exists</source>
        <translation>Er bestaat al een steekproef</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="196"/>
        <source>Create new</source>
        <translation>Nieuwe maken</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="103"/>
        <source>Also save:</source>
        <translation>Ook opslaan:</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="165"/>
        <source>The sample was drawn with</source>
        <translation>De steekproef is getrokken met</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="25"/>
        <source>Recommended (worked out from your settings)</source>
        <translation>Aanbevolen (berekend uit uw instellingen)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="27"/>
        <source>Our own number</source>
        <translation>Ons eigen aantal</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="80"/>
        <source>Some groups get more (set in the settings file)</source>
        <translation>Sommige groepen krijgen meer (ingesteld in het instellingenbestand)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="89"/>
        <source>Advanced: optimal allocation</source>
        <translation>Geavanceerd: optimale verdeling</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="104"/>
        <source>Show expected numbers</source>
        <translation>Verwachte aantallen tonen</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="105"/>
        <source>An estimate from the saved settings</source>
        <translation>Een schatting op basis van de opgeslagen instellingen</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="130"/>
        <source>Advanced: precision and expected accuracy</source>
        <translation>Geavanceerd: precisie en verwachte nauwkeurigheid</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="181"/>
        <source>Advanced: reserve places</source>
        <translation>Geavanceerd: reserveplekken</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="299"/>
        <source>Working it out...</source>
        <translation>Bezig met berekenen...</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="23"/>
        <source>How many places can your team label?</source>
        <translation>Hoeveel plekken kan uw team labelen?</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="47"/>
        <source>Minutes per place (your estimate)</source>
        <translation>Minuten per plek (uw schatting)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="61"/>
        <source>How should places be shared between groups?</source>
        <translation>Hoe moeten de plekken over de groepen worden verdeeld?</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="139"/>
        <source>Precision wanted per group (plus or minus)</source>
        <translation>Gewenste precisie per groep (plus of min)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="150"/>
        <source>How accurate do you expect the dataset to be? (a guess)</source>
        <translation>Hoe nauwkeurig verwacht u dat de dataset is? (een gok)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="189"/>
        <source>Reserve places per group (share of its sample)</source>
        <translation>Reserveplekken per groep (aandeel van de steekproef)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="282"/>
        <source>Choose your own number to see the time it needs, or use Show expected numbers below.</source>
        <translation>Kies uw eigen aantal om de benodigde tijd te zien, of gebruik hieronder Verwachte aantallen tonen.</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="279"/>
        <source>Your own number: {n}</source>
        <translation>Uw eigen aantal: {n}</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="19"/>
        <source>Find out whether a dataset (for example building footprints from AI) works equally well for different socio-economic or geographic areas.</source>
        <translation>Ga na of een dataset (bijvoorbeeld gebouwcontouren uit AI) even goed werkt voor verschillende sociaal-economische of geografische gebieden.</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="21"/>
        <source>New audit</source>
        <translation>Nieuwe audit</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="23"/>
        <source>Get a list of places to label so every socio-economic or geographic area is covered fairly.</source>
        <translation>Krijg een lijst met te labelen plekken zodat elk sociaal-economisch of geografisch gebied eerlijk wordt bestreken.</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="25"/>
        <source>New plan</source>
        <translation>Nieuw plan</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="38"/>
        <source>&lt;h3&gt;Welcome to FairSample&lt;/h3&gt;What do you want to do?</source>
        <translation>&lt;h3&gt;Welkom bij FairSample&lt;/h3&gt;Wat wilt u doen?</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="58"/>
        <source>Open study...</source>
        <translation>Studie openen...</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="64"/>
        <source>Recent: none yet</source>
        <translation>Recent: nog geen</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="83"/>
        <source>audit</source>
        <translation>audit</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="83"/>
        <source>plan</source>
        <translation>planning</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="88"/>
        <source>Recent:</source>
        <translation>Recent:</translation>
    </message>
</context>
</TS>
