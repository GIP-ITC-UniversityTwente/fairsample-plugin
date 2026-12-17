<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="es_ES">
<context>
    <name>FairSample</name>
    <message>
        <location filename="../core/audit_fields.py" line="36"/>
        <source>How much a drawn shape must overlap the checked shape to count as the same building. A looser overlap (25 %) counts more buildings as found, so both missed and invented buildings go down and some lights can look better. A stricter overlap (75 %) does the opposite. The report always also shows 25, 50 and 75 %, so you can see how much this matters.</source>
        <translation>Cuánto debe solaparse una forma dibujada con la forma comprobada para contar como el mismo edificio. Un solape más flexible (25 %) cuenta más edificios como encontrados, así que bajan tanto los edificios omitidos como los inventados y algunos semáforos pueden verse mejor. Un solape más estricto (75 %) hace lo contrario. El informe muestra siempre también 25, 50 y 75 %, para que vea cuánto importa esta elección.</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="42"/>
        <source>Names of the two columns in your labels file that hold the dataset's class and the checked class of each place. Change them only if your file does not use the standard names (map_label, ref_label).</source>
        <translation>Nombres de las dos columnas de su archivo de etiquetas que contienen la clase del conjunto de datos y la clase verificada de cada lugar. Cámbielos solo si su archivo no usa los nombres estándar (map_label, ref_label).</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="46"/>
        <source>Choose 'around the sample' if the PC runs out of memory: only the parts of the dataset and the reference near the sampled places are read.</source>
        <translation>Elija «alrededor de la muestra» si el PC se queda sin memoria: solo se leen las partes del conjunto de datos y de la referencia cercanas a los lugares muestreados.</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="49"/>
        <source>Around the whole area</source>
        <translation>Alrededor de toda el área</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="50"/>
        <source>Around the sample only</source>
        <translation>Solo alrededor de la muestra</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="29"/>
        <source>These numbers are an estimate from your settings. The exact figures come from the library once the sample is drawn.</source>
        <translation>Estos números son una estimación a partir de su configuración. Las cifras exactas las da la biblioteca una vez extraída la muestra.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="32"/>
        <source>Give the number of places as a whole number above 0, or choose Recommended.</source>
        <translation>Indique el número de lugares como un número entero mayor que 0, o elija Recomendado.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="43"/>
        <source>How narrow the margin of error should be for each group. It sets how many places the Recommended size asks for. It also decides when the results call a group 'too few places to say' (grey, not a verdict): the narrower you ask, the more groups end up grey. It never changes a measured value.</source>
        <translation>Qué tan estrecho debe ser el margen de error de cada grupo. Determina cuántos lugares pide el tamaño Recomendado. También decide cuándo los resultados dicen que un grupo tiene «muy pocos lugares para decidir» (gris, no es un veredicto): cuanto más estrecho lo pida, más grupos quedan en gris. Nunca cambia un valor medido.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="49"/>
        <source>A guess, used only to work out how many places to check. The intervals in the results are measured from your checked places and do not use it.</source>
        <translation>Una suposición, usada solo para calcular cuántos lugares comprobar. Los intervalos de los resultados se miden a partir de los lugares que usted comprobó y no la usan.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="52"/>
        <source>With one guess for every group, 'Optimal allocation (Neyman)' gives the same split as 'In proportion to their size'; this guess does not make it better. The guess still sets the Recommended number of places.</source>
        <translation>Con una sola suposición para todos los grupos, «Reparto óptimo (Neyman)» da el mismo reparto que «En proporción a su tamaño»; esta suposición no lo mejora. Aun así fija el número Recomendado de lugares.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="76"/>
        <source>Reserve places are a share of each group's sample between 0 and 100 %.</source>
        <translation>Los lugares de reserva son una proporción de la muestra de cada grupo, entre 0 y 100 %.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="78"/>
        <source>With reserve places, each group's places are drawn in a random order instead of being spread out over the area. Use them when field teams may not reach some places (unsafe, private, flooded). A place that cannot be reached is then replaced by the next reserve place of its group, strictly in order. 0 % means no reserve places.</source>
        <translation>Con lugares de reserva, los lugares de cada grupo se sortean en un orden aleatorio en lugar de repartirse por la zona. Úselos cuando los equipos de campo puedan no llegar a algunos lugares (inseguros, privados, inundados). Un lugar al que no se puede llegar se sustituye entonces por el siguiente lugar de reserva de su grupo, estrictamente en orden. 0 % significa sin lugares de reserva.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="25"/>
        <source>Same number for every group</source>
        <translation>El mismo número para cada grupo</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="26"/>
        <source>In proportion to their size</source>
        <translation>En proporción a su tamaño</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="27"/>
        <source>Optimal allocation (Neyman)</source>
        <translation>Reparto óptimo (Neyman)</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="32"/>
        <source>Results from a training sample can't be used to report accuracy.</source>
        <translation>Los resultados de una muestra de entrenamiento no se pueden usar para informar de la exactitud.</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="34"/>
        <source>Give the size of one place in metres (a number above 0).</source>
        <translation>Indique el tamaño de un lugar en metros (un número mayor que 0).</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="49"/>
        <source>Only fill this in if your dataset is not in the list. Say what it was made from (for example vhr_imagery or google_open_buildings_v3). FairSample then warns if a group layer was made from the same source. This can only add warnings, never remove one.</source>
        <translation>Rellénelo solo si su conjunto de datos no está en la lista. Indique a partir de qué se hizo (por ejemplo vhr_imagery o google_open_buildings_v3). FairSample avisa entonces si una capa de grupo se hizo a partir de la misma fuente. Solo puede añadir avisos, nunca quitar ninguno.</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="26"/>
        <source>Buildings</source>
        <translation>Edificios</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="26"/>
        <source>Land cover</source>
        <translation>Cobertura del suelo</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="27"/>
        <source>Damage</source>
        <translation>Daños</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="28"/>
        <source>To check accuracy</source>
        <translation>Para comprobar la exactitud</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="29"/>
        <source>To collect training data</source>
        <translation>Para recopilar datos de entrenamiento</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="30"/>
        <source>Small</source>
        <translation>Pequeño</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="30"/>
        <source>Standard</source>
        <translation>Estándar</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="30"/>
        <source>Large</source>
        <translation>Grande</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="119"/>
        <source>The sample's settings file has no CRS or tile size. Run the design again.</source>
        <translation>El archivo de configuración de la muestra no tiene SRC ni tamaño de lugar. Ejecute de nuevo el diseño.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="187"/>
        <source>The outlines file has no CRS.</source>
        <translation>El archivo de contornos no tiene SRC.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="260"/>
        <source>Drawing outlines is for the Buildings audit only.</source>
        <translation>Dibujar contornos solo sirve para la auditoría de Edificios.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="264"/>
        <source>Run the design first to get the places to draw in.</source>
        <translation>Ejecute primero el diseño para obtener los lugares donde dibujar.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="275"/>
        <source>The saved labelling is for another kind of audit. Move inputs/labelling.json out of the study folder to start again.</source>
        <translation>El etiquetado guardado es de otro tipo de auditoría. Mueva inputs/labelling.json fuera de la carpeta del estudio para empezar de nuevo.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="395"/>
        <source>The labels file is open in another program (often Excel). Close it and save again.</source>
        <translation>El archivo de etiquetas está abierto en otro programa (a menudo Excel). Ciérrelo y guarde de nuevo.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="431"/>
        <source>Your reference file has no CRS.</source>
        <translation>Su archivo de referencia no tiene SRC.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="529"/>
        <source>Your outlines are copied into the study. Draw the buildings in the %1 places still to label on the Label step, then run the audit again.</source>
        <translation>Sus contornos se han copiado en el estudio. Dibuje los edificios en los %1 lugares que faltan por etiquetar en el paso Etiquetar y vuelva a ejecutar la auditoría.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="113"/>
        <source>The sample was not found. Run the design first.</source>
        <translation>No se encontró la muestra. Ejecute primero el diseño.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="116"/>
        <source>The sample's settings file could not be read. Run the design again.</source>
        <translation>No se pudo leer el archivo de configuración de la muestra. Ejecute de nuevo el diseño.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="135"/>
        <source>The sample file could not be read. Run the design again.</source>
        <translation>No se pudo leer el archivo de la muestra. Ejecute de nuevo el diseño.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="177"/>
        <source>The outlines file is open in another program. Close it and try again.</source>
        <translation>El archivo de contornos está abierto en otro programa. Ciérrelo e inténtelo de nuevo.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="233"/>
        <source>No outline is inside this place yet. Draw the buildings, or press 'No buildings here'.</source>
        <translation>Todavía no hay ningún contorno dentro de este lugar. Dibuje los edificios o pulse «Aquí no hay edificios».</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="356"/>
        <source>Places not finished yet: %1. Finish them, or mark them 'No buildings here'.</source>
        <translation>Lugares aún sin terminar: %1. Termínelos o márquelos como «Aquí no hay edificios».</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="428"/>
        <source>Your reference file could not be read.</source>
        <translation>No se pudo leer su archivo de referencia.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="474"/>
        <source>Drawing the missing places is for the Buildings audit only.</source>
        <translation>Dibujar los lugares que faltan es solo para la auditoría de Edificios.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="482"/>
        <source>This study's reference does not cover only some places, so there is nothing to add.</source>
        <translation>La referencia de este estudio no cubre solo algunos lugares, así que no hay nada que añadir.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="489"/>
        <source>The groups of this study are counted from your reference, so changing the reference would change the sample. Add the missing buildings to your own reference file instead, then set the reference to 'The whole area'.</source>
        <translation>Los grupos de este estudio se cuentan a partir de su referencia, así que cambiar la referencia cambiaría la muestra. Añada los edificios que faltan a su propio archivo de referencia y ponga la referencia en 'Toda el área'.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="496"/>
        <source>The study already has outlines drawn in FairSample (inputs/reference_buildings.gpkg). Move that file out of the study folder first, so nothing drawn is lost.</source>
        <translation>El estudio ya tiene contornos dibujados en FairSample (inputs/reference_buildings.gpkg). Mueva primero ese archivo fuera de la carpeta del estudio, para no perder nada de lo dibujado.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="506"/>
        <source>These results are from another sample. Run the audit again first.</source>
        <translation>Estos resultados son de otra muestra. Vuelva a ejecutar la auditoría primero.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="240"/>
        <source>This place has %1 outline(s). Delete them first, or press 'Mark place done'.</source>
        <translation>Este lugar tiene %1 contorno(s). Bórrelos primero o pulse «Marcar el lugar como terminado».</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="56"/>
        <source>Every labelled place is marked "Can't tell", so there is nothing to check. Label at least some places on the Label step, with other imagery if needed.</source>
        <translation>Todos los lugares etiquetados están marcados como "No se puede saber", así que no hay nada que comprobar. Etiquete al menos algunos lugares en el paso «Etiquetas», con otras imágenes si es necesario.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="101"/>
        <source>This kind of audit has no place-by-place labels.</source>
        <translation>Este tipo de auditoría no tiene etiquetas lugar por lugar.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="94"/>
        <source>For Buildings the checked reference is the outlines of the buildings you draw in each place, not a class. Place-by-place class labels do not apply.</source>
        <translation>Para Edificios, la referencia comprobada son los contornos de los edificios que usted dibuja en cada lugar, no una clase. Las etiquetas de clase por lugar no se aplican.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="98"/>
        <source>For Land cover you give a class to each of the points in every place (the point grid), not one class per place. Place-by-place class buttons do not apply.</source>
        <translation>Para Cobertura del suelo, usted da una clase a cada uno de los puntos de cada lugar (la cuadrícula de puntos), no una clase por lugar. Los botones de clase por lugar no se aplican.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="568"/>
        <source>Label the sampled places on the Label step (or load labels made elsewhere) first.</source>
        <translation>Etiquete primero los lugares de la muestra en el paso «Etiquetas» (o cargue etiquetas hechas en otro lugar).</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="153"/>
        <source>The sample file has no usable 'unit_id' column.</source>
        <translation>El archivo de la muestra no tiene una columna «unit_id» utilizable.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="156"/>
        <source>The sample file lists a place more than once.</source>
        <translation>El archivo de la muestra enumera un lugar más de una vez.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="485"/>
        <source>Give the list of classes first (at least two) under 'Dataset and reference', then come back to label.</source>
        <translation>Indique primero la lista de clases (al menos dos) en «Conjunto de datos y referencia» y luego vuelva a etiquetar.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="641"/>
        <source>Some labels are not in the class list.</source>
        <translation>Algunas etiquetas no están en la lista de clases.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="644"/>
        <source>Nothing is labelled yet.</source>
        <translation>Todavía no hay nada etiquetado.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="145"/>
        <source>The sample file was not found. Run the design first.</source>
        <translation>No se encontró el archivo de la muestra. Ejecute primero el diseño.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="148"/>
        <source>The sample file is open in another program (often Excel). Close it and try again.</source>
        <translation>El archivo de la muestra está abierto en otro programa (a menudo Excel). Ciérrelo e inténtelo de nuevo.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="199"/>
        <source>The reserve places file is open in another program (often Excel). Close it and try again.</source>
        <translation>El archivo de lugares de reserva está abierto en otro programa (a menudo Excel). Ciérrelo e inténtelo de nuevo.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="203"/>
        <source>The reserve places file could not be read. Run the design again.</source>
        <translation>No se pudo leer el archivo de lugares de reserva. Vuelva a ejecutar el diseño.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="431"/>
        <source>No place to save the labelling.</source>
        <translation>No hay lugar donde guardar el etiquetado.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="467"/>
        <source>The saved labelling has places that are not in this sample (the design was probably drawn again). Move inputs/labelling.json out of the study folder to start again.</source>
        <translation>El etiquetado guardado tiene lugares que no están en esta muestra (probablemente el diseño se volvió a hacer). Mueva inputs/labelling.json fuera de la carpeta del estudio para empezar de nuevo.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="571"/>
        <source>Places with no class yet: %1. Give every place a class on the Label step.</source>
        <translation>Lugares aún sin clase: %1. Dé una clase a cada lugar en el paso «Etiquetas».</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="444"/>
        <source>The labelling file is open in another program. Close it and try again.</source>
        <translation>El archivo de etiquetado está abierto en otro programa. Ciérrelo e inténtelo de nuevo.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="458"/>
        <source>The saved labelling could not be read. Move inputs/labelling.json out of the study folder to start again.</source>
        <translation>No se pudo leer el etiquetado guardado. Mueva inputs/labelling.json fuera de la carpeta del estudio para empezar de nuevo.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="494"/>
        <source>Some saved labels use classes that are no longer in the study's list: %1.</source>
        <translation>Algunas etiquetas guardadas usan clases que ya no están en la lista del estudio: %1.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="556"/>
        <source>The labels file could not be found: %1. Load it again under 'Labels made elsewhere'.</source>
        <translation>No se encontró el archivo de etiquetas: %1. Cárguelo de nuevo en «Etiquetas hechas en otro lugar».</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="613"/>
        <source>The dataset's class of the sampled places could not be read: %1</source>
        <translation>No se pudo leer la clase del conjunto de datos de los lugares de la muestra: %1</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="345"/>
        <source>Place %1 is not in the sample. Places cannot be added after the draw.</source>
        <translation>El lugar %1 no está en la muestra. No se pueden añadir lugares después del sorteo.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="395"/>
        <source>'%1' is not one of this study's classes.</source>
        <translation>«%1» no es una de las clases de este estudio.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="651"/>
        <source>Labelled places with no dataset class: %1. The dataset has nothing there (a dataset of building outlines, for example, leaves most ground empty). Choose what 'Ground the dataset leaves empty counts as', then save again.</source>
        <translation>Lugares etiquetados sin clase del conjunto de datos: %1. El conjunto de datos no tiene nada allí (un conjunto de datos de contornos de edificios, por ejemplo, deja vacía la mayor parte del terreno). Elija «El terreno que el conjunto de datos deja vacío cuenta como» y guarde de nuevo.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="324"/>
        <source>Reserve place %1 of this group is already labelled. Clear it first, then change this place.</source>
        <translation>El lugar de reserva %1 de este grupo ya está etiquetado. Bórrelo primero y luego cambie este lugar.</translation>
    </message>
    <message>
        <location filename="../core/freshness.py" line="23"/>
        <source>FairSample was updated after QGIS loaded it (loaded {loaded}, installed {disk}). This run would use the old version. Restart QGIS to use the new one.</source>
        <translation>FairSample se actualizó después de que QGIS lo cargara (cargado {loaded}, instalado {disk}). Esta ejecución usaría la versión antigua. Reinicie QGIS para usar la nueva.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="41"/>
        <source>The sample needs at least one way to split the area. Keep at least one group set to 'Sampling and results'.</source>
        <translation>La muestra necesita al menos una forma de dividir el área. Mantenga al menos un grupo en «Muestreo y resultados».</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="300"/>
        <source>A place belongs to</source>
        <translation>Un lugar pertenece a</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="301"/>
        <source>Only if the layer was made from another dataset or model (for example google_open_buildings_v3). FairSample then warns if it is too close to the dataset you audit. This can only add warnings.</source>
        <translation>Solo si la capa se hizo a partir de otro conjunto de datos o modelo (por ejemplo google_open_buildings_v3). FairSample avisa entonces si está demasiado cerca del conjunto de datos que usted comprueba. Solo puede añadir avisos.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="305"/>
        <source>Your settings file sets strata.min_units to {n}. That number decides which groups are merged and overrides this one. Change or remove it in the settings file.</source>
        <translation>Su archivo de configuración fija strata.min_units en {n}. Ese número decide qué grupos se fusionan y reemplaza a este. Cámbielo o quítelo en el archivo de configuración.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="308"/>
        <source>Give the smallest group size as a whole number, 1 or more.</source>
        <translation>Indique el tamaño mínimo de un grupo como un número entero, 1 o más.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="40"/>
        <source>Sampling and results</source>
        <translation>Muestreo y resultados</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="40"/>
        <source>Results only</source>
        <translation>Solo resultados</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="34"/>
        <source>no clear gap</source>
        <translation>ninguna brecha clara</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="35"/>
        <source>possible gap</source>
        <translation>posible brecha</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="36"/>
        <source>clear gap</source>
        <translation>brecha clara</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="37"/>
        <source>not enough data</source>
        <translation>datos insuficientes</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="38"/>
        <source>see technical report</source>
        <translation>ver el informe técnico</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="43"/>
        <source>No clear gap: within {pp} points of the best group, or the difference cannot be told apart from chance.</source>
        <translation>Ninguna brecha clara: a menos de {pp} puntos del mejor grupo, o la diferencia no se distingue del azar.</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="45"/>
        <source>Possible gap: {pp} points or more worse than the best group, but not certain. More samples would tell.</source>
        <translation>Posible brecha: {pp} puntos o más por debajo del mejor grupo, pero no es seguro. Más muestras lo aclararían.</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="47"/>
        <source>Clear gap: worse than the best group, and the 95 % interval on the difference excludes zero.</source>
        <translation>Brecha clara: peor que el mejor grupo, y el intervalo del 95 % de la diferencia excluye el cero.</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="49"/>
        <source>Not enough data: too few places to tell. This is not the same as low accuracy.</source>
        <translation>Datos insuficientes: muy pocos lugares para decidir. No es lo mismo que una exactitud baja.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="137"/>
        <source>List the dataset's classes (press 'Read classes from the dataset').</source>
        <translation>Indique las clases del conjunto de datos (pulse «Leer las clases del conjunto de datos»).</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="141"/>
        <source>Every class needs a name.</source>
        <translation>Cada clase necesita un nombre.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="97"/>
        <source>Choose the dataset you want to audit first.</source>
        <translation>Elija primero el conjunto de datos que quiere auditar.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="148"/>
        <source>Every class needs the dataset's value (a number).</source>
        <translation>Cada clase necesita el valor del conjunto de datos (un número).</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="239"/>
        <source>The dataset does not cover the whole study area (%1% of it is outside the dataset). Places drawn there have no dataset class, so the audit will refuse them. Use a dataset that covers the whole study area, or a smaller study area, before you run the design.</source>
        <translation>El conjunto de datos no cubre toda la zona de estudio (el %1 % queda fuera del conjunto de datos). Los lugares tomados allí no tienen clase del conjunto de datos, así que la auditoría los rechazará. Use un conjunto de datos que cubra toda la zona de estudio, o una zona de estudio más pequeña, antes de ejecutar el diseño.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="104"/>
        <source>Choose the field with the dataset's class first.</source>
        <translation>Elija primero el campo con la clase del conjunto de datos.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="144"/>
        <source>Each class name may be used once: %1</source>
        <translation>Cada nombre de clase solo puede usarse una vez: %1</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="152"/>
        <source>Each dataset value may be used once: %1</source>
        <translation>Cada valor del conjunto de datos solo puede usarse una vez: %1</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="122"/>
        <source>The field has more than %1 different values, so it does not look like a class field.</source>
        <translation>El campo tiene más de %1 valores distintos, así que no parece un campo de clases.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="130"/>
        <source>The dataset's classes could not be read: %1</source>
        <translation>No se pudieron leer las clases del conjunto de datos: %1</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="67"/>
        <source>The dataset has more than %1 different values, so it does not look like a dataset of classes.</source>
        <translation>El conjunto de datos tiene más de %1 valores distintos, así que no parece un conjunto de datos de clases.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="77"/>
        <source>Choose how the dataset's class of a place is read.</source>
        <translation>Elija cómo se lee la clase del conjunto de datos en un lugar.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="137"/>
        <source>Choose the dataset you want to audit first (under 'Dataset and reference').</source>
        <translation>Elija primero el conjunto de datos que quiere auditar (en «Conjunto de datos y referencia»).</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="161"/>
        <source>Run the design first to get the places to label.</source>
        <translation>Ejecute primero el diseño para obtener los lugares que etiquetar.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="85"/>
        <source>The settings file is open in another program. Close it and try again.</source>
        <translation>El archivo de configuración está abierto en otro programa. Ciérrelo e inténtelo de nuevo.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="146"/>
        <source>The dataset is a raster: give the dataset value of each class under 'Classes' on the Product step first.</source>
        <translation>El conjunto de datos es un ráster: indique primero el valor del conjunto de datos de cada clase en «Clases» en el paso «Producto».</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="151"/>
        <source>Choose the field with the dataset's class under 'Classes' on the Product step.</source>
        <translation>Elija el campo con la clase del conjunto de datos en «Clases» en el paso «Producto».</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="140"/>
        <source>The dataset file could not be found: %1</source>
        <translation>No se encontró el archivo del conjunto de datos: %1</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="155"/>
        <source>The dataset has no field '%1'. Choose the field that holds its class.</source>
        <translation>El conjunto de datos no tiene el campo «%1». Elija el campo que contiene su clase.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="192"/>
        <source>Places with no value in the dataset: %1 (for example unit_id %2). The dataset does not reach them. Use a dataset that covers the whole study area, then run the design again. If the dataset leaves this ground empty on purpose, choose what 'Ground the dataset leaves empty counts as' on the Label step.</source>
        <translation>Lugares sin valor en el conjunto de datos: %1 (por ejemplo unit_id %2). El conjunto de datos no llega hasta ellos. Use un conjunto de datos que cubra toda la zona de estudio y vuelva a ejecutar el diseño. Si el conjunto de datos deja ese terreno vacío a propósito, elija «El terreno que el conjunto de datos deja vacío cuenta como» en el paso «Etiquetas».</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="116"/>
        <source>This place has no points.</source>
        <translation>Este lugar no tiene puntos.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="118"/>
        <source>Every point needs one of the study's classes first.</source>
        <translation>Cada punto necesita primero una de las clases del estudio.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="285"/>
        <source>The point grid is for the Land cover audit only.</source>
        <translation>La cuadrícula de puntos solo sirve para la auditoría de Cobertura del suelo.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="340"/>
        <source>No place is complete yet.</source>
        <translation>Todavía no hay ningún lugar completo.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="143"/>
        <source>The points file is open in another program. Close it and try again.</source>
        <translation>El archivo de puntos está abierto en otro programa. Ciérrelo e inténtelo de nuevo.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="155"/>
        <source>The points file could not be read.</source>
        <translation>No se pudo leer el archivo de puntos.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="346"/>
        <source>%1 finished places have no dataset shares.</source>
        <translation>%1 lugares terminados no tienen proporciones del conjunto de datos.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="421"/>
        <source>Places not finished yet: %1. Give every point of every place a class.</source>
        <translation>Lugares aún sin terminar: %1. Dé una clase a cada punto de cada lugar.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="39"/>
        <source>Choose the FairSample offline pack</source>
        <translation>Elegir el paquete sin conexión de FairSample</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="47"/>
        <source>FairSample: installation</source>
        <translation>FairSample: instalación</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="56"/>
        <source>Install missing packages</source>
        <translation>Instalar los paquetes que faltan</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="59"/>
        <source>Install from file...</source>
        <translation>Instalar desde un archivo...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="60"/>
        <source>For PCs without internet: choose the FairSample offline pack (.zip).</source>
        <translation>Para PC sin internet: elija el paquete sin conexión de FairSample (.zip).</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="73"/>
        <source>Everything FairSample needs is installed.</source>
        <translation>Todo lo que FairSample necesita está instalado.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="74"/>
        <source>FairSample needs a few extra packages. They go into a folder in your QGIS profile; nothing else on your PC changes.</source>
        <translation>FairSample necesita algunos paquetes adicionales. Se colocan en una carpeta de su perfil de QGIS; nada más en su PC cambia.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="77"/>
        <source>Folder: {folder}</source>
        <translation>Carpeta: {folder}</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="52"/>
        <source>FairSample: check installation</source>
        <translation>FairSample: comprobar la instalación</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="58"/>
        <source>Checking ...</source>
        <translation>Comprobando ...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="64"/>
        <source>Check again</source>
        <translation>Comprobar de nuevo</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="66"/>
        <source>Copy report for support</source>
        <translation>Copiar el informe para soporte</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="89"/>
        <source>Checking ... this can take up to a minute.</source>
        <translation>Comprobando ... esto puede tardar hasta un minuto.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="113"/>
        <source>The check did not finish. Use Check again.</source>
        <translation>La comprobación no terminó. Use Comprobar de nuevo.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="135"/>
        <source>Report copied.</source>
        <translation>Informe copiado.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="119"/>
        <source>Everything FairSample needs is installed and working.</source>
        <translation>Todo lo que FairSample necesita está instalado y funciona.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="115"/>
        <source>{n} problem(s) found. Suggested: {actions}.</source>
        <translation>{n} problema(s) encontrado(s). Sugerencia: {actions}.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="22"/>
        <source>Reinstall</source>
        <translation>Reinstalar</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="23"/>
        <source>Download and install rasterio and the FairSample library again into the plugin's own folder.</source>
        <translation>Descarga e instala de nuevo rasterio y la biblioteca FairSample en la carpeta propia del complemento.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="27"/>
        <source>For PCs without internet: choose the FairSample offline pack (.zip). Nothing is downloaded.</source>
        <translation>Para PC sin internet: elija el paquete sin conexión de FairSample (.zip). No se descarga nada.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="46"/>
        <source>rasterio</source>
        <translation>rasterio</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="47"/>
        <source>the FairSample library</source>
        <translation>la biblioteca FairSample</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="51"/>
        <source>This downloads again into the plugin's own folder: %1. Nothing else on your PC changes. Continue?</source>
        <translation>Esto vuelve a descargar en la carpeta propia del complemento: %1. Nada más cambia en su PC. ¿Continuar?</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="53"/>
        <source> and </source>
        <translation> y </translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="26"/>
        <source>FairSample: download the dataset</source>
        <translation>FairSample: descargar el conjunto de datos</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="29"/>
        <source>FairSample downloads only the tiles over your area and keeps the buildings in it. Check the size before you start.</source>
        <translation>FairSample descarga solo los mosaicos sobre su área y conserva los edificios que hay en ella. Compruebe el tamaño antes de empezar.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="39"/>
        <source>Dataset</source>
        <translation>Conjunto de datos</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="57"/>
        <source>Download</source>
        <translation>Descargar</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="60"/>
        <source>Cancel</source>
        <translation>Cancelar</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="74"/>
        <source>Checking the size of the download...</source>
        <translation>Comprobando el tamaño de la descarga...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="108"/>
        <source>Downloading...</source>
        <translation>Descargando...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="131"/>
        <source>Cancelling...</source>
        <translation>Cancelando...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="92"/>
        <source>Release: {release}&lt;br&gt;Size: {size} in {n} tile(s)&lt;br&gt;Licence: {licence}&lt;br&gt;Credit: {attr}</source>
        <translation>Versión: {release}&lt;br&gt;Tamaño: {size} en {n} mosaico(s)&lt;br&gt;Licencia: {licence}&lt;br&gt;Crédito: {attr}</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="97"/>
        <source>Warning: {w}</source>
        <translation>Aviso: {w}</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="38"/>
        <source>e.g. Kigali 2026</source>
        <translation>p. ej. Kigali 2026</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="41"/>
        <source>e.g. SAM3 roofs Kigali 30 cm</source>
        <translation>p. ej. SAM3 tejados Kigali 30 cm</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="49"/>
        <source>Study name *</source>
        <translation>Nombre del estudio *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="50"/>
        <source>Folder *</source>
        <translation>Carpeta *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="80"/>
        <source>Study folder</source>
        <translation>Carpeta del estudio</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="29"/>
        <source>New study: plan where to collect samples</source>
        <translation>Nuevo estudio: planificar dónde recoger muestras</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="31"/>
        <source>New study: audit an existing dataset</source>
        <translation>Nuevo estudio: auditar un conjunto de datos existente</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="51"/>
        <source>Name of the dataset the samples are for *</source>
        <translation>Nombre del conjunto de datos para el que son las muestras *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="52"/>
        <source>Name of the dataset being audited *</source>
        <translation>Nombre del conjunto de datos que se comprueba *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="55"/>
        <source>The samples will be used to audit (or train) this dataset. FairSample uses its name to warn you when the dataset and the groups come from the same data.</source>
        <translation>Las muestras servirán para auditar (o entrenar) este conjunto de datos. FairSample usa su nombre para avisarle cuando el conjunto de datos y los grupos provienen de los mismos datos.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="22"/>
        <source>FairSample: notes</source>
        <translation>FairSample: notas</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="31"/>
        <source>A group</source>
        <translation>Un grupo</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="32"/>
        <source>A place</source>
        <translation>Un lugar</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="42"/>
        <source>Write the note here</source>
        <translation>Escriba la nota aquí</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="46"/>
        <source>Save note</source>
        <translation>Guardar la nota</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="48"/>
        <source>Remove note</source>
        <translation>Quitar la nota</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="64"/>
        <source>Close</source>
        <translation>Cerrar</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="26"/>
        <source>Notes are for you and your readers. They never change a number or the sample.</source>
        <translation>Las notas son para usted y sus lectores. Nunca cambian un número ni la muestra.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="36"/>
        <source>Note on</source>
        <translation>Nota sobre</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="59"/>
        <source>&lt;b&gt;Notes so far&lt;/b&gt;</source>
        <translation>&lt;b&gt;Notas hasta ahora&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="92"/>
        <source>Place number (unit_id)</source>
        <translation>Número del lugar (unit_id)</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="125"/>
        <source>Saved the note on {kind} {key}.</source>
        <translation>Nota guardada sobre {kind} {key}.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="72"/>
        <source>Could not read the groups: {error}</source>
        <translation>No se pudieron leer los grupos: {error}</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Area</source>
        <translation>Área</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Product</source>
        <translation>Producto</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Groups</source>
        <translation>Grupos</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Size</source>
        <translation>Tamaño</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="35"/>
        <source>Sample</source>
        <translation>Muestra</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="35"/>
        <source>Label</source>
        <translation>Etiquetas</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="35"/>
        <source>Results</source>
        <translation>Resultados</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="52"/>
        <source>Settings file</source>
        <translation>Archivo de configuración</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="94"/>
        <source>Show</source>
        <translation>Mostrar</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="262"/>
        <source>Validate checks the settings; Budget shows how many places to label.</source>
        <translation>Validar comprueba la configuración; Presupuesto muestra cuántos lugares hay que etiquetar.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="267"/>
        <source>Validate</source>
        <translation>Validar</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="268"/>
        <source>Check the settings file. Refusals cannot be overridden.</source>
        <translation>Comprobar el archivo de configuración. Los rechazos no se pueden anular.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="271"/>
        <source>Budget</source>
        <translation>Presupuesto</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="273"/>
        <source>How many places you will need to label</source>
        <translation>Cuántos lugares tendrá que etiquetar</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="280"/>
        <source>Back</source>
        <translation>Atrás</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="281"/>
        <source>Next</source>
        <translation>Siguiente</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="284"/>
        <source>Run audit</source>
        <translation>Ejecutar la auditoría</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="285"/>
        <source>Measure the dataset against the reference (runs in the background; Cancel in the task list)</source>
        <translation>Medir el conjunto de datos frente a la referencia (se ejecuta en segundo plano; Cancelar en la lista de tareas)</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="289"/>
        <source>Run design</source>
        <translation>Ejecutar el diseño</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="290"/>
        <source>Draw the sample (runs in the background; Cancel in the task list)</source>
        <translation>Sortear la muestra (se ejecuta en segundo plano; Cancelar en la lista de tareas)</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="376"/>
        <source>Working...</source>
        <translation>Trabajando...</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="429"/>
        <source>Restart QGIS</source>
        <translation>Reiniciar QGIS</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="431"/>
        <source>Run anyway</source>
        <translation>Ejecutar de todos modos</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="507"/>
        <source>Your drawn outlines are filled in as the reference. Choose the dataset you are auditing, then save.</source>
        <translation>Sus contornos dibujados se han indicado como referencia. Elija el conjunto de datos que está auditando y luego guarde.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="533"/>
        <source>FairSample</source>
        <translation>FairSample</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="608"/>
        <source>Open study</source>
        <translation>Abrir un estudio</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="623"/>
        <source>How do you want to work with this study?</source>
        <translation>¿Cómo quiere trabajar con este estudio?</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="624"/>
        <source>Audit an existing dataset</source>
        <translation>Auditar un conjunto de datos existente</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="626"/>
        <source>Plan where to collect samples</source>
        <translation>Planificar dónde recoger muestras</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="373"/>
        <source>Open a study settings file first.</source>
        <translation>Abra primero un archivo de configuración de estudio.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="480"/>
        <source>Audit</source>
        <translation>Auditar</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="480"/>
        <source>Plan</source>
        <translation>Planificar</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="483"/>
        <source>Switch to Plan mode</source>
        <translation>Cambiar al modo Planificar</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="484"/>
        <source>Switch to Audit mode</source>
        <translation>Cambiar al modo Auditar</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="249"/>
        <source>&lt;b&gt;Step {n}: {name}&lt;/b&gt;&lt;br&gt;Not built yet.</source>
        <translation>&lt;b&gt;Paso {n}: {name}&lt;/b&gt;&lt;br&gt;Aún no está hecho.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="79"/>
        <source>Could not open the file: {error}</source>
        <translation>No se pudo abrir el archivo: {error}</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="76"/>
        <source>STUDY</source>
        <translation>ESTUDIO</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="79"/>
        <source>No study open</source>
        <translation>Ningún estudio abierto</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="92"/>
        <source>Studies</source>
        <translation>Estudios</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="98"/>
        <source>Back to the start screen: open or create another study</source>
        <translation>Volver a la pantalla de inicio: abrir o crear otro estudio</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="122"/>
        <source>Settings: check installation</source>
        <translation>Configuración: comprobar la instalación</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="233"/>
        <source>Step {n} of {total}</source>
        <translation>Paso {n} de {total}</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="253"/>
        <source>{step}: create a sample first.</source>
        <translation>{step}: cree primero una muestra.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="25"/>
        <source>&lt;b&gt;Only audit inside these areas (optional)&lt;/b&gt;. Add one row per area, with the reason. With several rows, places inside any of them are kept.</source>
        <translation>&lt;b&gt;Auditar solo dentro de estas áreas (opcional)&lt;/b&gt;. Añada una fila por área, con el motivo. Con varias filas, se conservan los lugares dentro de cualquiera de ellas.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="28"/>
        <source>&lt;b&gt;Only sample inside these areas (optional)&lt;/b&gt;. Add one row per area, with the reason. With several rows, places inside any of them are kept.</source>
        <translation>&lt;b&gt;Muestrear solo dentro de estas áreas (opcional)&lt;/b&gt;. Añada una fila por área, con el motivo. Con varias filas, se conservan los lugares dentro de cualquiera de ellas.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="46"/>
        <source>Where do you want to check the dataset? Choose the area your team will cover.</source>
        <translation>¿Dónde quiere comprobar el conjunto de datos? Elija el área que cubrirá su equipo.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="51"/>
        <source>A layer in this project</source>
        <translation>Una capa de este proyecto</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="52"/>
        <source>A file on my computer</source>
        <translation>Un archivo de mi ordenador</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="59"/>
        <source>Shapefile, GeoPackage or GeoJSON</source>
        <translation>Shapefile, GeoPackage o GeoJSON</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="69"/>
        <source>Copy files into the study folder (recommended, keeps the study portable)</source>
        <translation>Copiar los archivos a la carpeta del estudio (recomendado, mantiene el estudio portátil)</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="80"/>
        <source>Add an area to keep...</source>
        <translation>Añadir un área que conservar...</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="83"/>
        <source>Places outside every area you keep are left out. Marking areas to leave out (for example unsafe places) is not available yet. This is decided before the places are drawn. You cannot add places by hand afterwards.</source>
        <translation>Los lugares fuera de todas las áreas que conserva se descartan. Marcar áreas que excluir (por ejemplo lugares inseguros) aún no es posible. Esto se decide antes de sortear los lugares. No se pueden añadir lugares a mano después.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="90"/>
        <source>Check and save</source>
        <translation>Comprobar y guardar</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="163"/>
        <source>Why only this area? (e.g. 'built-up area 2020', 'project districts')</source>
        <translation>¿Por qué solo esta área? (p. ej. «área urbanizada 2020», «distritos del proyecto»)</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="165"/>
        <source>Remove</source>
        <translation>Quitar</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="198"/>
        <source>Choose the area</source>
        <translation>Elegir el área</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="100"/>
        <source>Where do you want to audit the dataset? Choose the area your team will cover.</source>
        <translation>¿Dónde quiere auditar el conjunto de datos? Elija el área que cubrirá su equipo.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="102"/>
        <source>Where do you want to collect samples? Choose the area your team will cover.</source>
        <translation>¿Dónde quiere recoger muestras? Elija el área que cubrirá su equipo.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="219"/>
        <source>Create or open a study first.</source>
        <translation>Cree o abra primero un estudio.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="232"/>
        <source>Note: {note}</source>
        <translation>Nota: {note}</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="48"/>
        <source>Zoom to place</source>
        <translation>Zoom al lugar</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="53"/>
        <source>Start drawing</source>
        <translation>Empezar a dibujar</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="57"/>
        <source>Mark place done</source>
        <translation>Marcar el lugar como terminado</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="58"/>
        <source>No buildings here</source>
        <translation>Aquí no hay edificios</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="59"/>
        <source>Can't tell</source>
        <translation>No se puede saber</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="63"/>
        <source>Could not reach this place</source>
        <translation>No se pudo llegar a este lugar</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="64"/>
        <source>The place cannot be visited (unsafe, private, flooded). The next reserve place of its group is added to the end of the list.</source>
        <translation>No se puede visitar el lugar (inseguro, privado, inundado). El siguiente lugar de reserva de su grupo se añade al final de la lista.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="71"/>
        <source>Use my outlines as the reference</source>
        <translation>Usar mis contornos como referencia</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="74"/>
        <source>Show my outlines on the map</source>
        <translation>Mostrar mis contornos en el mapa</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="75"/>
        <source>Adds the layer 'Buildings you draw' again if it was removed, turns it on and zooms to your outlines</source>
        <translation>Vuelve a añadir la capa «Buildings you draw» si se quitó, la activa y hace zoom a sus contornos</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="95"/>
        <source>These outlines are training data: they are saved in the study folder (inputs/reference_buildings.gpkg). Never use them to audit a dataset trained on them.</source>
        <translation>Estos contornos son datos de entrenamiento: están guardados en la carpeta del estudio (inputs/reference_buildings.gpkg). Nunca los use para auditar un conjunto de datos entrenado con ellos.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="308"/>
        <source>done</source>
        <translation>terminado</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="308"/>
        <source>no buildings here</source>
        <translation>aquí no hay edificios</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="309"/>
        <source>can't tell</source>
        <translation>no se puede saber</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="309"/>
        <source>not yet</source>
        <translation>todavía no</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="310"/>
        <source>could not reach</source>
        <translation>no se pudo llegar</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="117"/>
        <source>Audit a dataset against these outlines</source>
        <translation>Auditar un conjunto de datos con estos contornos</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="118"/>
        <source>Your outlines are saved in the study folder. This opens the study in Audit mode with them as the reference; you then choose the dataset you are auditing.</source>
        <translation>Sus contornos están guardados en la carpeta del estudio. Esto abre el estudio en modo Auditar con ellos como referencia; después elige el conjunto de datos que está auditando.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="183"/>
        <source>The outlines file could not be opened.</source>
        <translation>No se pudo abrir el archivo de contornos.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="240"/>
        <source>No outlines drawn yet. The layer 'Buildings you draw' is on the map, ready for drawing.</source>
        <translation>Aún no hay contornos dibujados. La capa «Buildings you draw» está en el mapa, lista para dibujar.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="256"/>
        <source>Stop drawing</source>
        <translation>Dejar de dibujar</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="389"/>
        <source>Choose the dataset you are auditing under 'Dataset and reference' on the Product step first, then use your outlines as the reference.</source>
        <translation>Elija primero el conjunto de datos que está auditando en «Conjunto de datos y referencia» en el paso «Producto» y luego use sus contornos como referencia.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="394"/>
        <source>Saved: the audit now uses your outlines as the reference.</source>
        <translation>Guardado: la auditoría ahora usa sus contornos como referencia.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="141"/>
        <source>Draw the outline of every building you see in each place, then press 'Mark place done'. If there are none, press 'No buildings here'. Keep the dataset's own buildings hidden while you draw. </source>
        <translation>Dibuje el contorno de cada edificio que vea en cada lugar y luego pulse «Marcar el lugar como terminado». Si no hay ninguno, pulse «Aquí no hay edificios». Mantenga ocultos los edificios del propio conjunto de datos mientras dibuja. </translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="268"/>
        <source>The outlines could not be saved. Is the file open in another program?</source>
        <translation>No se pudieron guardar los contornos. ¿Está el archivo abierto en otro programa?</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="238"/>
        <source>Your outlines are on the map in the layer 'Buildings you draw': %1 drawn.</source>
        <translation>Sus contornos están en el mapa en la capa «Buildings you draw»: %1 dibujados.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="156"/>
        <source>Drawing outlines is not available: %1</source>
        <translation>Dibujar contornos no está disponible: %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="311"/>
        <source>Place %1 of %2 (unit_id %3): %4</source>
        <translation>Lugar %1 de %2 (unit_id %3): %4</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="319"/>
        <source>drawn %1, no buildings %2, can't tell %3, not yet %4 of %5</source>
        <translation>dibujados %1, sin edificios %2, no se puede saber %3, todavía no %4 de %5</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="395"/>
        <source>This place is marked as not reached. Its group has no reserve place left, so the audit counts it as missing in its group.</source>
        <translation>Este lugar se ha marcado como no alcanzado. Su grupo no tiene más lugares de reserva, así que la auditoría lo cuenta como faltante en su grupo.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="69"/>
        <source>Next unfinished</source>
        <translation>Siguiente sin terminar</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="70"/>
        <source>Go to the next place with no class yet or marked "Can't tell".</source>
        <translation>Ir al siguiente lugar sin clase o marcado como "No se puede saber".</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="84"/>
        <source>Save a copy of the labels...</source>
        <translation>Guardar una copia de las etiquetas...</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="85"/>
        <source>Optional. Run audit writes the labels file itself from your labelling.</source>
        <translation>Opcional. "Ejecutar la auditoría" escribe por sí mismo el archivo de etiquetas a partir de su etiquetado.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="126"/>
        <source>Label each sampled place. Look only at the image; the dataset's own answer is not shown.</source>
        <translation>Etiquete cada lugar muestreado. Mire solo la imagen; la respuesta del propio conjunto de datos no se muestra.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="335"/>
        <source>Save a copy of the labels</source>
        <translation>Guardar una copia de las etiquetas</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="388"/>
        <source>Could not reach: %1. Reserve places in use: %2.</source>
        <translation>No alcanzados: %1. Lugares de reserva en uso: %2.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="363"/>
        <source>Saved %1 labelled places to %2. Places marked "Can't tell" or not reached are in the file with no class; the audit leaves them out.</source>
        <translation>Se guardaron %1 lugares etiquetados en %2. Los lugares marcados como "No se puede saber" o no alcanzados están en el archivo sin clase; la auditoría los deja fuera.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="368"/>
        <source>The dataset's class is NOT in the file: %1</source>
        <translation>La clase del conjunto de datos NO está en el archivo: %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="382"/>
        <source>(reserve %1 of group %2)</source>
        <translation>(reserva %1 del grupo %2)</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="189"/>
        <source>no class yet</source>
        <translation>aún sin clase</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="398"/>
        <source>This place is marked as not reached. Reserve place %1 of its group was added as place %2 of %3.</source>
        <translation>Este lugar se ha marcado como no alcanzado. El lugar de reserva %1 de su grupo se añadió como lugar %2 de %3.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="217"/>
        <source>Unfinished: place %1</source>
        <translation>Sin terminar: lugar %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="205"/>
        <source>done %1, skipped %2, remaining %3 of %4</source>
        <translation>terminados %1, omitidos %2, restantes %3 de %4</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="190"/>
        <source>Place %1 of %2 (unit_id %3)</source>
        <translation>Lugar %1 de %2 (unit_id %3)</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="124"/>
        <source>Your own layer</source>
        <translation>Su propia capa</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="148"/>
        <source>Split the numbers into:</source>
        <translation>Dividir los números según:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="171"/>
        <source>Advanced</source>
        <translation>Avanzado</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="191"/>
        <source>only if it came from another dataset</source>
        <translation>solo si procede de otro conjunto de datos</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="311"/>
        <source>Advanced: smallest group size</source>
        <translation>Avanzado: tamaño mínimo de un grupo</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="61"/>
        <source>Use for:</source>
        <translation>Usar para:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="127"/>
        <source>Any polygon layer: districts, remoteness, damage, assistance received.</source>
        <translation>Cualquier capa de polígonos: distritos, lejanía, daños, asistencia recibida.</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="133"/>
        <source>Layer:</source>
        <translation>Capa:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="139"/>
        <source>Field:</source>
        <translation>Campo:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="189"/>
        <source>What was this layer made from?</source>
        <translation>¿A partir de qué se hizo esta capa?</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="293"/>
        <source>Which socio-economic or geographic areas do you want to compare?&lt;br&gt;The sample will cover each group fairly, and results are reported per group.</source>
        <translation>¿Qué zonas socioeconómicas o geográficas quiere comparar?&lt;br&gt;La muestra cubrirá cada grupo de forma justa y los resultados se informan por grupo.</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="319"/>
        <source>Smallest group size (places); smaller groups are merged</source>
        <translation>Tamaño mínimo de un grupo (lugares); los grupos más pequeños se fusionan</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="73"/>
        <source>Detail:</source>
        <translation>Detalle:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="53"/>
        <source>How is this group made, and what are its limits?</source>
        <translation>¿Cómo se forma este grupo y cuáles son sus límites?</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="34"/>
        <source>Only needed if you have no reference for the sampled places. With a reference file chosen on the Product step, go straight to Run audit.</source>
        <translation>Solo es necesario si no tiene referencia para los lugares de la muestra. Con un archivo de referencia elegido en el paso «Producto», vaya directamente a "Ejecutar la auditoría".</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="46"/>
        <source>What to show under the places while you label. Choosing one hides the other backgrounds in the list.</source>
        <translation>Lo que se muestra bajo los lugares mientras etiqueta. Elegir uno oculta los demás fondos de la lista.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="52"/>
        <source>For satellite imagery, add it to the project as an XYZ layer (Browser panel: XYZ Tiles, New Connection), then choose it here. Use only imagery whose terms allow your use.</source>
        <translation>Para imágenes de satélite, añádalas al proyecto como capa XYZ (panel Navegador: Teselas XYZ, Nueva conexión) y elíjalas aquí. Use solo imágenes cuyas condiciones permitan su uso.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="63"/>
        <source>OpenStreetMap is for finding your way. Draw what you see on the imagery, not the OpenStreetMap outlines. If the dataset you audit comes from OpenStreetMap, do not use it here.</source>
        <translation>OpenStreetMap sirve para orientarse. Dibuje lo que ve en las imágenes, no los contornos de OpenStreetMap. Si el conjunto de datos que audita procede de OpenStreetMap, no lo use aquí.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="85"/>
        <source>Labels made elsewhere</source>
        <translation>Etiquetas hechas en otro lugar</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="110"/>
        <source>Column with the dataset's class</source>
        <translation>Columna con la clase del conjunto de datos</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="111"/>
        <source>Column with the checked class</source>
        <translation>Columna con la clase comprobada</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="117"/>
        <source>Load labels</source>
        <translation>Cargar etiquetas</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="140"/>
        <source>Choose file</source>
        <translation>Elegir archivo</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="204"/>
        <source>None</source>
        <translation>Ninguno</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="293"/>
        <source>Loading...</source>
        <translation>Cargando...</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="322"/>
        <source>The audit will use this file.</source>
        <translation>La auditoría usará este archivo.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="44"/>
        <source>Background:</source>
        <translation>Fondo:</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="93"/>
        <source>Load the labels you interpreted for the sample tiles. Each row must keep the &lt;i&gt;unit_id&lt;/i&gt; from the sample file.</source>
        <translation>Cargue las etiquetas que interpretó para los lugares de la muestra. Cada fila debe conservar el &lt;i&gt;unit_id&lt;/i&gt; del archivo de la muestra.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="220"/>
        <source>The background could not be added. Check the internet connection, or add your own imagery layer.</source>
        <translation>No se pudo añadir el fondo. Compruebe la conexión a internet o añada su propia capa de imágenes.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="231"/>
        <source>Credit: %1. Keep this credit on screenshots or maps you share.</source>
        <translation>Crédito: %1. Mantenga este crédito en las capturas de pantalla o mapas que comparta.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="289"/>
        <source>Not loaded.</source>
        <translation>No cargado.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="89"/>
        <source>Click a point on the map</source>
        <translation>Haga clic en un punto del mapa</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="97"/>
        <source>Save labels file...</source>
        <translation>Guardar el archivo de etiquetas...</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="346"/>
        <source>in progress</source>
        <translation>en curso</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="405"/>
        <source>The class could not be saved. Is the points file open in another program?</source>
        <translation>No se pudo guardar la clase. ¿Está el archivo de puntos abierto en otro programa?</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="530"/>
        <source>Save labels file</source>
        <translation>Guardar el archivo de etiquetas</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="132"/>
        <source>Look at each point on the image and give it one class: click the point, then a class button or the class's number key. A place is finished when all its points have a class; if you cannot tell, press "Can't tell" for the whole place. Only the image is shown, not the dataset's own answer.</source>
        <translation>Mire cada punto en la imagen y asígnele una clase: haga clic en el punto y luego en un botón de clase o en la tecla numérica de la clase. Un lugar está terminado cuando todos sus puntos tienen clase; si no puede decidirlo, pulse «No se puede saber» para todo el lugar. Solo se muestra la imagen, no la respuesta del propio conjunto de datos.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="179"/>
        <source>The points file could not be opened.</source>
        <translation>No se pudo abrir el archivo de puntos.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="199"/>
        <source>not set</source>
        <translation>sin definir</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="556"/>
        <source>Saved the class shares of %1 finished places to %2. Places marked "Can't tell" are in the file with no shares; the audit leaves them out. Places not finished are not in the file.</source>
        <translation>Se guardaron las proporciones de clase de %1 lugares terminados en %2. Los lugares marcados como "No se puede saber" están en el archivo sin proporciones; la auditoría los deja fuera. Los lugares no terminados no están en el archivo.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="562"/>
        <source>The dataset's shares are NOT in the file, so the audit cannot use it yet: %1</source>
        <translation>Las proporciones del conjunto de datos NO están en el archivo, así que la auditoría aún no puede usarlo: %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="149"/>
        <source>The point grid is not available: %1</source>
        <translation>La cuadrícula de puntos no está disponible: %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="354"/>
        <source>Point %1 of %2: %3 (points with a class: %4)</source>
        <translation>Punto %1 de %2: %3 (puntos con clase: %4)</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="369"/>
        <source>done %1, can't tell %2, remaining %3 of %4</source>
        <translation>terminados %1, no se puede saber %2, restantes %3 de %4</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="21"/>
        <source>The dataset's class (read when you run the audit)</source>
        <translation>La clase del conjunto de datos (se lee al ejecutar la auditoría)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="31"/>
        <source>Field with the dataset's class</source>
        <translation>Campo con la clase del conjunto de datos</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="34"/>
        <source>At the centre of the place</source>
        <translation>En el centro del lugar</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="35"/>
        <source>Covering most of the place</source>
        <translation>La que cubre la mayor parte del lugar</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="36"/>
        <source>The dataset's class of a place is</source>
        <translation>La clase del conjunto de datos de un lugar es</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="41"/>
        <source>Ground the dataset leaves empty counts as</source>
        <translation>El terreno que el conjunto de datos deja vacío cuenta como</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="71"/>
        <source>(not counted: refuse)</source>
        <translation>(no se cuenta: rechazar)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="72"/>
        <source>(no class)</source>
        <translation>(sin clase)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="79"/>
        <source>Choose the dataset under 'Dataset and reference' first.</source>
        <translation>Elija primero el conjunto de datos en «Conjunto de datos y referencia».</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="82"/>
        <source>The dataset is a raster: the dataset value of each class is set under 'Classes' on the Product step.</source>
        <translation>El conjunto de datos es un ráster: el valor del conjunto de datos de cada clase se indica en «Clases» en el paso «Producto».</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="86"/>
        <source>Only read when you run the audit, so the dataset's answer is never shown while you label.</source>
        <translation>Solo se lee al ejecutar la auditoría, así que la respuesta del conjunto de datos nunca se muestra mientras etiqueta.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="252"/>
        <source>The class buttons on the Label step follow this order.</source>
        <translation>Los botones de clase del paso «Etiquetas» siguen este orden.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="57"/>
        <source>I don't have this dataset: download it for my area</source>
        <translation>No tengo este conjunto de datos: descargarlo para mi área</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="64"/>
        <source>Name for the report *</source>
        <translation>Nombre para el informe *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="67"/>
        <source>column name (optional)</source>
        <translation>nombre de columna (opcional)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="69"/>
        <source>e.g. 0.5</source>
        <translation>p. ej. 0.5</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="70"/>
        <source>Confidence column</source>
        <translation>Columna de confianza</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="71"/>
        <source>Minimum confidence</source>
        <translation>Confianza mínima</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="96"/>
        <source>I will draw the buildings in FairSample (Label step)</source>
        <translation>Dibujaré los edificios en FairSample (paso «Etiquetas»)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="97"/>
        <source>I have a reference file</source>
        <translation>Tengo un archivo de referencia</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="112"/>
        <source>Checked reference *</source>
        <translation>Referencia verificada *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="114"/>
        <source>The checked class of each place is given on the Label step: label the sampled places in FairSample, or load labels made elsewhere.</source>
        <translation>La clase verificada de cada lugar se da en el paso «Etiquetas»: etiquete los lugares de la muestra en FairSample, o cargue etiquetas hechas en otro lugar.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="132"/>
        <source>The whole area</source>
        <translation>Toda el área</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="133"/>
        <source>It is complete in some zones only</source>
        <translation>Está completa solo en algunas zonas</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="134"/>
        <source>Only some places, collected where it was convenient</source>
        <translation>Solo algunos lugares, recogidos donde resultaba cómodo</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="155"/>
        <source>Who made it and when, e.g. 'drawn by the 2025 field team'</source>
        <translation>Quién la hizo y cuándo, p. ej. 'dibujada por el equipo de campo de 2025'</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="190"/>
        <source>Where is the reference complete?</source>
        <translation>¿Dónde está completa la referencia?</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="246"/>
        <source>Read classes from the dataset</source>
        <translation>Leer las clases del conjunto de datos</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="248"/>
        <source>Add</source>
        <translation>Añadir</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="253"/>
        <source>Move up</source>
        <translation>Subir</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="256"/>
        <source>Move down</source>
        <translation>Bajar</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="306"/>
        <source>Choose the dataset first, then press 'Read classes from the dataset'.</source>
        <translation>Elija primero el conjunto de datos y luego pulse «Leer las clases del conjunto de datos».</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="396"/>
        <source>Advanced settings</source>
        <translation>Ajustes avanzados</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="436"/>
        <source>Check and save below saves these too.</source>
        <translation>«Comprobar y guardar» abajo también los guarda.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="604"/>
        <source>Product settings saved.</source>
        <translation>Ajustes del producto guardados.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="613"/>
        <source>The confidence limit must be a number, for example 0.5.</source>
        <translation>El límite de confianza debe ser un número, por ejemplo 0.5.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="621"/>
        <source>Checking...</source>
        <translation>Comprobando...</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="50"/>
        <source>&lt;b&gt;Dataset and reference&lt;/b&gt;&lt;br&gt;Which dataset are you auditing, and what is it compared with?</source>
        <translation>&lt;b&gt;Conjunto de datos y referencia&lt;/b&gt;&lt;br&gt;¿Qué conjunto de datos está auditando y frente a qué?</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="130"/>
        <source>Does your reference cover the whole area, or only some places?</source>
        <translation>¿Su referencia cubre toda el área o solo algunos lugares?</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="144"/>
        <source>Where is the reference complete? *</source>
        <translation>¿Dónde está completa la referencia? *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="157"/>
        <source>Describe it for the report *</source>
        <translation>Descríbala para el informe *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="175"/>
        <source>Only places wholly inside these zones are sampled and audited. The report says so.</source>
        <translation>Solo se muestrean y auditan los lugares que están enteramente dentro de estas zonas. El informe lo indica.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="177"/>
        <source>No lights: FairSample shows where your reference is, what it shows there, and which sampled places still need it. Draw those in FairSample to get a full audit.</source>
        <translation>Sin semáforos: FairSample muestra dónde está su referencia, qué muestra allí y qué lugares de la muestra todavía la necesitan. Dibújelos en FairSample para obtener una auditoría completa.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="225"/>
        <source>&lt;b&gt;Classes&lt;/b&gt;&lt;br&gt;The classes the dataset uses. You give each sampled place one of them on the Label step.</source>
        <translation>&lt;b&gt;Clases&lt;/b&gt;&lt;br&gt;Las clases que usa el conjunto de datos. En el paso «Etiquetas» da una de ellas a cada lugar de la muestra.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="237"/>
        <source>Class</source>
        <translation>Clase</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="237"/>
        <source>Dataset value</source>
        <translation>Valor del conjunto de datos</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="309"/>
        <source>The dataset stores each class as a number (its dataset value). Rename a class if you like; keep its value.</source>
        <translation>El conjunto de datos guarda cada clase como un número (su valor del conjunto de datos). Puede renombrar una clase; mantenga su valor.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="312"/>
        <source>The dataset stores the class names in this field. Keep the names as the dataset writes them.</source>
        <translation>El conjunto de datos guarda los nombres de las clases en este campo. Mantenga los nombres tal como los escribe el conjunto de datos.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="412"/>
        <source>How much overlap counts as a match</source>
        <translation>Cuánto solape cuenta como coincidencia</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="424"/>
        <source>Where to read the dataset and the reference</source>
        <translation>Dónde leer el conjunto de datos y la referencia</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="524"/>
        <source>Open or create a study first.</source>
        <translation>Abra o cree primero un estudio.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="379"/>
        <source>%1 classes read from the dataset. Check the names, then press Check and save.</source>
        <translation>%1 clases leídas del conjunto de datos. Revise los nombres y luego pulse «Comprobar y guardar».</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="19"/>
        <source>outlines of buildings</source>
        <translation>contornos de edificios</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="20"/>
        <source>a dataset of classes</source>
        <translation>un conjunto de datos de clases</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="21"/>
        <source>damage levels per building</source>
        <translation>niveles de daño por edificio</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="47"/>
        <source>What dataset are you checking?</source>
        <translation>¿Qué conjunto de datos está comprobando?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="74"/>
        <source>Why are you sampling?</source>
        <translation>¿Por qué está muestreando?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="93"/>
        <source>How big is one place to check?</source>
        <translation>¿Qué tamaño tiene un lugar que comprobar?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="102"/>
        <source>Custom</source>
        <translation>Personalizado</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="117"/>
        <source>Advanced: random seed, dataset sources, cores</source>
        <translation>Avanzado: semilla aleatoria, fuentes del conjunto de datos, núcleos</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="130"/>
        <source>New random seed</source>
        <translation>Nueva semilla aleatoria</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="132"/>
        <source>Seed</source>
        <translation>Semilla</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="142"/>
        <source>e.g. vhr_imagery, another_model</source>
        <translation>p. ej. vhr_imagery, otro_modelo</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="252"/>
        <source>Advanced: random seed, dataset sources</source>
        <translation>Avanzado: semilla aleatoria, fuentes del conjunto de datos</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="139"/>
        <source>What was this dataset made from? (only if not in the list)</source>
        <translation>¿A partir de qué se hizo este conjunto de datos? (solo si no está en la lista)</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="156"/>
        <source>Use up to</source>
        <translation>Usar hasta</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="158"/>
        <source>cores</source>
        <translation>núcleos</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="205"/>
        <source>What dataset are you auditing?</source>
        <translation>¿Qué conjunto de datos está auditando?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="207"/>
        <source>What kind of dataset are the samples for?</source>
        <translation>¿Para qué tipo de conjunto de datos son las muestras?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="210"/>
        <source>How big is one place to sample?</source>
        <translation>¿Qué tamaño tiene un lugar a muestrear?</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="65"/>
        <source>&lt;b&gt;Results&lt;/b&gt;</source>
        <translation>&lt;b&gt;Resultados&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="66"/>
        <source>Open results folder...</source>
        <translation>Abrir la carpeta de resultados...</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="72"/>
        <source>No results yet. Run the audit first, or open a results folder.</source>
        <translation>Aún no hay resultados. Ejecute primero la auditoría o abra una carpeta de resultados.</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="78"/>
        <source>Groups by</source>
        <translation>Grupos por</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="101"/>
        <source>ⓘ What do the colours mean?</source>
        <translation>ⓘ ¿Qué significan los colores?</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="122"/>
        <source>Show the design on the map</source>
        <translation>Mostrar el diseño en el mapa</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="123"/>
        <source>Adds all places coloured by group and the sampled places outlined</source>
        <translation>Añade todos los lugares coloreados por grupo y los lugares muestreados con contorno</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="126"/>
        <source>Full technical report (HTML)</source>
        <translation>Informe técnico completo (HTML)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="128"/>
        <source>Notes...</source>
        <translation>Notas...</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="129"/>
        <source>Write notes on a group or a place. Notes never change a number.</source>
        <translation>Escriba notas sobre un grupo o un lugar. Las notas nunca cambian un número.</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="132"/>
        <source>Save a copy...</source>
        <translation>Guardar una copia...</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="133"/>
        <source>Save the results or the design as CSV or GeoJSON. PDF comes later.</source>
        <translation>Guarde los resultados o el diseño como CSV o GeoJSON. El PDF llegará más adelante.</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="156"/>
        <source>&lt;b&gt;1. Where the reference is&lt;/b&gt;</source>
        <translation>&lt;b&gt;1. Dónde está la referencia&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="163"/>
        <source>&lt;b&gt;2. What it shows there&lt;/b&gt; (not representative; not an estimate)</source>
        <translation>&lt;b&gt;2. Qué muestra allí&lt;/b&gt; (no representativo; no es una estimación)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="178"/>
        <source>Show places to label on the map</source>
        <translation>Mostrar en el mapa los lugares por etiquetar</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="180"/>
        <source>Draw the missing buildings</source>
        <translation>Dibujar los edificios que faltan</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="181"/>
        <source>Copies your outlines into the study and opens the Label step with the places still to label</source>
        <translation>Copia sus contornos en el estudio y abre el paso Etiquetar con los lugares que faltan por etiquetar</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="413"/>
        <source>Open results folder</source>
        <translation>Abrir la carpeta de resultados</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="170"/>
        <source>&lt;b&gt;3. What is missing for a real audit&lt;/b&gt;</source>
        <translation>&lt;b&gt;3. Qué falta para una auditoría real&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="375"/>
        <source>Group</source>
        <translation>Grupo</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="375"/>
        <source>Share of the area</source>
        <translation>Parte del área</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="376"/>
        <source>Places with the reference</source>
        <translation>Lugares con la referencia</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="377"/>
        <source>Share of those places</source>
        <translation>Parte de esos lugares</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="387"/>
        <source>Places</source>
        <translation>Lugares</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="387"/>
        <source>Missed (omission)</source>
        <translation>Omitidos (omisión)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="388"/>
        <source>Extra (commission)</source>
        <translation>De más (comisión)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="393"/>
        <source>Sampled</source>
        <translation>En la muestra</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="393"/>
        <source>Already there</source>
        <translation>Ya están</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="394"/>
        <source>To label</source>
        <translation>Por etiquetar</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="436"/>
        <source>Places to label</source>
        <translation>Lugares por etiquetar</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="215"/>
        <source>&lt;b&gt;Results: {name}&lt;/b&gt;</source>
        <translation>&lt;b&gt;Resultados: {name}&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="267"/>
        <source>&lt;b&gt;Design: {name}&lt;/b&gt;</source>
        <translation>&lt;b&gt;Diseño: {name}&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="467"/>
        <source>Could not save</source>
        <translation>No se pudo guardar</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="469"/>
        <source>Saved {path}</source>
        <translation>Guardado {path}</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="286"/>
        <source>Next: on the Label step, label the sampled places, then press Run audit.</source>
        <translation>Siguiente: en el paso «Etiquetas», etiquete los lugares de la muestra y pulse "Ejecutar la auditoría".</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="406"/>
        <source>{n} places</source>
        <translation>{n} lugares</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="335"/>
        <source>Does the dataset work equally well for every group?</source>
        <translation>¿Funciona el conjunto de datos igual de bien para cada grupo?</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="17"/>
        <source>To change the area, the groups or the number of places, open this study in Plan mode and draw a new sample. Places already labelled will not match it.</source>
        <translation>Para cambiar el área, los grupos o el número de lugares, abra este estudio en modo Planificar y sortee una nueva muestra. Los lugares ya etiquetados no coincidirán.</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="48"/>
        <source>To include an area, add it as a group (or keep only some areas) before the draw. Places cannot be added afterwards.</source>
        <translation>Para incluir un área, añádala como grupo (o conserve solo algunas áreas) antes del sorteo. No se pueden añadir lugares después.</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="56"/>
        <source>Open in Plan mode</source>
        <translation>Abrir en modo Planificar</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="96"/>
        <source>Advanced: extra files to save</source>
        <translation>Avanzado: archivos adicionales que guardar</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="119"/>
        <source>Save this choice</source>
        <translation>Guardar esta elección</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="190"/>
        <source>A sample already exists</source>
        <translation>Ya existe una muestra</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="196"/>
        <source>Create new</source>
        <translation>Crear nueva</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="103"/>
        <source>Also save:</source>
        <translation>Guardar también:</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="165"/>
        <source>The sample was drawn with</source>
        <translation>La muestra se sorteó con</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="25"/>
        <source>Recommended (worked out from your settings)</source>
        <translation>Recomendado (calculado a partir de su configuración)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="27"/>
        <source>Our own number</source>
        <translation>Nuestro propio número</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="80"/>
        <source>Some groups get more (set in the settings file)</source>
        <translation>Algunos grupos reciben más (definido en el archivo de configuración)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="89"/>
        <source>Advanced: optimal allocation</source>
        <translation>Avanzado: reparto óptimo</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="104"/>
        <source>Show expected numbers</source>
        <translation>Mostrar los números esperados</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="105"/>
        <source>An estimate from the saved settings</source>
        <translation>Una estimación a partir de la configuración guardada</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="130"/>
        <source>Advanced: precision and expected accuracy</source>
        <translation>Avanzado: precisión y exactitud esperada</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="181"/>
        <source>Advanced: reserve places</source>
        <translation>Avanzado: lugares de reserva</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="299"/>
        <source>Working it out...</source>
        <translation>Calculando...</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="23"/>
        <source>How many places can your team label?</source>
        <translation>¿Cuántos lugares puede etiquetar su equipo?</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="47"/>
        <source>Minutes per place (your estimate)</source>
        <translation>Minutos por lugar (su estimación)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="61"/>
        <source>How should places be shared between groups?</source>
        <translation>¿Cómo se deben repartir los lugares entre los grupos?</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="139"/>
        <source>Precision wanted per group (plus or minus)</source>
        <translation>Precisión deseada por grupo (más o menos)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="150"/>
        <source>How accurate do you expect the dataset to be? (a guess)</source>
        <translation>¿Qué exactitud espera del conjunto de datos? (una suposición)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="189"/>
        <source>Reserve places per group (share of its sample)</source>
        <translation>Lugares de reserva por grupo (proporción de su muestra)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="282"/>
        <source>Choose your own number to see the time it needs, or use Show expected numbers below.</source>
        <translation>Elija su propio número para ver el tiempo que necesita, o use Mostrar los números esperados más abajo.</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="279"/>
        <source>Your own number: {n}</source>
        <translation>Su propio número: {n}</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="19"/>
        <source>Find out whether a dataset (for example building footprints from AI) works equally well for different socio-economic or geographic areas.</source>
        <translation>Compruebe si un conjunto de datos (por ejemplo, huellas de edificios obtenidas con IA) funciona igual de bien para las distintas zonas socioeconómicas o geográficas.</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="21"/>
        <source>New audit</source>
        <translation>Nueva auditoría</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="23"/>
        <source>Get a list of places to label so every socio-economic or geographic area is covered fairly.</source>
        <translation>Obtenga una lista de lugares que etiquetar para que cada zona socioeconómica o geográfica quede cubierta de forma justa.</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="25"/>
        <source>New plan</source>
        <translation>Nuevo plan</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="38"/>
        <source>&lt;h3&gt;Welcome to FairSample&lt;/h3&gt;What do you want to do?</source>
        <translation>&lt;h3&gt;Le damos la bienvenida a FairSample&lt;/h3&gt;¿Qué quiere hacer?</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="58"/>
        <source>Open study...</source>
        <translation>Abrir un estudio...</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="64"/>
        <source>Recent: none yet</source>
        <translation>Reciente: ninguno todavía</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="83"/>
        <source>audit</source>
        <translation>auditoría</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="83"/>
        <source>plan</source>
        <translation>planificación</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="88"/>
        <source>Recent:</source>
        <translation>Recientes:</translation>
    </message>
</context>
</TS>
