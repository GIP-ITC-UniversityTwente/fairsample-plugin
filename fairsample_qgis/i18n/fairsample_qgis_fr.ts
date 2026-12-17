<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="fr_FR">
<context>
    <name>FairSample</name>
    <message>
        <location filename="../core/audit_fields.py" line="36"/>
        <source>How much a drawn shape must overlap the checked shape to count as the same building. A looser overlap (25 %) counts more buildings as found, so both missed and invented buildings go down and some lights can look better. A stricter overlap (75 %) does the opposite. The report always also shows 25, 50 and 75 %, so you can see how much this matters.</source>
        <translation>Dans quelle mesure une forme dessinée doit chevaucher la forme contrôlée pour compter comme le même bâtiment. Un chevauchement plus souple (25 %) compte plus de bâtiments comme trouvés : les bâtiments manqués et les bâtiments inventés diminuent et certains feux peuvent paraître meilleurs. Un chevauchement plus strict (75 %) fait l'inverse. Le rapport montre toujours aussi 25, 50 et 75 %, pour que vous voyiez l'importance de ce choix.</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="42"/>
        <source>Names of the two columns in your labels file that hold the dataset's class and the checked class of each place. Change them only if your file does not use the standard names (map_label, ref_label).</source>
        <translation>Noms des deux colonnes de votre fichier d'étiquettes qui contiennent la classe du jeu de données et la classe contrôlée de chaque emplacement. Ne les modifiez que si votre fichier n'utilise pas les noms standard (map_label, ref_label).</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="46"/>
        <source>Choose 'around the sample' if the PC runs out of memory: only the parts of the dataset and the reference near the sampled places are read.</source>
        <translation>Choisissez « autour de l'échantillon » si le PC manque de mémoire : seules les parties du jeu de données et de la référence proches des emplacements échantillonnés sont lues.</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="49"/>
        <source>Around the whole area</source>
        <translation>Autour de toute la zone</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="50"/>
        <source>Around the sample only</source>
        <translation>Autour de l'échantillon seulement</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="29"/>
        <source>These numbers are an estimate from your settings. The exact figures come from the library once the sample is drawn.</source>
        <translation>Ces nombres sont une estimation à partir de vos paramètres. Les chiffres exacts viennent de la bibliothèque une fois l'échantillon tiré.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="32"/>
        <source>Give the number of places as a whole number above 0, or choose Recommended.</source>
        <translation>Indiquez le nombre d'emplacements sous forme d'un nombre entier supérieur à 0, ou choisissez Recommandé.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="43"/>
        <source>How narrow the margin of error should be for each group. It sets how many places the Recommended size asks for. It also decides when the results call a group 'too few places to say' (grey, not a verdict): the narrower you ask, the more groups end up grey. It never changes a measured value.</source>
        <translation>Quelle doit être l'étroitesse de la marge d'erreur pour chaque groupe. Elle fixe le nombre d'emplacements demandé par la taille Recommandée. Elle décide aussi quand les résultats déclarent qu'un groupe a « trop peu d'emplacements pour conclure » (gris, pas un verdict) : plus vous demandez étroit, plus il y a de groupes en gris. Elle ne modifie jamais une valeur mesurée.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="49"/>
        <source>A guess, used only to work out how many places to check. The intervals in the results are measured from your checked places and do not use it.</source>
        <translation>Une estimation, utilisée uniquement pour calculer combien d'emplacements contrôler. Les intervalles des résultats sont mesurés à partir de vos emplacements contrôlés et ne l'utilisent pas.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="52"/>
        <source>With one guess for every group, 'Optimal allocation (Neyman)' gives the same split as 'In proportion to their size'; this guess does not make it better. The guess still sets the Recommended number of places.</source>
        <translation>Avec une seule estimation pour tous les groupes, « Répartition optimale (Neyman) » donne la même répartition que « Proportionnelle à leur taille » ; cette estimation ne la rend pas meilleure. Elle fixe quand même le nombre Recommandé d'emplacements.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="76"/>
        <source>Reserve places are a share of each group's sample between 0 and 100 %.</source>
        <translation>Les lieux de réserve sont une part de l'échantillon de chaque groupe, entre 0 et 100 %.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="78"/>
        <source>With reserve places, each group's places are drawn in a random order instead of being spread out over the area. Use them when field teams may not reach some places (unsafe, private, flooded). A place that cannot be reached is then replaced by the next reserve place of its group, strictly in order. 0 % means no reserve places.</source>
        <translation>Avec des lieux de réserve, les lieux de chaque groupe sont tirés dans un ordre aléatoire au lieu d'être répartis sur la zone. Utilisez-les quand les équipes de terrain risquent de ne pas atteindre certains lieux (dangereux, privés, inondés). Un lieu inaccessible est alors remplacé par le lieu de réserve suivant de son groupe, strictement dans l'ordre. 0 % signifie aucun lieu de réserve.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="25"/>
        <source>Same number for every group</source>
        <translation>Le même nombre pour chaque groupe</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="26"/>
        <source>In proportion to their size</source>
        <translation>Proportionnelle à leur taille</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="27"/>
        <source>Optimal allocation (Neyman)</source>
        <translation>Répartition optimale (Neyman)</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="32"/>
        <source>Results from a training sample can't be used to report accuracy.</source>
        <translation>Les résultats d'un échantillon d'entraînement ne peuvent pas servir à rapporter une exactitude.</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="34"/>
        <source>Give the size of one place in metres (a number above 0).</source>
        <translation>Indiquez la taille d'un emplacement en mètres (un nombre supérieur à 0).</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="49"/>
        <source>Only fill this in if your dataset is not in the list. Say what it was made from (for example vhr_imagery or google_open_buildings_v3). FairSample then warns if a group layer was made from the same source. This can only add warnings, never remove one.</source>
        <translation>À remplir seulement si votre jeu de données n'est pas dans la liste. Indiquez de quoi il a été produit (par exemple vhr_imagery ou google_open_buildings_v3). FairSample avertit alors si une couche de groupe a été produite à partir de la même source. Cela ne peut qu'ajouter des avertissements, jamais en supprimer.</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="26"/>
        <source>Buildings</source>
        <translation>Bâtiments</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="26"/>
        <source>Land cover</source>
        <translation>Occupation du sol</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="27"/>
        <source>Damage</source>
        <translation>Dégâts</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="28"/>
        <source>To check accuracy</source>
        <translation>Pour vérifier l'exactitude</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="29"/>
        <source>To collect training data</source>
        <translation>Pour collecter des données d'entraînement</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="30"/>
        <source>Small</source>
        <translation>Petite</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="30"/>
        <source>Standard</source>
        <translation>Standard</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="30"/>
        <source>Large</source>
        <translation>Grande</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="119"/>
        <source>The sample's settings file has no CRS or tile size. Run the design again.</source>
        <translation>Le fichier de paramètres de l'échantillon n'a ni SCR ni taille d'emplacement. Relancez le plan d'échantillonnage.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="187"/>
        <source>The outlines file has no CRS.</source>
        <translation>Le fichier de contours n'a pas de SCR.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="260"/>
        <source>Drawing outlines is for the Buildings audit only.</source>
        <translation>Le dessin de contours ne concerne que l'audit des Bâtiments.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="264"/>
        <source>Run the design first to get the places to draw in.</source>
        <translation>Lancez d'abord le plan d'échantillonnage pour obtenir les emplacements où dessiner.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="275"/>
        <source>The saved labelling is for another kind of audit. Move inputs/labelling.json out of the study folder to start again.</source>
        <translation>L'étiquetage enregistré concerne un autre type d'audit. Déplacez inputs/labelling.json hors du dossier de l'étude pour recommencer.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="395"/>
        <source>The labels file is open in another program (often Excel). Close it and save again.</source>
        <translation>Le fichier d'étiquettes est ouvert dans un autre programme (souvent Excel). Fermez-le et enregistrez à nouveau.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="431"/>
        <source>Your reference file has no CRS.</source>
        <translation>Votre fichier de référence n'a pas de SCR.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="529"/>
        <source>Your outlines are copied into the study. Draw the buildings in the %1 places still to label on the Label step, then run the audit again.</source>
        <translation>Vos contours sont copiés dans l'étude. Dessinez les bâtiments dans les %1 lieux encore à étiqueter à l'étape Étiqueter, puis relancez l'audit.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="113"/>
        <source>The sample was not found. Run the design first.</source>
        <translation>L'échantillon est introuvable. Lancez d'abord le plan d'échantillonnage.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="116"/>
        <source>The sample's settings file could not be read. Run the design again.</source>
        <translation>Le fichier de paramètres de l'échantillon n'a pas pu être lu. Relancez le plan d'échantillonnage.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="135"/>
        <source>The sample file could not be read. Run the design again.</source>
        <translation>Le fichier de l'échantillon n'a pas pu être lu. Relancez le plan d'échantillonnage.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="177"/>
        <source>The outlines file is open in another program. Close it and try again.</source>
        <translation>Le fichier de contours est ouvert dans un autre programme. Fermez-le et réessayez.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="233"/>
        <source>No outline is inside this place yet. Draw the buildings, or press 'No buildings here'.</source>
        <translation>Aucun contour n'est encore dans cet emplacement. Dessinez les bâtiments, ou appuyez sur « Aucun bâtiment ici ».</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="356"/>
        <source>Places not finished yet: %1. Finish them, or mark them 'No buildings here'.</source>
        <translation>Emplacements pas encore terminés : %1. Terminez-les, ou marquez-les « Aucun bâtiment ici ».</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="428"/>
        <source>Your reference file could not be read.</source>
        <translation>Votre fichier de référence n'a pas pu être lu.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="474"/>
        <source>Drawing the missing places is for the Buildings audit only.</source>
        <translation>Dessiner les lieux manquants ne concerne que l'audit Bâtiments.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="482"/>
        <source>This study's reference does not cover only some places, so there is nothing to add.</source>
        <translation>La référence de cette étude ne couvre pas seulement certains lieux, il n'y a donc rien à ajouter.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="489"/>
        <source>The groups of this study are counted from your reference, so changing the reference would change the sample. Add the missing buildings to your own reference file instead, then set the reference to 'The whole area'.</source>
        <translation>Les groupes de cette étude sont comptés à partir de votre référence : changer la référence changerait l'échantillon. Ajoutez plutôt les bâtiments manquants à votre propre fichier de référence, puis réglez la référence sur 'Toute la zone'.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="496"/>
        <source>The study already has outlines drawn in FairSample (inputs/reference_buildings.gpkg). Move that file out of the study folder first, so nothing drawn is lost.</source>
        <translation>L'étude a déjà des contours dessinés dans FairSample (inputs/reference_buildings.gpkg). Déplacez d'abord ce fichier hors du dossier de l'étude, pour ne rien perdre de ce qui a été dessiné.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="506"/>
        <source>These results are from another sample. Run the audit again first.</source>
        <translation>Ces résultats viennent d'un autre échantillon. Relancez d'abord l'audit.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="240"/>
        <source>This place has %1 outline(s). Delete them first, or press 'Mark place done'.</source>
        <translation>Cet emplacement contient %1 contour(s). Supprimez-les d'abord, ou appuyez sur « Marquer l'emplacement comme terminé ».</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="56"/>
        <source>Every labelled place is marked "Can't tell", so there is nothing to check. Label at least some places on the Label step, with other imagery if needed.</source>
        <translation>Chaque emplacement étiqueté est marqué « Impossible à dire », il n'y a donc rien à vérifier. Étiquetez au moins quelques emplacements à l'étape « Étiquettes », avec d'autres images si nécessaire.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="101"/>
        <source>This kind of audit has no place-by-place labels.</source>
        <translation>Ce type d'audit n'a pas d'étiquettes emplacement par emplacement.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="94"/>
        <source>For Buildings the checked reference is the outlines of the buildings you draw in each place, not a class. Place-by-place class labels do not apply.</source>
        <translation>Pour les Bâtiments, la référence contrôlée est constituée des contours des bâtiments que vous dessinez dans chaque emplacement, et non d'une classe. Les étiquettes de classe par emplacement ne s'appliquent pas.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="98"/>
        <source>For Land cover you give a class to each of the points in every place (the point grid), not one class per place. Place-by-place class buttons do not apply.</source>
        <translation>Pour l'Occupation du sol, vous donnez une classe à chacun des points de chaque emplacement (la grille de points), et non une classe par emplacement. Les boutons de classe par emplacement ne s'appliquent pas.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="568"/>
        <source>Label the sampled places on the Label step (or load labels made elsewhere) first.</source>
        <translation>Étiquetez d'abord les emplacements tirés à l'étape « Étiquettes » (ou chargez des étiquettes faites ailleurs).</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="153"/>
        <source>The sample file has no usable 'unit_id' column.</source>
        <translation>Le fichier de l'échantillon n'a pas de colonne « unit_id » utilisable.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="156"/>
        <source>The sample file lists a place more than once.</source>
        <translation>Le fichier de l'échantillon liste un emplacement plus d'une fois.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="485"/>
        <source>Give the list of classes first (at least two) under 'Dataset and reference', then come back to label.</source>
        <translation>Donnez d'abord la liste des classes (au moins deux) sous « Jeu de données et référence », puis revenez étiqueter.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="641"/>
        <source>Some labels are not in the class list.</source>
        <translation>Certaines étiquettes ne figurent pas dans la liste des classes.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="644"/>
        <source>Nothing is labelled yet.</source>
        <translation>Rien n'est encore étiqueté.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="145"/>
        <source>The sample file was not found. Run the design first.</source>
        <translation>Le fichier de l'échantillon est introuvable. Lancez d'abord le plan d'échantillonnage.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="148"/>
        <source>The sample file is open in another program (often Excel). Close it and try again.</source>
        <translation>Le fichier de l'échantillon est ouvert dans un autre programme (souvent Excel). Fermez-le et réessayez.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="199"/>
        <source>The reserve places file is open in another program (often Excel). Close it and try again.</source>
        <translation>Le fichier des lieux de réserve est ouvert dans un autre programme (souvent Excel). Fermez-le et réessayez.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="203"/>
        <source>The reserve places file could not be read. Run the design again.</source>
        <translation>Le fichier des lieux de réserve n'a pas pu être lu. Relancez le plan.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="431"/>
        <source>No place to save the labelling.</source>
        <translation>Aucun emplacement où enregistrer l'étiquetage.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="467"/>
        <source>The saved labelling has places that are not in this sample (the design was probably drawn again). Move inputs/labelling.json out of the study folder to start again.</source>
        <translation>L'étiquetage enregistré contient des emplacements qui ne sont pas dans cet échantillon (l'échantillon a probablement été tiré à nouveau). Déplacez inputs/labelling.json hors du dossier de l'étude pour recommencer.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="571"/>
        <source>Places with no class yet: %1. Give every place a class on the Label step.</source>
        <translation>Emplacements sans classe pour l'instant : %1. Donnez une classe à chaque emplacement à l'étape « Étiquettes ».</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="444"/>
        <source>The labelling file is open in another program. Close it and try again.</source>
        <translation>Le fichier d'étiquetage est ouvert dans un autre programme. Fermez-le et réessayez.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="458"/>
        <source>The saved labelling could not be read. Move inputs/labelling.json out of the study folder to start again.</source>
        <translation>L'étiquetage enregistré n'a pas pu être lu. Déplacez inputs/labelling.json hors du dossier de l'étude pour recommencer.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="494"/>
        <source>Some saved labels use classes that are no longer in the study's list: %1.</source>
        <translation>Certaines étiquettes enregistrées utilisent des classes qui ne sont plus dans la liste de l'étude : %1.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="556"/>
        <source>The labels file could not be found: %1. Load it again under 'Labels made elsewhere'.</source>
        <translation>Le fichier d'étiquettes est introuvable : %1. Chargez-le à nouveau sous « Étiquettes faites ailleurs ».</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="613"/>
        <source>The dataset's class of the sampled places could not be read: %1</source>
        <translation>La classe du jeu de données des emplacements tirés n'a pas pu être lue : %1</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="345"/>
        <source>Place %1 is not in the sample. Places cannot be added after the draw.</source>
        <translation>L'emplacement %1 n'est pas dans l'échantillon. On ne peut pas ajouter d'emplacements après le tirage.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="395"/>
        <source>'%1' is not one of this study's classes.</source>
        <translation>« %1 » n'est pas une des classes de cette étude.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="651"/>
        <source>Labelled places with no dataset class: %1. The dataset has nothing there (a dataset of building outlines, for example, leaves most ground empty). Choose what 'Ground the dataset leaves empty counts as', then save again.</source>
        <translation>Emplacements étiquetés sans classe du jeu de données : %1. Le jeu de données n'a rien à cet endroit (un jeu de données de contours de bâtiments, par exemple, laisse la plupart du sol vide). Choisissez « Le sol que le jeu de données laisse vide compte comme », puis enregistrez à nouveau.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="324"/>
        <source>Reserve place %1 of this group is already labelled. Clear it first, then change this place.</source>
        <translation>Le lieu de réserve %1 de ce groupe est déjà étiqueté. Effacez-le d'abord, puis modifiez ce lieu.</translation>
    </message>
    <message>
        <location filename="../core/freshness.py" line="23"/>
        <source>FairSample was updated after QGIS loaded it (loaded {loaded}, installed {disk}). This run would use the old version. Restart QGIS to use the new one.</source>
        <translation>FairSample a été mis à jour après son chargement par QGIS (chargé {loaded}, installé {disk}). Cette exécution utiliserait l'ancienne version. Redémarrez QGIS pour utiliser la nouvelle.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="41"/>
        <source>The sample needs at least one way to split the area. Keep at least one group set to 'Sampling and results'.</source>
        <translation>L'échantillon a besoin d'au moins une façon de découper la zone. Gardez au moins un groupe réglé sur « Échantillonnage et résultats ».</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="300"/>
        <source>A place belongs to</source>
        <translation>Un emplacement appartient à</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="301"/>
        <source>Only if the layer was made from another dataset or model (for example google_open_buildings_v3). FairSample then warns if it is too close to the dataset you audit. This can only add warnings.</source>
        <translation>Seulement si la couche a été produite à partir d'un autre jeu de données ou d'un autre modèle (par exemple google_open_buildings_v3). FairSample avertit alors si elle est trop proche du jeu de données que vous auditez. Cela ne peut qu'ajouter des avertissements.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="305"/>
        <source>Your settings file sets strata.min_units to {n}. That number decides which groups are merged and overrides this one. Change or remove it in the settings file.</source>
        <translation>Votre fichier de paramètres fixe strata.min_units à {n}. Ce nombre décide quels groupes sont fusionnés et remplace celui-ci. Modifiez-le ou supprimez-le dans le fichier de paramètres.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="308"/>
        <source>Give the smallest group size as a whole number, 1 or more.</source>
        <translation>Indiquez la taille minimale d'un groupe sous forme d'un nombre entier, 1 ou plus.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="40"/>
        <source>Sampling and results</source>
        <translation>Échantillonnage et résultats</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="40"/>
        <source>Results only</source>
        <translation>Résultats seulement</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="34"/>
        <source>no clear gap</source>
        <translation>aucun écart net</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="35"/>
        <source>possible gap</source>
        <translation>écart possible</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="36"/>
        <source>clear gap</source>
        <translation>écart net</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="37"/>
        <source>not enough data</source>
        <translation>données insuffisantes</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="38"/>
        <source>see technical report</source>
        <translation>voir le rapport technique</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="43"/>
        <source>No clear gap: within {pp} points of the best group, or the difference cannot be told apart from chance.</source>
        <translation>Aucun écart net : à moins de {pp} points du meilleur groupe, ou la différence ne se distingue pas du hasard.</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="45"/>
        <source>Possible gap: {pp} points or more worse than the best group, but not certain. More samples would tell.</source>
        <translation>Écart possible : {pp} points ou plus en dessous du meilleur groupe, mais sans certitude. Plus d'échantillons permettraient de trancher.</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="47"/>
        <source>Clear gap: worse than the best group, and the 95 % interval on the difference excludes zero.</source>
        <translation>Écart net : moins bon que le meilleur groupe, et l'intervalle à 95 % de la différence exclut zéro.</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="49"/>
        <source>Not enough data: too few places to tell. This is not the same as low accuracy.</source>
        <translation>Données insuffisantes : trop peu d'emplacements pour conclure. Ce n'est pas la même chose qu'une faible exactitude.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="137"/>
        <source>List the dataset's classes (press 'Read classes from the dataset').</source>
        <translation>Indiquez les classes du jeu de données (appuyez sur « Lire les classes du jeu de données »).</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="141"/>
        <source>Every class needs a name.</source>
        <translation>Chaque classe doit avoir un nom.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="97"/>
        <source>Choose the dataset you want to audit first.</source>
        <translation>Choisissez d'abord le jeu de données à auditer.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="148"/>
        <source>Every class needs the dataset's value (a number).</source>
        <translation>Chaque classe doit avoir la valeur du jeu de données (un nombre).</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="239"/>
        <source>The dataset does not cover the whole study area (%1% of it is outside the dataset). Places drawn there have no dataset class, so the audit will refuse them. Use a dataset that covers the whole study area, or a smaller study area, before you run the design.</source>
        <translation>Le jeu de données ne couvre pas toute la zone d'étude (%1 % de celle-ci est hors du jeu de données). Les emplacements tirés à cet endroit n'ont pas de classe du jeu de données, donc l'audit les refusera. Utilisez un jeu de données qui couvre toute la zone d'étude, ou une zone d'étude plus petite, avant de lancer le plan.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="104"/>
        <source>Choose the field with the dataset's class first.</source>
        <translation>Choisissez d'abord le champ qui contient la classe du jeu de données.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="144"/>
        <source>Each class name may be used once: %1</source>
        <translation>Chaque nom de classe ne peut servir qu'une fois : %1</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="152"/>
        <source>Each dataset value may be used once: %1</source>
        <translation>Chaque valeur du jeu de données ne peut servir qu'une fois : %1</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="122"/>
        <source>The field has more than %1 different values, so it does not look like a class field.</source>
        <translation>Le champ a plus de %1 valeurs différentes : il ne ressemble pas à un champ de classes.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="130"/>
        <source>The dataset's classes could not be read: %1</source>
        <translation>Les classes du jeu de données n'ont pas pu être lues : %1</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="67"/>
        <source>The dataset has more than %1 different values, so it does not look like a dataset of classes.</source>
        <translation>Le jeu de données a plus de %1 valeurs différentes : il ne ressemble pas à un jeu de données de classes.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="77"/>
        <source>Choose how the dataset's class of a place is read.</source>
        <translation>Choisissez comment la classe du jeu de données d'un lieu est lue.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="137"/>
        <source>Choose the dataset you want to audit first (under 'Dataset and reference').</source>
        <translation>Choisissez d'abord le jeu de données à auditer (sous « Jeu de données et référence »).</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="161"/>
        <source>Run the design first to get the places to label.</source>
        <translation>Lancez d'abord le plan d'échantillonnage pour obtenir les emplacements à étiqueter.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="85"/>
        <source>The settings file is open in another program. Close it and try again.</source>
        <translation>Le fichier de paramètres est ouvert dans un autre programme. Fermez-le et réessayez.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="146"/>
        <source>The dataset is a raster: give the dataset value of each class under 'Classes' on the Product step first.</source>
        <translation>Le jeu de données est un raster : indiquez d'abord la valeur du jeu de données de chaque classe sous « Classes » à l'étape « Produit ».</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="151"/>
        <source>Choose the field with the dataset's class under 'Classes' on the Product step.</source>
        <translation>Choisissez le champ qui contient la classe du jeu de données sous « Classes » à l'étape « Produit ».</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="140"/>
        <source>The dataset file could not be found: %1</source>
        <translation>Le fichier du jeu de données est introuvable : %1</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="155"/>
        <source>The dataset has no field '%1'. Choose the field that holds its class.</source>
        <translation>Le jeu de données n'a pas de champ « %1 ». Choisissez le champ qui contient sa classe.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="192"/>
        <source>Places with no value in the dataset: %1 (for example unit_id %2). The dataset does not reach them. Use a dataset that covers the whole study area, then run the design again. If the dataset leaves this ground empty on purpose, choose what 'Ground the dataset leaves empty counts as' on the Label step.</source>
        <translation>Emplacements sans valeur du jeu de données : %1 (par exemple unit_id %2). Le jeu de données ne les atteint pas. Utilisez un jeu de données qui couvre toute la zone d'étude, puis relancez le plan. Si le jeu de données laisse ce sol vide exprès, choisissez « Le sol que le jeu de données laisse vide compte comme » à l'étape « Étiquettes ».</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="116"/>
        <source>This place has no points.</source>
        <translation>Cet emplacement n'a aucun point.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="118"/>
        <source>Every point needs one of the study's classes first.</source>
        <translation>Chaque point a d'abord besoin d'une des classes de l'étude.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="285"/>
        <source>The point grid is for the Land cover audit only.</source>
        <translation>La grille de points ne concerne que l'audit de l'Occupation du sol.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="340"/>
        <source>No place is complete yet.</source>
        <translation>Aucun emplacement n'est encore complet.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="143"/>
        <source>The points file is open in another program. Close it and try again.</source>
        <translation>Le fichier de points est ouvert dans un autre programme. Fermez-le et réessayez.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="155"/>
        <source>The points file could not be read.</source>
        <translation>Le fichier de points n'a pas pu être lu.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="346"/>
        <source>%1 finished places have no dataset shares.</source>
        <translation>%1 lieux terminés n'ont pas de parts du jeu de données.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="421"/>
        <source>Places not finished yet: %1. Give every point of every place a class.</source>
        <translation>Emplacements pas encore terminés : %1. Donnez une classe à chaque point de chaque emplacement.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="39"/>
        <source>Choose the FairSample offline pack</source>
        <translation>Choisir le pack hors ligne FairSample</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="47"/>
        <source>FairSample: installation</source>
        <translation>FairSample: installation</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="56"/>
        <source>Install missing packages</source>
        <translation>Installer les paquets manquants</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="59"/>
        <source>Install from file...</source>
        <translation>Installer depuis un fichier...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="60"/>
        <source>For PCs without internet: choose the FairSample offline pack (.zip).</source>
        <translation>Pour les PC sans internet : choisissez le pack hors ligne FairSample (.zip).</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="73"/>
        <source>Everything FairSample needs is installed.</source>
        <translation>Tout ce dont FairSample a besoin est installé.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="74"/>
        <source>FairSample needs a few extra packages. They go into a folder in your QGIS profile; nothing else on your PC changes.</source>
        <translation>FairSample a besoin de quelques paquets supplémentaires. Ils sont placés dans un dossier de votre profil QGIS ; rien d'autre sur votre PC ne change.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="77"/>
        <source>Folder: {folder}</source>
        <translation>Dossier : {folder}</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="52"/>
        <source>FairSample: check installation</source>
        <translation>FairSample : vérifier l'installation</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="58"/>
        <source>Checking ...</source>
        <translation>Vérification ...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="64"/>
        <source>Check again</source>
        <translation>Vérifier à nouveau</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="66"/>
        <source>Copy report for support</source>
        <translation>Copier le rapport pour l'assistance</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="89"/>
        <source>Checking ... this can take up to a minute.</source>
        <translation>Vérification ... cela peut prendre jusqu'à une minute.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="113"/>
        <source>The check did not finish. Use Check again.</source>
        <translation>La vérification ne s'est pas terminée. Utilisez Vérifier à nouveau.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="135"/>
        <source>Report copied.</source>
        <translation>Rapport copié.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="119"/>
        <source>Everything FairSample needs is installed and working.</source>
        <translation>Tout ce dont FairSample a besoin est installé et fonctionne.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="115"/>
        <source>{n} problem(s) found. Suggested: {actions}.</source>
        <translation>{n} problème(s) trouvé(s). Suggestion : {actions}.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="22"/>
        <source>Reinstall</source>
        <translation>Réinstaller</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="23"/>
        <source>Download and install rasterio and the FairSample library again into the plugin's own folder.</source>
        <translation>Télécharge et installe à nouveau rasterio et la bibliothèque FairSample dans le dossier propre au plugin.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="27"/>
        <source>For PCs without internet: choose the FairSample offline pack (.zip). Nothing is downloaded.</source>
        <translation>Pour les PC sans internet : choisissez le pack hors ligne FairSample (.zip). Rien n'est téléchargé.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="46"/>
        <source>rasterio</source>
        <translation>rasterio</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="47"/>
        <source>the FairSample library</source>
        <translation>la bibliothèque FairSample</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="51"/>
        <source>This downloads again into the plugin's own folder: %1. Nothing else on your PC changes. Continue?</source>
        <translation>Ceci télécharge à nouveau dans le dossier propre du plugin : %1. Rien d'autre ne change sur votre PC. Continuer ?</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="53"/>
        <source> and </source>
        <translation> et </translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="26"/>
        <source>FairSample: download the dataset</source>
        <translation>FairSample : télécharger le jeu de données</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="29"/>
        <source>FairSample downloads only the tiles over your area and keeps the buildings in it. Check the size before you start.</source>
        <translation>FairSample télécharge seulement les tuiles sur votre zone et garde les bâtiments qui s'y trouvent. Vérifiez la taille avant de commencer.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="39"/>
        <source>Dataset</source>
        <translation>Jeu de données</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="57"/>
        <source>Download</source>
        <translation>Télécharger</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="60"/>
        <source>Cancel</source>
        <translation>Annuler</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="74"/>
        <source>Checking the size of the download...</source>
        <translation>Vérification de la taille du téléchargement...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="108"/>
        <source>Downloading...</source>
        <translation>Téléchargement...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="131"/>
        <source>Cancelling...</source>
        <translation>Annulation...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="92"/>
        <source>Release: {release}&lt;br&gt;Size: {size} in {n} tile(s)&lt;br&gt;Licence: {licence}&lt;br&gt;Credit: {attr}</source>
        <translation>Version : {release}&lt;br&gt;Taille : {size} en {n} tuile(s)&lt;br&gt;Licence : {licence}&lt;br&gt;Crédit : {attr}</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="97"/>
        <source>Warning: {w}</source>
        <translation>Attention : {w}</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="38"/>
        <source>e.g. Kigali 2026</source>
        <translation>p. ex. Kigali 2026</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="41"/>
        <source>e.g. SAM3 roofs Kigali 30 cm</source>
        <translation>p. ex. SAM3 toits Kigali 30 cm</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="49"/>
        <source>Study name *</source>
        <translation>Nom de l'étude *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="50"/>
        <source>Folder *</source>
        <translation>Dossier *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="80"/>
        <source>Study folder</source>
        <translation>Dossier de l'étude</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="29"/>
        <source>New study: plan where to collect samples</source>
        <translation>Nouvelle étude : planifier où collecter des échantillons</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="31"/>
        <source>New study: audit an existing dataset</source>
        <translation>Nouvelle étude : auditer un jeu de données existant</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="51"/>
        <source>Name of the dataset the samples are for *</source>
        <translation>Nom du jeu de données auquel servent les échantillons *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="52"/>
        <source>Name of the dataset being audited *</source>
        <translation>Nom du jeu de données audité *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="55"/>
        <source>The samples will be used to audit (or train) this dataset. FairSample uses its name to warn you when the dataset and the groups come from the same data.</source>
        <translation>Les échantillons serviront à auditer (ou à entraîner) ce jeu de données. FairSample utilise son nom pour vous avertir quand le jeu de données et les groupes proviennent des mêmes données.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="22"/>
        <source>FairSample: notes</source>
        <translation>FairSample: notes</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="31"/>
        <source>A group</source>
        <translation>Un groupe</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="32"/>
        <source>A place</source>
        <translation>Un emplacement</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="42"/>
        <source>Write the note here</source>
        <translation>Écrivez la note ici</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="46"/>
        <source>Save note</source>
        <translation>Enregistrer la note</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="48"/>
        <source>Remove note</source>
        <translation>Supprimer la note</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="64"/>
        <source>Close</source>
        <translation>Fermer</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="26"/>
        <source>Notes are for you and your readers. They never change a number or the sample.</source>
        <translation>Les notes sont pour vous et vos lecteurs. Elles ne modifient jamais un nombre ni l'échantillon.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="36"/>
        <source>Note on</source>
        <translation>Note sur</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="59"/>
        <source>&lt;b&gt;Notes so far&lt;/b&gt;</source>
        <translation>&lt;b&gt;Notes jusqu'ici&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="92"/>
        <source>Place number (unit_id)</source>
        <translation>Numéro de l'emplacement (unit_id)</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="125"/>
        <source>Saved the note on {kind} {key}.</source>
        <translation>Note enregistrée sur {kind} {key}.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="72"/>
        <source>Could not read the groups: {error}</source>
        <translation>Impossible de lire les groupes : {error}</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Area</source>
        <translation>Zone</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Product</source>
        <translation>Produit</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Groups</source>
        <translation>Groupes</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Size</source>
        <translation>Taille</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="35"/>
        <source>Sample</source>
        <translation>Échantillon</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="35"/>
        <source>Label</source>
        <translation>Étiquettes</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="35"/>
        <source>Results</source>
        <translation>Résultats</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="52"/>
        <source>Settings file</source>
        <translation>Fichier de paramètres</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="94"/>
        <source>Show</source>
        <translation>Afficher</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="262"/>
        <source>Validate checks the settings; Budget shows how many places to label.</source>
        <translation>Valider vérifie les paramètres ; Budget indique combien d'emplacements étiqueter.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="267"/>
        <source>Validate</source>
        <translation>Valider</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="268"/>
        <source>Check the settings file. Refusals cannot be overridden.</source>
        <translation>Vérifier le fichier de paramètres. Les refus ne peuvent pas être contournés.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="271"/>
        <source>Budget</source>
        <translation>Budget</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="273"/>
        <source>How many places you will need to label</source>
        <translation>Combien d'emplacements vous devrez étiqueter</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="280"/>
        <source>Back</source>
        <translation>Précédent</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="281"/>
        <source>Next</source>
        <translation>Suivant</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="284"/>
        <source>Run audit</source>
        <translation>Lancer l'audit</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="285"/>
        <source>Measure the dataset against the reference (runs in the background; Cancel in the task list)</source>
        <translation>Mesurer le jeu de données par rapport à la référence (s'exécute en arrière-plan ; Annuler dans la liste des tâches)</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="289"/>
        <source>Run design</source>
        <translation>Lancer le plan d'échantillonnage</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="290"/>
        <source>Draw the sample (runs in the background; Cancel in the task list)</source>
        <translation>Tirer l'échantillon (s'exécute en arrière-plan ; Annuler dans la liste des tâches)</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="376"/>
        <source>Working...</source>
        <translation>En cours...</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="429"/>
        <source>Restart QGIS</source>
        <translation>Redémarrer QGIS</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="431"/>
        <source>Run anyway</source>
        <translation>Lancer quand même</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="507"/>
        <source>Your drawn outlines are filled in as the reference. Choose the dataset you are auditing, then save.</source>
        <translation>Vos contours dessinés sont indiqués comme référence. Choisissez le jeu de données que vous auditez, puis enregistrez.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="533"/>
        <source>FairSample</source>
        <translation>FairSample</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="608"/>
        <source>Open study</source>
        <translation>Ouvrir une étude</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="623"/>
        <source>How do you want to work with this study?</source>
        <translation>Comment voulez-vous travailler avec cette étude ?</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="624"/>
        <source>Audit an existing dataset</source>
        <translation>Auditer un jeu de données existant</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="626"/>
        <source>Plan where to collect samples</source>
        <translation>Planifier où collecter des échantillons</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="373"/>
        <source>Open a study settings file first.</source>
        <translation>Ouvrez d'abord un fichier de paramètres d'étude.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="480"/>
        <source>Audit</source>
        <translation>Auditer</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="480"/>
        <source>Plan</source>
        <translation>Planifier</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="483"/>
        <source>Switch to Plan mode</source>
        <translation>Passer en mode Planifier</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="484"/>
        <source>Switch to Audit mode</source>
        <translation>Passer en mode Audit</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="249"/>
        <source>&lt;b&gt;Step {n}: {name}&lt;/b&gt;&lt;br&gt;Not built yet.</source>
        <translation>&lt;b&gt;Étape {n} : {name}&lt;/b&gt;&lt;br&gt;Pas encore construite.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="79"/>
        <source>Could not open the file: {error}</source>
        <translation>Impossible d'ouvrir le fichier : {error}</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="76"/>
        <source>STUDY</source>
        <translation>ÉTUDE</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="79"/>
        <source>No study open</source>
        <translation>Aucune étude ouverte</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="92"/>
        <source>Studies</source>
        <translation>Études</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="98"/>
        <source>Back to the start screen: open or create another study</source>
        <translation>Retour à l'écran d'accueil : ouvrir ou créer une autre étude</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="122"/>
        <source>Settings: check installation</source>
        <translation>Paramètres : vérifier l'installation</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="233"/>
        <source>Step {n} of {total}</source>
        <translation>Étape {n} sur {total}</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="253"/>
        <source>{step}: create a sample first.</source>
        <translation>{step} : créez d'abord un échantillon.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="25"/>
        <source>&lt;b&gt;Only audit inside these areas (optional)&lt;/b&gt;. Add one row per area, with the reason. With several rows, places inside any of them are kept.</source>
        <translation>&lt;b&gt;Auditer seulement à l'intérieur de ces zones (facultatif)&lt;/b&gt;. Ajoutez une ligne par zone, avec la raison. Avec plusieurs lignes, les emplacements situés dans l'une d'elles sont conservés.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="28"/>
        <source>&lt;b&gt;Only sample inside these areas (optional)&lt;/b&gt;. Add one row per area, with the reason. With several rows, places inside any of them are kept.</source>
        <translation>&lt;b&gt;Échantillonner seulement dans ces zones (facultatif)&lt;/b&gt;. Ajoutez une ligne par zone, avec la raison. Avec plusieurs lignes, les lieux situés dans l'une d'elles sont gardés.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="46"/>
        <source>Where do you want to check the dataset? Choose the area your team will cover.</source>
        <translation>Où voulez-vous contrôler le jeu de données ? Choisissez la zone que votre équipe couvrira.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="51"/>
        <source>A layer in this project</source>
        <translation>Une couche de ce projet</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="52"/>
        <source>A file on my computer</source>
        <translation>Un fichier sur mon ordinateur</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="59"/>
        <source>Shapefile, GeoPackage or GeoJSON</source>
        <translation>Shapefile, GeoPackage ou GeoJSON</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="69"/>
        <source>Copy files into the study folder (recommended, keeps the study portable)</source>
        <translation>Copier les fichiers dans le dossier de l'étude (recommandé, garde l'étude portable)</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="80"/>
        <source>Add an area to keep...</source>
        <translation>Ajouter une zone à conserver...</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="83"/>
        <source>Places outside every area you keep are left out. Marking areas to leave out (for example unsafe places) is not available yet. This is decided before the places are drawn. You cannot add places by hand afterwards.</source>
        <translation>Les emplacements en dehors de toutes les zones conservées sont écartés. Marquer des zones à exclure (par exemple des lieux dangereux) n'est pas encore possible. Cela se décide avant le tirage des emplacements. Vous ne pouvez pas ajouter d'emplacements à la main ensuite.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="90"/>
        <source>Check and save</source>
        <translation>Vérifier et enregistrer</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="163"/>
        <source>Why only this area? (e.g. 'built-up area 2020', 'project districts')</source>
        <translation>Pourquoi seulement cette zone ? (p. ex. « zone bâtie 2020 », « districts du projet »)</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="165"/>
        <source>Remove</source>
        <translation>Supprimer</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="198"/>
        <source>Choose the area</source>
        <translation>Choisir la zone</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="100"/>
        <source>Where do you want to audit the dataset? Choose the area your team will cover.</source>
        <translation>Où voulez-vous auditer le jeu de données ? Choisissez la zone que votre équipe couvrira.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="102"/>
        <source>Where do you want to collect samples? Choose the area your team will cover.</source>
        <translation>Où voulez-vous collecter des échantillons ? Choisissez la zone que votre équipe couvrira.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="219"/>
        <source>Create or open a study first.</source>
        <translation>Créez ou ouvrez d'abord une étude.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="232"/>
        <source>Note: {note}</source>
        <translation>Remarque : {note}</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="48"/>
        <source>Zoom to place</source>
        <translation>Zoom sur l'emplacement</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="53"/>
        <source>Start drawing</source>
        <translation>Commencer à dessiner</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="57"/>
        <source>Mark place done</source>
        <translation>Marquer l'emplacement comme terminé</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="58"/>
        <source>No buildings here</source>
        <translation>Aucun bâtiment ici</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="59"/>
        <source>Can't tell</source>
        <translation>Impossible à dire</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="63"/>
        <source>Could not reach this place</source>
        <translation>Lieu inaccessible</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="64"/>
        <source>The place cannot be visited (unsafe, private, flooded). The next reserve place of its group is added to the end of the list.</source>
        <translation>Le lieu ne peut pas être visité (dangereux, privé, inondé). Le lieu de réserve suivant de son groupe est ajouté à la fin de la liste.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="71"/>
        <source>Use my outlines as the reference</source>
        <translation>Utiliser mes contours comme référence</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="74"/>
        <source>Show my outlines on the map</source>
        <translation>Afficher mes contours sur la carte</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="75"/>
        <source>Adds the layer 'Buildings you draw' again if it was removed, turns it on and zooms to your outlines</source>
        <translation>Ajoute de nouveau la couche « Buildings you draw » si elle a été retirée, l'active et zoome sur vos contours</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="95"/>
        <source>These outlines are training data: they are saved in the study folder (inputs/reference_buildings.gpkg). Never use them to audit a dataset trained on them.</source>
        <translation>Ces contours sont des données d'entraînement : ils sont enregistrés dans le dossier de l'étude (inputs/reference_buildings.gpkg). Ne les utilisez jamais pour auditer un jeu de données entraîné avec eux.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="308"/>
        <source>done</source>
        <translation>terminé</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="308"/>
        <source>no buildings here</source>
        <translation>aucun bâtiment ici</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="309"/>
        <source>can't tell</source>
        <translation>impossible à dire</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="309"/>
        <source>not yet</source>
        <translation>pas encore</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="310"/>
        <source>could not reach</source>
        <translation>inaccessible</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="117"/>
        <source>Audit a dataset against these outlines</source>
        <translation>Auditer un jeu de données avec ces contours</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="118"/>
        <source>Your outlines are saved in the study folder. This opens the study in Audit mode with them as the reference; you then choose the dataset you are auditing.</source>
        <translation>Vos contours sont enregistrés dans le dossier de l'étude. Ceci ouvre l'étude en mode Audit avec eux comme référence ; vous choisissez ensuite le jeu de données que vous auditez.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="183"/>
        <source>The outlines file could not be opened.</source>
        <translation>Le fichier de contours n'a pas pu être ouvert.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="240"/>
        <source>No outlines drawn yet. The layer 'Buildings you draw' is on the map, ready for drawing.</source>
        <translation>Aucun contour dessiné pour l'instant. La couche « Buildings you draw » est sur la carte, prête pour le dessin.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="256"/>
        <source>Stop drawing</source>
        <translation>Arrêter le dessin</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="389"/>
        <source>Choose the dataset you are auditing under 'Dataset and reference' on the Product step first, then use your outlines as the reference.</source>
        <translation>Choisissez d'abord le jeu de données que vous auditez sous « Jeu de données et référence » à l'étape « Produit », puis utilisez vos contours comme référence.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="394"/>
        <source>Saved: the audit now uses your outlines as the reference.</source>
        <translation>Enregistré : l'audit utilise désormais vos contours comme référence.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="141"/>
        <source>Draw the outline of every building you see in each place, then press 'Mark place done'. If there are none, press 'No buildings here'. Keep the dataset's own buildings hidden while you draw. </source>
        <translation>Dessinez le contour de chaque bâtiment que vous voyez dans chaque emplacement, puis appuyez sur « Marquer l'emplacement comme terminé ». S'il n'y en a aucun, appuyez sur « Aucun bâtiment ici ». Gardez masqués les bâtiments du jeu de données lui-même pendant que vous dessinez. </translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="268"/>
        <source>The outlines could not be saved. Is the file open in another program?</source>
        <translation>Les contours n'ont pas pu être enregistrés. Le fichier est-il ouvert dans un autre programme ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="238"/>
        <source>Your outlines are on the map in the layer 'Buildings you draw': %1 drawn.</source>
        <translation>Vos contours sont sur la carte dans la couche « Buildings you draw » : %1 dessinés.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="156"/>
        <source>Drawing outlines is not available: %1</source>
        <translation>Le dessin de contours n'est pas disponible : %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="311"/>
        <source>Place %1 of %2 (unit_id %3): %4</source>
        <translation>Emplacement %1 sur %2 (unit_id %3) : %4</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="319"/>
        <source>drawn %1, no buildings %2, can't tell %3, not yet %4 of %5</source>
        <translation>dessinés %1, aucun bâtiment %2, impossible à dire %3, pas encore %4 sur %5</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="395"/>
        <source>This place is marked as not reached. Its group has no reserve place left, so the audit counts it as missing in its group.</source>
        <translation>Ce lieu est marqué comme non atteint. Son groupe n'a plus de lieu de réserve, l'audit le compte donc comme manquant dans son groupe.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="69"/>
        <source>Next unfinished</source>
        <translation>Suivant non terminé</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="70"/>
        <source>Go to the next place with no class yet or marked "Can't tell".</source>
        <translation>Aller à l'emplacement suivant sans classe ou marqué « Impossible à dire ».</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="84"/>
        <source>Save a copy of the labels...</source>
        <translation>Enregistrer une copie des étiquettes...</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="85"/>
        <source>Optional. Run audit writes the labels file itself from your labelling.</source>
        <translation>Facultatif. « Lancer l'audit » écrit lui-même le fichier d'étiquettes à partir de votre étiquetage.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="126"/>
        <source>Label each sampled place. Look only at the image; the dataset's own answer is not shown.</source>
        <translation>Étiquetez chaque emplacement échantillonné. Regardez seulement l'image ; la réponse du jeu de données lui-même n'est pas affichée.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="335"/>
        <source>Save a copy of the labels</source>
        <translation>Enregistrer une copie des étiquettes</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="388"/>
        <source>Could not reach: %1. Reserve places in use: %2.</source>
        <translation>Inaccessibles : %1. Lieux de réserve utilisés : %2.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="363"/>
        <source>Saved %1 labelled places to %2. Places marked "Can't tell" or not reached are in the file with no class; the audit leaves them out.</source>
        <translation>%1 lieux étiquetés enregistrés dans %2. Les lieux marqués « Impossible à dire » ou non atteints sont dans le fichier sans classe ; l'audit les exclut.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="368"/>
        <source>The dataset's class is NOT in the file: %1</source>
        <translation>La classe du jeu de données n'est PAS dans le fichier : %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="382"/>
        <source>(reserve %1 of group %2)</source>
        <translation>(réserve %1 du groupe %2)</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="189"/>
        <source>no class yet</source>
        <translation>pas encore de classe</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="398"/>
        <source>This place is marked as not reached. Reserve place %1 of its group was added as place %2 of %3.</source>
        <translation>Ce lieu est marqué comme non atteint. Le lieu de réserve %1 de son groupe a été ajouté comme lieu %2 sur %3.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="217"/>
        <source>Unfinished: place %1</source>
        <translation>Non terminé : emplacement %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="205"/>
        <source>done %1, skipped %2, remaining %3 of %4</source>
        <translation>terminés %1, ignorés %2, restants %3 sur %4</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="190"/>
        <source>Place %1 of %2 (unit_id %3)</source>
        <translation>Emplacement %1 sur %2 (unit_id %3)</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="124"/>
        <source>Your own layer</source>
        <translation>Votre propre couche</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="148"/>
        <source>Split the numbers into:</source>
        <translation>Répartir les nombres selon :</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="171"/>
        <source>Advanced</source>
        <translation>Avancé</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="191"/>
        <source>only if it came from another dataset</source>
        <translation>seulement si elle provient d'un autre jeu de données</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="311"/>
        <source>Advanced: smallest group size</source>
        <translation>Avancé : taille minimale d'un groupe</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="61"/>
        <source>Use for:</source>
        <translation>Utiliser pour :</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="127"/>
        <source>Any polygon layer: districts, remoteness, damage, assistance received.</source>
        <translation>Toute couche de polygones : districts, éloignement, dégâts, aide reçue.</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="133"/>
        <source>Layer:</source>
        <translation>Couche :</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="139"/>
        <source>Field:</source>
        <translation>Champ :</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="189"/>
        <source>What was this layer made from?</source>
        <translation>De quoi cette couche a-t-elle été produite ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="293"/>
        <source>Which socio-economic or geographic areas do you want to compare?&lt;br&gt;The sample will cover each group fairly, and results are reported per group.</source>
        <translation>Quelles zones socio-économiques ou géographiques voulez-vous comparer ?&lt;br&gt;L'échantillon couvrira chaque groupe équitablement, et les résultats sont rapportés par groupe.</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="319"/>
        <source>Smallest group size (places); smaller groups are merged</source>
        <translation>Taille minimale d'un groupe (emplacements) ; les groupes plus petits sont fusionnés</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="73"/>
        <source>Detail:</source>
        <translation>Détail :</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="53"/>
        <source>How is this group made, and what are its limits?</source>
        <translation>Comment ce groupe est-il constitué, et quelles sont ses limites ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="34"/>
        <source>Only needed if you have no reference for the sampled places. With a reference file chosen on the Product step, go straight to Run audit.</source>
        <translation>Nécessaire seulement si vous n'avez pas de référence pour les emplacements échantillonnés. Avec un fichier de référence choisi à l'étape « Produit », passez directement à « Lancer l'audit ».</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="46"/>
        <source>What to show under the places while you label. Choosing one hides the other backgrounds in the list.</source>
        <translation>Ce qui s'affiche sous les emplacements pendant l'étiquetage. En choisir un masque les autres fonds de la liste.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="52"/>
        <source>For satellite imagery, add it to the project as an XYZ layer (Browser panel: XYZ Tiles, New Connection), then choose it here. Use only imagery whose terms allow your use.</source>
        <translation>Pour l'imagerie satellite, ajoutez-la au projet comme couche XYZ (panneau Explorateur : Tuiles XYZ, Nouvelle connexion), puis choisissez-la ici. N'utilisez que de l'imagerie dont les conditions autorisent votre usage.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="63"/>
        <source>OpenStreetMap is for finding your way. Draw what you see on the imagery, not the OpenStreetMap outlines. If the dataset you audit comes from OpenStreetMap, do not use it here.</source>
        <translation>OpenStreetMap sert à vous repérer. Dessinez ce que vous voyez sur l'imagerie, pas les contours d'OpenStreetMap. Si le jeu de données que vous auditez provient d'OpenStreetMap, ne l'utilisez pas ici.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="85"/>
        <source>Labels made elsewhere</source>
        <translation>Étiquettes faites ailleurs</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="110"/>
        <source>Column with the dataset's class</source>
        <translation>Colonne de la classe du jeu de données</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="111"/>
        <source>Column with the checked class</source>
        <translation>Colonne de la classe contrôlée</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="117"/>
        <source>Load labels</source>
        <translation>Charger les étiquettes</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="140"/>
        <source>Choose file</source>
        <translation>Choisir un fichier</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="204"/>
        <source>None</source>
        <translation>Aucun</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="293"/>
        <source>Loading...</source>
        <translation>Chargement...</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="322"/>
        <source>The audit will use this file.</source>
        <translation>L'audit utilisera ce fichier.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="44"/>
        <source>Background:</source>
        <translation>Fond :</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="93"/>
        <source>Load the labels you interpreted for the sample tiles. Each row must keep the &lt;i&gt;unit_id&lt;/i&gt; from the sample file.</source>
        <translation>Chargez les étiquettes que vous avez interprétées pour les emplacements de l'échantillon. Chaque ligne doit conserver le &lt;i&gt;unit_id&lt;/i&gt; du fichier de l'échantillon.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="220"/>
        <source>The background could not be added. Check the internet connection, or add your own imagery layer.</source>
        <translation>Le fond n'a pas pu être ajouté. Vérifiez la connexion internet, ou ajoutez votre propre couche d'imagerie.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="231"/>
        <source>Credit: %1. Keep this credit on screenshots or maps you share.</source>
        <translation>Crédit : %1. Gardez ce crédit sur les captures d'écran ou les cartes que vous partagez.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="289"/>
        <source>Not loaded.</source>
        <translation>Non chargé.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="89"/>
        <source>Click a point on the map</source>
        <translation>Cliquez sur un point de la carte</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="97"/>
        <source>Save labels file...</source>
        <translation>Enregistrer le fichier d'étiquettes...</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="346"/>
        <source>in progress</source>
        <translation>en cours</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="405"/>
        <source>The class could not be saved. Is the points file open in another program?</source>
        <translation>La classe n'a pas pu être enregistrée. Le fichier de points est-il ouvert dans un autre programme ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="530"/>
        <source>Save labels file</source>
        <translation>Enregistrer le fichier d'étiquettes</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="132"/>
        <source>Look at each point on the image and give it one class: click the point, then a class button or the class's number key. A place is finished when all its points have a class; if you cannot tell, press "Can't tell" for the whole place. Only the image is shown, not the dataset's own answer.</source>
        <translation>Regardez chaque point sur l'image et donnez-lui une classe : cliquez sur le point, puis sur un bouton de classe ou sur la touche numérique de la classe. Un emplacement est terminé quand tous ses points ont une classe ; si vous ne pouvez pas trancher, appuyez sur « Impossible à dire » pour tout l'emplacement. Seule l'image est affichée, pas la réponse du jeu de données lui-même.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="179"/>
        <source>The points file could not be opened.</source>
        <translation>Le fichier de points n'a pas pu être ouvert.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="199"/>
        <source>not set</source>
        <translation>non défini</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="556"/>
        <source>Saved the class shares of %1 finished places to %2. Places marked "Can't tell" are in the file with no shares; the audit leaves them out. Places not finished are not in the file.</source>
        <translation>Parts de classes de %1 emplacements terminés enregistrées dans %2. Les emplacements marqués « Impossible à dire » sont dans le fichier sans parts ; l'audit les laisse de côté. Les emplacements non terminés ne sont pas dans le fichier.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="562"/>
        <source>The dataset's shares are NOT in the file, so the audit cannot use it yet: %1</source>
        <translation>Les parts du jeu de données ne sont PAS dans le fichier, l'audit ne peut donc pas encore l'utiliser : %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="149"/>
        <source>The point grid is not available: %1</source>
        <translation>La grille de points n'est pas disponible : %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="354"/>
        <source>Point %1 of %2: %3 (points with a class: %4)</source>
        <translation>Point %1 sur %2 : %3 (points avec une classe : %4)</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="369"/>
        <source>done %1, can't tell %2, remaining %3 of %4</source>
        <translation>terminés %1, impossible à dire %2, restants %3 sur %4</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="21"/>
        <source>The dataset's class (read when you run the audit)</source>
        <translation>La classe du jeu de données (lue au lancement de l'audit)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="31"/>
        <source>Field with the dataset's class</source>
        <translation>Champ contenant la classe du jeu de données</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="34"/>
        <source>At the centre of the place</source>
        <translation>Au centre du lieu</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="35"/>
        <source>Covering most of the place</source>
        <translation>Couvrant la plus grande partie du lieu</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="36"/>
        <source>The dataset's class of a place is</source>
        <translation>La classe du jeu de données d'un lieu est</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="41"/>
        <source>Ground the dataset leaves empty counts as</source>
        <translation>Le sol que le jeu de données laisse vide compte comme</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="71"/>
        <source>(not counted: refuse)</source>
        <translation>(non compté : refuser)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="72"/>
        <source>(no class)</source>
        <translation>(aucune classe)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="79"/>
        <source>Choose the dataset under 'Dataset and reference' first.</source>
        <translation>Choisissez d'abord le jeu de données sous « Jeu de données et référence ».</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="82"/>
        <source>The dataset is a raster: the dataset value of each class is set under 'Classes' on the Product step.</source>
        <translation>Le jeu de données est un raster : la valeur du jeu de données de chaque classe se règle sous « Classes » à l'étape « Produit ».</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="86"/>
        <source>Only read when you run the audit, so the dataset's answer is never shown while you label.</source>
        <translation>Lue seulement au lancement de l'audit, la réponse du jeu de données n'est donc jamais affichée pendant que vous étiquetez.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="252"/>
        <source>The class buttons on the Label step follow this order.</source>
        <translation>Les boutons de classe de l'étape « Étiquettes » suivent cet ordre.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="57"/>
        <source>I don't have this dataset: download it for my area</source>
        <translation>Je n'ai pas ce jeu de données : le télécharger pour ma zone</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="64"/>
        <source>Name for the report *</source>
        <translation>Nom pour le rapport *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="67"/>
        <source>column name (optional)</source>
        <translation>nom de colonne (facultatif)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="69"/>
        <source>e.g. 0.5</source>
        <translation>p. ex. 0.5</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="70"/>
        <source>Confidence column</source>
        <translation>Colonne de confiance</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="71"/>
        <source>Minimum confidence</source>
        <translation>Confiance minimale</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="96"/>
        <source>I will draw the buildings in FairSample (Label step)</source>
        <translation>Je dessinerai les bâtiments dans FairSample (étape « Étiquettes »)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="97"/>
        <source>I have a reference file</source>
        <translation>J'ai un fichier de référence</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="112"/>
        <source>Checked reference *</source>
        <translation>Référence contrôlée *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="114"/>
        <source>The checked class of each place is given on the Label step: label the sampled places in FairSample, or load labels made elsewhere.</source>
        <translation>La classe contrôlée de chaque emplacement est donnée à l'étape « Étiquettes » : étiquetez les emplacements tirés dans FairSample, ou chargez des étiquettes faites ailleurs.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="132"/>
        <source>The whole area</source>
        <translation>Toute la zone</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="133"/>
        <source>It is complete in some zones only</source>
        <translation>Elle est complète dans certaines zones seulement</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="134"/>
        <source>Only some places, collected where it was convenient</source>
        <translation>Seulement certains lieux, collectés là où c'était pratique</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="155"/>
        <source>Who made it and when, e.g. 'drawn by the 2025 field team'</source>
        <translation>Qui l'a faite et quand, p. ex. 'dessinée par l'équipe de terrain 2025'</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="190"/>
        <source>Where is the reference complete?</source>
        <translation>Où la référence est-elle complète ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="246"/>
        <source>Read classes from the dataset</source>
        <translation>Lire les classes du jeu de données</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="248"/>
        <source>Add</source>
        <translation>Ajouter</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="253"/>
        <source>Move up</source>
        <translation>Monter</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="256"/>
        <source>Move down</source>
        <translation>Descendre</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="306"/>
        <source>Choose the dataset first, then press 'Read classes from the dataset'.</source>
        <translation>Choisissez d'abord le jeu de données, puis appuyez sur « Lire les classes du jeu de données ».</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="396"/>
        <source>Advanced settings</source>
        <translation>Paramètres avancés</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="436"/>
        <source>Check and save below saves these too.</source>
        <translation>« Vérifier et enregistrer » ci-dessous les enregistre aussi.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="604"/>
        <source>Product settings saved.</source>
        <translation>Paramètres du produit enregistrés.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="613"/>
        <source>The confidence limit must be a number, for example 0.5.</source>
        <translation>La limite de confiance doit être un nombre, par exemple 0.5.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="621"/>
        <source>Checking...</source>
        <translation>Vérification...</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="50"/>
        <source>&lt;b&gt;Dataset and reference&lt;/b&gt;&lt;br&gt;Which dataset are you auditing, and what is it compared with?</source>
        <translation>&lt;b&gt;Jeu de données et référence&lt;/b&gt;&lt;br&gt;Quel jeu de données auditez-vous, et par rapport à quoi ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="130"/>
        <source>Does your reference cover the whole area, or only some places?</source>
        <translation>Votre référence couvre-t-elle toute la zone, ou seulement certains lieux ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="144"/>
        <source>Where is the reference complete? *</source>
        <translation>Où la référence est-elle complète ? *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="157"/>
        <source>Describe it for the report *</source>
        <translation>Décrivez-la pour le rapport *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="175"/>
        <source>Only places wholly inside these zones are sampled and audited. The report says so.</source>
        <translation>Seuls les lieux entièrement dans ces zones sont échantillonnés et audités. Le rapport le précise.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="177"/>
        <source>No lights: FairSample shows where your reference is, what it shows there, and which sampled places still need it. Draw those in FairSample to get a full audit.</source>
        <translation>Pas de feux : FairSample montre où se trouve votre référence, ce qu'elle montre à ces endroits, et quels lieux échantillonnés en ont encore besoin. Dessinez-les dans FairSample pour obtenir un audit complet.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="225"/>
        <source>&lt;b&gt;Classes&lt;/b&gt;&lt;br&gt;The classes the dataset uses. You give each sampled place one of them on the Label step.</source>
        <translation>&lt;b&gt;Classes&lt;/b&gt;&lt;br&gt;Les classes qu'utilise le jeu de données. À l'étape « Étiquettes », vous donnez l'une d'elles à chaque emplacement tiré.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="237"/>
        <source>Class</source>
        <translation>Classe</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="237"/>
        <source>Dataset value</source>
        <translation>Valeur du jeu de données</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="309"/>
        <source>The dataset stores each class as a number (its dataset value). Rename a class if you like; keep its value.</source>
        <translation>Le jeu de données enregistre chaque classe sous forme de nombre (sa valeur du jeu de données). Renommez une classe si vous le souhaitez ; gardez sa valeur.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="312"/>
        <source>The dataset stores the class names in this field. Keep the names as the dataset writes them.</source>
        <translation>Le jeu de données enregistre les noms de classes dans ce champ. Gardez les noms tels que le jeu de données les écrit.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="412"/>
        <source>How much overlap counts as a match</source>
        <translation>Quel chevauchement compte comme une correspondance</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="424"/>
        <source>Where to read the dataset and the reference</source>
        <translation>Où lire le jeu de données et la référence</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="524"/>
        <source>Open or create a study first.</source>
        <translation>Ouvrez ou créez d'abord une étude.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="379"/>
        <source>%1 classes read from the dataset. Check the names, then press Check and save.</source>
        <translation>%1 classes lues dans le jeu de données. Vérifiez les noms, puis appuyez sur « Vérifier et enregistrer ».</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="19"/>
        <source>outlines of buildings</source>
        <translation>contours de bâtiments</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="20"/>
        <source>a dataset of classes</source>
        <translation>un jeu de données de classes</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="21"/>
        <source>damage levels per building</source>
        <translation>niveaux de dégâts par bâtiment</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="47"/>
        <source>What dataset are you checking?</source>
        <translation>Quel jeu de données contrôlez-vous ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="74"/>
        <source>Why are you sampling?</source>
        <translation>Pourquoi échantillonnez-vous ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="93"/>
        <source>How big is one place to check?</source>
        <translation>Quelle est la taille d'un emplacement à contrôler ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="102"/>
        <source>Custom</source>
        <translation>Personnalisée</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="117"/>
        <source>Advanced: random seed, dataset sources, cores</source>
        <translation>Avancé : graine aléatoire, sources du jeu de données, cœurs</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="130"/>
        <source>New random seed</source>
        <translation>Nouvelle graine aléatoire</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="132"/>
        <source>Seed</source>
        <translation>Graine</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="142"/>
        <source>e.g. vhr_imagery, another_model</source>
        <translation>p. ex. vhr_imagery, un_autre_modele</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="252"/>
        <source>Advanced: random seed, dataset sources</source>
        <translation>Avancé : graine aléatoire, sources du jeu de données</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="139"/>
        <source>What was this dataset made from? (only if not in the list)</source>
        <translation>De quoi ce jeu de données a-t-il été produit ? (seulement s'il n'est pas dans la liste)</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="156"/>
        <source>Use up to</source>
        <translation>Utiliser jusqu'à</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="158"/>
        <source>cores</source>
        <translation>cœurs</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="205"/>
        <source>What dataset are you auditing?</source>
        <translation>Quel jeu de données auditez-vous ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="207"/>
        <source>What kind of dataset are the samples for?</source>
        <translation>À quel type de jeu de données servent les échantillons ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="210"/>
        <source>How big is one place to sample?</source>
        <translation>Quelle est la taille d'un lieu à échantillonner ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="65"/>
        <source>&lt;b&gt;Results&lt;/b&gt;</source>
        <translation>&lt;b&gt;Résultats&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="66"/>
        <source>Open results folder...</source>
        <translation>Ouvrir le dossier des résultats...</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="72"/>
        <source>No results yet. Run the audit first, or open a results folder.</source>
        <translation>Pas encore de résultats. Lancez d'abord l'audit, ou ouvrez un dossier de résultats.</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="78"/>
        <source>Groups by</source>
        <translation>Groupes selon</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="101"/>
        <source>ⓘ What do the colours mean?</source>
        <translation>ⓘ Que signifient les couleurs ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="122"/>
        <source>Show the design on the map</source>
        <translation>Afficher le plan sur la carte</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="123"/>
        <source>Adds all places coloured by group and the sampled places outlined</source>
        <translation>Ajoute tous les emplacements colorés par groupe et les emplacements échantillonnés en contour</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="126"/>
        <source>Full technical report (HTML)</source>
        <translation>Rapport technique complet (HTML)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="128"/>
        <source>Notes...</source>
        <translation>Notes...</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="129"/>
        <source>Write notes on a group or a place. Notes never change a number.</source>
        <translation>Écrivez des notes sur un groupe ou un emplacement. Les notes ne modifient jamais un nombre.</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="132"/>
        <source>Save a copy...</source>
        <translation>Enregistrer une copie...</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="133"/>
        <source>Save the results or the design as CSV or GeoJSON. PDF comes later.</source>
        <translation>Enregistrez les résultats ou le plan en CSV ou GeoJSON. Le PDF viendra plus tard.</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="156"/>
        <source>&lt;b&gt;1. Where the reference is&lt;/b&gt;</source>
        <translation>&lt;b&gt;1. Où se trouve la référence&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="163"/>
        <source>&lt;b&gt;2. What it shows there&lt;/b&gt; (not representative; not an estimate)</source>
        <translation>&lt;b&gt;2. Ce qu'elle montre à ces endroits&lt;/b&gt; (non représentatif ; pas une estimation)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="178"/>
        <source>Show places to label on the map</source>
        <translation>Afficher sur la carte les lieux à étiqueter</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="180"/>
        <source>Draw the missing buildings</source>
        <translation>Dessiner les bâtiments manquants</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="181"/>
        <source>Copies your outlines into the study and opens the Label step with the places still to label</source>
        <translation>Copie vos contours dans l'étude et ouvre l'étape Étiqueter avec les lieux encore à étiqueter</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="413"/>
        <source>Open results folder</source>
        <translation>Ouvrir le dossier des résultats</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="170"/>
        <source>&lt;b&gt;3. What is missing for a real audit&lt;/b&gt;</source>
        <translation>&lt;b&gt;3. Ce qui manque pour un vrai audit&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="375"/>
        <source>Group</source>
        <translation>Groupe</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="375"/>
        <source>Share of the area</source>
        <translation>Part de la zone</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="376"/>
        <source>Places with the reference</source>
        <translation>Lieux avec la référence</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="377"/>
        <source>Share of those places</source>
        <translation>Part de ces lieux</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="387"/>
        <source>Places</source>
        <translation>Lieux</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="387"/>
        <source>Missed (omission)</source>
        <translation>Manqués (omission)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="388"/>
        <source>Extra (commission)</source>
        <translation>En trop (commission)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="393"/>
        <source>Sampled</source>
        <translation>Échantillonnés</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="393"/>
        <source>Already there</source>
        <translation>Déjà là</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="394"/>
        <source>To label</source>
        <translation>À étiqueter</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="436"/>
        <source>Places to label</source>
        <translation>Lieux à étiqueter</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="215"/>
        <source>&lt;b&gt;Results: {name}&lt;/b&gt;</source>
        <translation>&lt;b&gt;Résultats: {name}&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="267"/>
        <source>&lt;b&gt;Design: {name}&lt;/b&gt;</source>
        <translation>&lt;b&gt;Plan d'échantillonnage: {name}&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="467"/>
        <source>Could not save</source>
        <translation>Enregistrement impossible</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="469"/>
        <source>Saved {path}</source>
        <translation>{path} enregistré</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="286"/>
        <source>Next: on the Label step, label the sampled places, then press Run audit.</source>
        <translation>Ensuite : à l'étape « Étiquettes », étiquetez les emplacements tirés, puis cliquez sur « Lancer l'audit ».</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="406"/>
        <source>{n} places</source>
        <translation>{n} emplacements</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="335"/>
        <source>Does the dataset work equally well for every group?</source>
        <translation>Le jeu de données fonctionne-t-il aussi bien pour chaque groupe ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="17"/>
        <source>To change the area, the groups or the number of places, open this study in Plan mode and draw a new sample. Places already labelled will not match it.</source>
        <translation>Pour modifier la zone, les groupes ou le nombre de lieux, ouvrez cette étude en mode Planifier et tirez un nouvel échantillon. Les lieux déjà étiquetés ne correspondront plus.</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="48"/>
        <source>To include an area, add it as a group (or keep only some areas) before the draw. Places cannot be added afterwards.</source>
        <translation>Pour inclure une zone, ajoutez-la comme groupe (ou ne gardez que certaines zones) avant le tirage. On ne peut pas ajouter d'emplacements ensuite.</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="56"/>
        <source>Open in Plan mode</source>
        <translation>Ouvrir en mode Planifier</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="96"/>
        <source>Advanced: extra files to save</source>
        <translation>Avancé : fichiers supplémentaires à enregistrer</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="119"/>
        <source>Save this choice</source>
        <translation>Enregistrer ce choix</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="190"/>
        <source>A sample already exists</source>
        <translation>Un échantillon existe déjà</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="196"/>
        <source>Create new</source>
        <translation>Créer une nouvelle</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="103"/>
        <source>Also save:</source>
        <translation>Enregistrer aussi :</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="165"/>
        <source>The sample was drawn with</source>
        <translation>L'échantillon a été tiré avec</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="25"/>
        <source>Recommended (worked out from your settings)</source>
        <translation>Recommandé (calculé à partir de vos paramètres)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="27"/>
        <source>Our own number</source>
        <translation>Notre propre nombre</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="80"/>
        <source>Some groups get more (set in the settings file)</source>
        <translation>Certains groupes en reçoivent plus (défini dans le fichier de paramètres)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="89"/>
        <source>Advanced: optimal allocation</source>
        <translation>Avancé : répartition optimale</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="104"/>
        <source>Show expected numbers</source>
        <translation>Afficher les nombres attendus</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="105"/>
        <source>An estimate from the saved settings</source>
        <translation>Une estimation à partir des paramètres enregistrés</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="130"/>
        <source>Advanced: precision and expected accuracy</source>
        <translation>Avancé : précision et exactitude attendue</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="181"/>
        <source>Advanced: reserve places</source>
        <translation>Avancé : lieux de réserve</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="299"/>
        <source>Working it out...</source>
        <translation>Calcul en cours...</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="23"/>
        <source>How many places can your team label?</source>
        <translation>Combien d'emplacements votre équipe peut-elle étiqueter ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="47"/>
        <source>Minutes per place (your estimate)</source>
        <translation>Minutes par emplacement (votre estimation)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="61"/>
        <source>How should places be shared between groups?</source>
        <translation>Comment répartir les emplacements entre les groupes ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="139"/>
        <source>Precision wanted per group (plus or minus)</source>
        <translation>Précision voulue par groupe (plus ou moins)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="150"/>
        <source>How accurate do you expect the dataset to be? (a guess)</source>
        <translation>Quelle exactitude attendez-vous du jeu de données ? (une estimation)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="189"/>
        <source>Reserve places per group (share of its sample)</source>
        <translation>Lieux de réserve par groupe (part de son échantillon)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="282"/>
        <source>Choose your own number to see the time it needs, or use Show expected numbers below.</source>
        <translation>Choisissez votre propre nombre pour voir le temps nécessaire, ou utilisez Afficher les nombres attendus ci-dessous.</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="279"/>
        <source>Your own number: {n}</source>
        <translation>Votre propre nombre : {n}</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="19"/>
        <source>Find out whether a dataset (for example building footprints from AI) works equally well for different socio-economic or geographic areas.</source>
        <translation>Vérifiez si un jeu de données (par exemple des emprises de bâtiments issues de l'IA) fonctionne aussi bien pour les différentes zones socio-économiques ou géographiques.</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="21"/>
        <source>New audit</source>
        <translation>Nouvel audit</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="23"/>
        <source>Get a list of places to label so every socio-economic or geographic area is covered fairly.</source>
        <translation>Obtenez une liste d'emplacements à étiqueter pour que chaque zone socio-économique ou géographique soit couverte équitablement.</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="25"/>
        <source>New plan</source>
        <translation>Nouveau plan</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="38"/>
        <source>&lt;h3&gt;Welcome to FairSample&lt;/h3&gt;What do you want to do?</source>
        <translation>&lt;h3&gt;Bienvenue dans FairSample&lt;/h3&gt;Que voulez-vous faire ?</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="58"/>
        <source>Open study...</source>
        <translation>Ouvrir une étude...</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="64"/>
        <source>Recent: none yet</source>
        <translation>Récent : aucun pour l'instant</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="83"/>
        <source>audit</source>
        <translation>audit</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="83"/>
        <source>plan</source>
        <translation>planification</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="88"/>
        <source>Recent:</source>
        <translation>Récent :</translation>
    </message>
</context>
</TS>
