<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="pt_PT">
<context>
    <name>FairSample</name>
    <message>
        <location filename="../core/audit_fields.py" line="36"/>
        <source>How much a drawn shape must overlap the checked shape to count as the same building. A looser overlap (25 %) counts more buildings as found, so both missed and invented buildings go down and some lights can look better. A stricter overlap (75 %) does the opposite. The report always also shows 25, 50 and 75 %, so you can see how much this matters.</source>
        <translation>Quanto uma forma desenhada tem de se sobrepor à forma verificada para contar como o mesmo edifício. Uma sobreposição mais permissiva (25 %) conta mais edifícios como encontrados, pelo que diminuem tanto os edifícios omitidos como os inventados e alguns semáforos podem parecer melhores. Uma sobreposição mais rigorosa (75 %) faz o contrário. O relatório mostra sempre também 25, 50 e 75 %, para que veja a importância desta escolha.</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="42"/>
        <source>Names of the two columns in your labels file that hold the dataset's class and the checked class of each place. Change them only if your file does not use the standard names (map_label, ref_label).</source>
        <translation>Nomes das duas colunas do seu ficheiro de etiquetas que contêm a classe do conjunto de dados e a classe verificada de cada local. Altere-os apenas se o seu ficheiro não usar os nomes padrão (map_label, ref_label).</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="46"/>
        <source>Choose 'around the sample' if the PC runs out of memory: only the parts of the dataset and the reference near the sampled places are read.</source>
        <translation>Escolha «em redor da amostra» se o PC ficar sem memória: só são lidas as partes do conjunto de dados e da referência próximas dos locais amostrados.</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="49"/>
        <source>Around the whole area</source>
        <translation>Em redor de toda a área</translation>
    </message>
    <message>
        <location filename="../core/audit_fields.py" line="50"/>
        <source>Around the sample only</source>
        <translation>Apenas em redor da amostra</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="29"/>
        <source>These numbers are an estimate from your settings. The exact figures come from the library once the sample is drawn.</source>
        <translation>Estes números são uma estimativa a partir das suas definições. Os valores exatos vêm da biblioteca depois de a amostra ser sorteada.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="32"/>
        <source>Give the number of places as a whole number above 0, or choose Recommended.</source>
        <translation>Indique o número de locais como um número inteiro superior a 0, ou escolha Recomendado.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="43"/>
        <source>How narrow the margin of error should be for each group. It sets how many places the Recommended size asks for. It also decides when the results call a group 'too few places to say' (grey, not a verdict): the narrower you ask, the more groups end up grey. It never changes a measured value.</source>
        <translation>Quão estreita deve ser a margem de erro de cada grupo. Define quantos locais o tamanho Recomendado pede. Decide também quando os resultados indicam que um grupo tem «locais a menos para concluir» (cinzento, não é um veredicto): quanto mais estreita a margem, mais grupos ficam a cinzento. Nunca altera um valor medido.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="49"/>
        <source>A guess, used only to work out how many places to check. The intervals in the results are measured from your checked places and do not use it.</source>
        <translation>Uma estimativa, usada apenas para calcular quantos locais verificar. Os intervalos dos resultados são medidos a partir dos locais que verificou e não a usam.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="52"/>
        <source>With one guess for every group, 'Optimal allocation (Neyman)' gives the same split as 'In proportion to their size'; this guess does not make it better. The guess still sets the Recommended number of places.</source>
        <translation>Com uma única estimativa para todos os grupos, «Repartição ótima (Neyman)» dá a mesma divisão que «Em proporção ao seu tamanho»; esta estimativa não a melhora. Mesmo assim define o número Recomendado de locais.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="76"/>
        <source>Reserve places are a share of each group's sample between 0 and 100 %.</source>
        <translation>Os locais de reserva são uma proporção da amostra de cada grupo, entre 0 e 100 %.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="78"/>
        <source>With reserve places, each group's places are drawn in a random order instead of being spread out over the area. Use them when field teams may not reach some places (unsafe, private, flooded). A place that cannot be reached is then replaced by the next reserve place of its group, strictly in order. 0 % means no reserve places.</source>
        <translation>Com locais de reserva, os locais de cada grupo são sorteados numa ordem aleatória em vez de serem distribuídos pela área. Use-os quando as equipas de campo possam não chegar a alguns locais (inseguros, privados, inundados). Um local que não pode ser alcançado é então substituído pelo local de reserva seguinte do seu grupo, estritamente por ordem. 0 % significa sem locais de reserva.</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="25"/>
        <source>Same number for every group</source>
        <translation>O mesmo número para cada grupo</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="26"/>
        <source>In proportion to their size</source>
        <translation>Em proporção ao seu tamanho</translation>
    </message>
    <message>
        <location filename="../core/budget_fields.py" line="27"/>
        <source>Optimal allocation (Neyman)</source>
        <translation>Repartição ótima (Neyman)</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="32"/>
        <source>Results from a training sample can't be used to report accuracy.</source>
        <translation>Os resultados de uma amostra de treino não podem ser usados para comunicar a exatidão.</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="34"/>
        <source>Give the size of one place in metres (a number above 0).</source>
        <translation>Indique o tamanho de um local em metros (um número superior a 0).</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="49"/>
        <source>Only fill this in if your dataset is not in the list. Say what it was made from (for example vhr_imagery or google_open_buildings_v3). FairSample then warns if a group layer was made from the same source. This can only add warnings, never remove one.</source>
        <translation>Preencha apenas se o seu conjunto de dados não estiver na lista. Indique a partir de que foi feito (por exemplo vhr_imagery ou google_open_buildings_v3). O FairSample avisa então se uma camada de grupo foi feita a partir da mesma fonte. Só pode acrescentar avisos, nunca retirar nenhum.</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="26"/>
        <source>Buildings</source>
        <translation>Edifícios</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="26"/>
        <source>Land cover</source>
        <translation>Ocupação do solo</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="27"/>
        <source>Damage</source>
        <translation>Danos</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="28"/>
        <source>To check accuracy</source>
        <translation>Para verificar a exatidão</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="29"/>
        <source>To collect training data</source>
        <translation>Para recolher dados de treino</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="30"/>
        <source>Small</source>
        <translation>Pequeno</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="30"/>
        <source>Standard</source>
        <translation>Padrão</translation>
    </message>
    <message>
        <location filename="../core/design_fields.py" line="30"/>
        <source>Large</source>
        <translation>Grande</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="119"/>
        <source>The sample's settings file has no CRS or tile size. Run the design again.</source>
        <translation>O ficheiro de definições da amostra não tem SRC nem tamanho de local. Execute novamente o desenho.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="187"/>
        <source>The outlines file has no CRS.</source>
        <translation>O ficheiro de contornos não tem SRC.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="260"/>
        <source>Drawing outlines is for the Buildings audit only.</source>
        <translation>Desenhar contornos serve apenas para a auditoria de Edifícios.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="264"/>
        <source>Run the design first to get the places to draw in.</source>
        <translation>Execute primeiro o desenho para obter os locais onde desenhar.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="275"/>
        <source>The saved labelling is for another kind of audit. Move inputs/labelling.json out of the study folder to start again.</source>
        <translation>A etiquetagem guardada é de outro tipo de auditoria. Mova inputs/labelling.json para fora da pasta do estudo para recomeçar.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="395"/>
        <source>The labels file is open in another program (often Excel). Close it and save again.</source>
        <translation>O ficheiro de etiquetas está aberto noutro programa (muitas vezes o Excel). Feche-o e guarde novamente.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="431"/>
        <source>Your reference file has no CRS.</source>
        <translation>O seu ficheiro de referência não tem SRC.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="529"/>
        <source>Your outlines are copied into the study. Draw the buildings in the %1 places still to label on the Label step, then run the audit again.</source>
        <translation>Os seus contornos foram copiados para o estudo. Desenhe os edifícios nos %1 locais ainda por etiquetar no passo Etiquetar e volte a executar a auditoria.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="113"/>
        <source>The sample was not found. Run the design first.</source>
        <translation>A amostra não foi encontrada. Execute primeiro o desenho.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="116"/>
        <source>The sample's settings file could not be read. Run the design again.</source>
        <translation>Não foi possível ler o ficheiro de definições da amostra. Execute novamente o desenho.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="135"/>
        <source>The sample file could not be read. Run the design again.</source>
        <translation>Não foi possível ler o ficheiro da amostra. Execute novamente o desenho.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="177"/>
        <source>The outlines file is open in another program. Close it and try again.</source>
        <translation>O ficheiro de contornos está aberto noutro programa. Feche-o e tente novamente.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="233"/>
        <source>No outline is inside this place yet. Draw the buildings, or press 'No buildings here'.</source>
        <translation>Ainda não há nenhum contorno dentro deste local. Desenhe os edifícios ou prima «Aqui não há edifícios».</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="356"/>
        <source>Places not finished yet: %1. Finish them, or mark them 'No buildings here'.</source>
        <translation>Locais ainda não concluídos: %1. Conclua-os ou marque-os como «Aqui não há edifícios».</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="428"/>
        <source>Your reference file could not be read.</source>
        <translation>Não foi possível ler o seu ficheiro de referência.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="474"/>
        <source>Drawing the missing places is for the Buildings audit only.</source>
        <translation>Desenhar os locais em falta é apenas para a auditoria de Edifícios.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="482"/>
        <source>This study's reference does not cover only some places, so there is nothing to add.</source>
        <translation>A referência deste estudo não cobre apenas alguns locais, por isso não há nada a acrescentar.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="489"/>
        <source>The groups of this study are counted from your reference, so changing the reference would change the sample. Add the missing buildings to your own reference file instead, then set the reference to 'The whole area'.</source>
        <translation>Os grupos deste estudo são contados a partir da sua referência, por isso mudar a referência mudaria a amostra. Acrescente os edifícios em falta ao seu próprio ficheiro de referência e defina a referência como 'Toda a área'.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="496"/>
        <source>The study already has outlines drawn in FairSample (inputs/reference_buildings.gpkg). Move that file out of the study folder first, so nothing drawn is lost.</source>
        <translation>O estudo já tem contornos desenhados no FairSample (inputs/reference_buildings.gpkg). Mova primeiro esse ficheiro para fora da pasta do estudo, para não perder nada do que foi desenhado.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="506"/>
        <source>These results are from another sample. Run the audit again first.</source>
        <translation>Estes resultados são de outra amostra. Volte a executar a auditoria primeiro.</translation>
    </message>
    <message>
        <location filename="../core/digitise.py" line="240"/>
        <source>This place has %1 outline(s). Delete them first, or press 'Mark place done'.</source>
        <translation>Este local tem %1 contorno(s). Elimine-os primeiro ou prima «Marcar o local como concluído».</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="56"/>
        <source>Every labelled place is marked "Can't tell", so there is nothing to check. Label at least some places on the Label step, with other imagery if needed.</source>
        <translation>Todos os locais etiquetados estão marcados como "Não é possível dizer", por isso não há nada para verificar. Etiquete pelo menos alguns locais no passo «Etiquetas», com outras imagens se necessário.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="101"/>
        <source>This kind of audit has no place-by-place labels.</source>
        <translation>Este tipo de auditoria não tem etiquetas local a local.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="94"/>
        <source>For Buildings the checked reference is the outlines of the buildings you draw in each place, not a class. Place-by-place class labels do not apply.</source>
        <translation>Para Edifícios, a referência verificada são os contornos dos edifícios que desenha em cada local, não uma classe. As etiquetas de classe por local não se aplicam.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="98"/>
        <source>For Land cover you give a class to each of the points in every place (the point grid), not one class per place. Place-by-place class buttons do not apply.</source>
        <translation>Para Ocupação do solo, dá uma classe a cada um dos pontos de cada local (a grelha de pontos), não uma classe por local. Os botões de classe por local não se aplicam.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="568"/>
        <source>Label the sampled places on the Label step (or load labels made elsewhere) first.</source>
        <translation>Etiquete primeiro os locais da amostra no passo «Etiquetas» (ou carregue etiquetas feitas noutro lugar).</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="153"/>
        <source>The sample file has no usable 'unit_id' column.</source>
        <translation>O ficheiro da amostra não tem uma coluna «unit_id» utilizável.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="156"/>
        <source>The sample file lists a place more than once.</source>
        <translation>O ficheiro da amostra lista um local mais de uma vez.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="485"/>
        <source>Give the list of classes first (at least two) under 'Dataset and reference', then come back to label.</source>
        <translation>Indique primeiro a lista de classes (pelo menos duas) em «Conjunto de dados e referência» e depois volte para etiquetar.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="641"/>
        <source>Some labels are not in the class list.</source>
        <translation>Algumas etiquetas não estão na lista de classes.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="644"/>
        <source>Nothing is labelled yet.</source>
        <translation>Ainda não há nada etiquetado.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="145"/>
        <source>The sample file was not found. Run the design first.</source>
        <translation>O ficheiro da amostra não foi encontrado. Execute primeiro o desenho.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="148"/>
        <source>The sample file is open in another program (often Excel). Close it and try again.</source>
        <translation>O ficheiro da amostra está aberto noutro programa (muitas vezes o Excel). Feche-o e tente novamente.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="199"/>
        <source>The reserve places file is open in another program (often Excel). Close it and try again.</source>
        <translation>O ficheiro dos locais de reserva está aberto noutro programa (muitas vezes o Excel). Feche-o e tente novamente.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="203"/>
        <source>The reserve places file could not be read. Run the design again.</source>
        <translation>Não foi possível ler o ficheiro dos locais de reserva. Execute o desenho novamente.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="431"/>
        <source>No place to save the labelling.</source>
        <translation>Não há local onde guardar a etiquetagem.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="467"/>
        <source>The saved labelling has places that are not in this sample (the design was probably drawn again). Move inputs/labelling.json out of the study folder to start again.</source>
        <translation>A etiquetagem guardada tem locais que não estão nesta amostra (o desenho foi provavelmente refeito). Mova inputs/labelling.json para fora da pasta do estudo para recomeçar.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="571"/>
        <source>Places with no class yet: %1. Give every place a class on the Label step.</source>
        <translation>Locais ainda sem classe: %1. Dê uma classe a cada local no passo «Etiquetas».</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="444"/>
        <source>The labelling file is open in another program. Close it and try again.</source>
        <translation>O ficheiro de etiquetagem está aberto noutro programa. Feche-o e tente novamente.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="458"/>
        <source>The saved labelling could not be read. Move inputs/labelling.json out of the study folder to start again.</source>
        <translation>Não foi possível ler a etiquetagem guardada. Mova inputs/labelling.json para fora da pasta do estudo para recomeçar.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="494"/>
        <source>Some saved labels use classes that are no longer in the study's list: %1.</source>
        <translation>Algumas etiquetas guardadas usam classes que já não estão na lista do estudo: %1.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="556"/>
        <source>The labels file could not be found: %1. Load it again under 'Labels made elsewhere'.</source>
        <translation>Não foi possível encontrar o ficheiro de etiquetas: %1. Carregue-o novamente em «Etiquetas feitas noutro local».</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="613"/>
        <source>The dataset's class of the sampled places could not be read: %1</source>
        <translation>Não foi possível ler a classe do conjunto de dados dos locais da amostra: %1</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="345"/>
        <source>Place %1 is not in the sample. Places cannot be added after the draw.</source>
        <translation>O local %1 não está na amostra. Não é possível acrescentar locais depois do sorteio.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="395"/>
        <source>'%1' is not one of this study's classes.</source>
        <translation>«%1» não é uma das classes deste estudo.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="651"/>
        <source>Labelled places with no dataset class: %1. The dataset has nothing there (a dataset of building outlines, for example, leaves most ground empty). Choose what 'Ground the dataset leaves empty counts as', then save again.</source>
        <translation>Locais etiquetados sem classe do conjunto de dados: %1. O conjunto de dados não tem nada ali (um conjunto de dados de contornos de edifícios, por exemplo, deixa vazia a maior parte do terreno). Escolha «O terreno que o conjunto de dados deixa vazio conta como» e guarde novamente.</translation>
    </message>
    <message>
        <location filename="../core/field_labels.py" line="324"/>
        <source>Reserve place %1 of this group is already labelled. Clear it first, then change this place.</source>
        <translation>O local de reserva %1 deste grupo já está etiquetado. Limpe-o primeiro e depois altere este local.</translation>
    </message>
    <message>
        <location filename="../core/freshness.py" line="23"/>
        <source>FairSample was updated after QGIS loaded it (loaded {loaded}, installed {disk}). This run would use the old version. Restart QGIS to use the new one.</source>
        <translation>O FairSample foi atualizado depois de o QGIS o carregar (carregado {loaded}, instalado {disk}). Esta execução usaria a versão antiga. Reinicie o QGIS para usar a nova.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="41"/>
        <source>The sample needs at least one way to split the area. Keep at least one group set to 'Sampling and results'.</source>
        <translation>A amostra precisa de pelo menos uma forma de dividir a área. Mantenha pelo menos um grupo em «Amostragem e resultados».</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="300"/>
        <source>A place belongs to</source>
        <translation>Um local pertence a</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="301"/>
        <source>Only if the layer was made from another dataset or model (for example google_open_buildings_v3). FairSample then warns if it is too close to the dataset you audit. This can only add warnings.</source>
        <translation>Apenas se a camada foi feita a partir de outro conjunto de dados ou modelo (por exemplo google_open_buildings_v3). O FairSample avisa então se estiver demasiado próxima do conjunto de dados que audita. Só pode acrescentar avisos.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="305"/>
        <source>Your settings file sets strata.min_units to {n}. That number decides which groups are merged and overrides this one. Change or remove it in the settings file.</source>
        <translation>O seu ficheiro de definições fixa strata.min_units em {n}. Esse número decide que grupos são fundidos e substitui este. Altere-o ou remova-o no ficheiro de definições.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="308"/>
        <source>Give the smallest group size as a whole number, 1 or more.</source>
        <translation>Indique o tamanho mínimo de um grupo como um número inteiro, 1 ou mais.</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="40"/>
        <source>Sampling and results</source>
        <translation>Amostragem e resultados</translation>
    </message>
    <message>
        <location filename="../core/groups.py" line="40"/>
        <source>Results only</source>
        <translation>Apenas resultados</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="34"/>
        <source>no clear gap</source>
        <translation>nenhuma lacuna clara</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="35"/>
        <source>possible gap</source>
        <translation>possível lacuna</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="36"/>
        <source>clear gap</source>
        <translation>lacuna clara</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="37"/>
        <source>not enough data</source>
        <translation>dados insuficientes</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="38"/>
        <source>see technical report</source>
        <translation>ver o relatório técnico</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="43"/>
        <source>No clear gap: within {pp} points of the best group, or the difference cannot be told apart from chance.</source>
        <translation>Nenhuma lacuna clara: a menos de {pp} pontos do melhor grupo, ou a diferença não se distingue do acaso.</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="45"/>
        <source>Possible gap: {pp} points or more worse than the best group, but not certain. More samples would tell.</source>
        <translation>Possível lacuna: {pp} pontos ou mais abaixo do melhor grupo, mas sem certeza. Mais amostras esclareceriam.</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="47"/>
        <source>Clear gap: worse than the best group, and the 95 % interval on the difference excludes zero.</source>
        <translation>Lacuna clara: pior do que o melhor grupo, e o intervalo de 95 % da diferença exclui o zero.</translation>
    </message>
    <message>
        <location filename="../core/lights.py" line="49"/>
        <source>Not enough data: too few places to tell. This is not the same as low accuracy.</source>
        <translation>Dados insuficientes: locais a menos para concluir. Não é o mesmo que uma exatidão baixa.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="137"/>
        <source>List the dataset's classes (press 'Read classes from the dataset').</source>
        <translation>Indique as classes do conjunto de dados (prima «Ler as classes do conjunto de dados»).</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="141"/>
        <source>Every class needs a name.</source>
        <translation>Cada classe precisa de um nome.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="97"/>
        <source>Choose the dataset you want to audit first.</source>
        <translation>Escolha primeiro o conjunto de dados que quer auditar.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="148"/>
        <source>Every class needs the dataset's value (a number).</source>
        <translation>Cada classe precisa do valor do conjunto de dados (um número).</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="239"/>
        <source>The dataset does not cover the whole study area (%1% of it is outside the dataset). Places drawn there have no dataset class, so the audit will refuse them. Use a dataset that covers the whole study area, or a smaller study area, before you run the design.</source>
        <translation>O conjunto de dados não cobre toda a área de estudo (%1 % dela fica fora do conjunto de dados). Os locais sorteados aí não têm classe do conjunto de dados, por isso a auditoria vai recusá-los. Use um conjunto de dados que cubra toda a área de estudo, ou uma área de estudo menor, antes de executar o desenho.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="104"/>
        <source>Choose the field with the dataset's class first.</source>
        <translation>Escolha primeiro o campo com a classe do conjunto de dados.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="144"/>
        <source>Each class name may be used once: %1</source>
        <translation>Cada nome de classe só pode ser usado uma vez: %1</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="152"/>
        <source>Each dataset value may be used once: %1</source>
        <translation>Cada valor do conjunto de dados só pode ser usado uma vez: %1</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="122"/>
        <source>The field has more than %1 different values, so it does not look like a class field.</source>
        <translation>O campo tem mais de %1 valores diferentes, por isso não parece um campo de classes.</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="130"/>
        <source>The dataset's classes could not be read: %1</source>
        <translation>Não foi possível ler as classes do conjunto de dados: %1</translation>
    </message>
    <message>
        <location filename="../core/map_classes.py" line="67"/>
        <source>The dataset has more than %1 different values, so it does not look like a dataset of classes.</source>
        <translation>O conjunto de dados tem mais de %1 valores diferentes, por isso não parece um conjunto de dados de classes.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="77"/>
        <source>Choose how the dataset's class of a place is read.</source>
        <translation>Escolha como é lida a classe do conjunto de dados num local.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="137"/>
        <source>Choose the dataset you want to audit first (under 'Dataset and reference').</source>
        <translation>Escolha primeiro o conjunto de dados que quer auditar (em «Conjunto de dados e referência»).</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="161"/>
        <source>Run the design first to get the places to label.</source>
        <translation>Execute primeiro o desenho para obter os locais a etiquetar.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="85"/>
        <source>The settings file is open in another program. Close it and try again.</source>
        <translation>O ficheiro de definições está aberto noutro programa. Feche-o e tente de novo.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="146"/>
        <source>The dataset is a raster: give the dataset value of each class under 'Classes' on the Product step first.</source>
        <translation>O conjunto de dados é um raster: indique primeiro o valor do conjunto de dados de cada classe em «Classes» no passo «Produto».</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="151"/>
        <source>Choose the field with the dataset's class under 'Classes' on the Product step.</source>
        <translation>Escolha o campo com a classe do conjunto de dados em «Classes» no passo «Produto».</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="140"/>
        <source>The dataset file could not be found: %1</source>
        <translation>O ficheiro do conjunto de dados não foi encontrado: %1</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="155"/>
        <source>The dataset has no field '%1'. Choose the field that holds its class.</source>
        <translation>O conjunto de dados não tem o campo «%1». Escolha o campo que contém a sua classe.</translation>
    </message>
    <message>
        <location filename="../core/map_values.py" line="192"/>
        <source>Places with no value in the dataset: %1 (for example unit_id %2). The dataset does not reach them. Use a dataset that covers the whole study area, then run the design again. If the dataset leaves this ground empty on purpose, choose what 'Ground the dataset leaves empty counts as' on the Label step.</source>
        <translation>Locais sem valor no conjunto de dados: %1 (por exemplo unit_id %2). O conjunto de dados não chega até eles. Use um conjunto de dados que cubra toda a área de estudo e execute de novo o desenho. Se o conjunto de dados deixa esse terreno vazio de propósito, escolha «O terreno que o conjunto de dados deixa vazio conta como» no passo «Etiquetas».</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="116"/>
        <source>This place has no points.</source>
        <translation>Este local não tem pontos.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="118"/>
        <source>Every point needs one of the study's classes first.</source>
        <translation>Cada ponto precisa primeiro de uma das classes do estudo.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="285"/>
        <source>The point grid is for the Land cover audit only.</source>
        <translation>A grelha de pontos serve apenas para a auditoria de Ocupação do solo.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="340"/>
        <source>No place is complete yet.</source>
        <translation>Ainda não há nenhum local completo.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="143"/>
        <source>The points file is open in another program. Close it and try again.</source>
        <translation>O ficheiro de pontos está aberto noutro programa. Feche-o e tente novamente.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="155"/>
        <source>The points file could not be read.</source>
        <translation>Não foi possível ler o ficheiro de pontos.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="346"/>
        <source>%1 finished places have no dataset shares.</source>
        <translation>%1 locais terminados não têm proporções do conjunto de dados.</translation>
    </message>
    <message>
        <location filename="../core/point_grid.py" line="421"/>
        <source>Places not finished yet: %1. Give every point of every place a class.</source>
        <translation>Locais ainda não concluídos: %1. Dê uma classe a cada ponto de cada local.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="39"/>
        <source>Choose the FairSample offline pack</source>
        <translation>Escolher o pacote offline do FairSample</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="47"/>
        <source>FairSample: installation</source>
        <translation>FairSample: instalação</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="56"/>
        <source>Install missing packages</source>
        <translation>Instalar os pacotes em falta</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="59"/>
        <source>Install from file...</source>
        <translation>Instalar a partir de um ficheiro...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="60"/>
        <source>For PCs without internet: choose the FairSample offline pack (.zip).</source>
        <translation>Para PCs sem internet: escolha o pacote offline do FairSample (.zip).</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="73"/>
        <source>Everything FairSample needs is installed.</source>
        <translation>Tudo o que o FairSample precisa está instalado.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="74"/>
        <source>FairSample needs a few extra packages. They go into a folder in your QGIS profile; nothing else on your PC changes.</source>
        <translation>O FairSample precisa de alguns pacotes adicionais. Ficam numa pasta do seu perfil do QGIS; mais nada no seu PC muda.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/deps_dialog.py" line="77"/>
        <source>Folder: {folder}</source>
        <translation>Pasta: {folder}</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="52"/>
        <source>FairSample: check installation</source>
        <translation>FairSample: verificar a instalação</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="58"/>
        <source>Checking ...</source>
        <translation>A verificar ...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="64"/>
        <source>Check again</source>
        <translation>Verificar novamente</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="66"/>
        <source>Copy report for support</source>
        <translation>Copiar o relatório para o suporte</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="89"/>
        <source>Checking ... this can take up to a minute.</source>
        <translation>A verificar ... isto pode demorar até um minuto.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="113"/>
        <source>The check did not finish. Use Check again.</source>
        <translation>A verificação não terminou. Use Verificar novamente.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="135"/>
        <source>Report copied.</source>
        <translation>Relatório copiado.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="119"/>
        <source>Everything FairSample needs is installed and working.</source>
        <translation>Tudo o que o FairSample precisa está instalado e a funcionar.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_dialog.py" line="115"/>
        <source>{n} problem(s) found. Suggested: {actions}.</source>
        <translation>{n} problema(s) encontrado(s). Sugestão: {actions}.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="22"/>
        <source>Reinstall</source>
        <translation>Reinstalar</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="23"/>
        <source>Download and install rasterio and the FairSample library again into the plugin's own folder.</source>
        <translation>Descarrega e instala novamente o rasterio e a biblioteca FairSample na pasta própria do plugin.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="27"/>
        <source>For PCs without internet: choose the FairSample offline pack (.zip). Nothing is downloaded.</source>
        <translation>Para PCs sem internet: escolha o pacote offline do FairSample (.zip). Não se descarrega nada.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="46"/>
        <source>rasterio</source>
        <translation>rasterio</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="47"/>
        <source>the FairSample library</source>
        <translation>a biblioteca FairSample</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="51"/>
        <source>This downloads again into the plugin's own folder: %1. Nothing else on your PC changes. Continue?</source>
        <translation>Isto volta a descarregar para a pasta própria do plugin: %1. Nada mais muda no seu PC. Continuar?</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/health_install.py" line="53"/>
        <source> and </source>
        <translation> e </translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="26"/>
        <source>FairSample: download the dataset</source>
        <translation>FairSample: baixar o conjunto de dados</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="29"/>
        <source>FairSample downloads only the tiles over your area and keeps the buildings in it. Check the size before you start.</source>
        <translation>O FairSample baixa apenas os blocos sobre a sua área e mantém os edifícios dentro dela. Verifique o tamanho antes de começar.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="39"/>
        <source>Dataset</source>
        <translation>Conjunto de dados</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="57"/>
        <source>Download</source>
        <translation>Baixar</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="60"/>
        <source>Cancel</source>
        <translation>Cancelar</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="74"/>
        <source>Checking the size of the download...</source>
        <translation>Verificando o tamanho do download...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="108"/>
        <source>Downloading...</source>
        <translation>Baixando...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="131"/>
        <source>Cancelling...</source>
        <translation>Cancelando...</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="92"/>
        <source>Release: {release}&lt;br&gt;Size: {size} in {n} tile(s)&lt;br&gt;Licence: {licence}&lt;br&gt;Credit: {attr}</source>
        <translation>Versão: {release}&lt;br&gt;Tamanho: {size} em {n} bloco(s)&lt;br&gt;Licença: {licence}&lt;br&gt;Crédito: {attr}</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/map_download_dialog.py" line="97"/>
        <source>Warning: {w}</source>
        <translation>Aviso: {w}</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="38"/>
        <source>e.g. Kigali 2026</source>
        <translation>p. ex. Kigali 2026</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="41"/>
        <source>e.g. SAM3 roofs Kigali 30 cm</source>
        <translation>p. ex. SAM3 telhados Kigali 30 cm</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="49"/>
        <source>Study name *</source>
        <translation>Nome do estudo *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="50"/>
        <source>Folder *</source>
        <translation>Pasta *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="80"/>
        <source>Study folder</source>
        <translation>Pasta do estudo</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="29"/>
        <source>New study: plan where to collect samples</source>
        <translation>Novo estudo: planear onde recolher amostras</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="31"/>
        <source>New study: audit an existing dataset</source>
        <translation>Novo estudo: auditar um conjunto de dados existente</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="51"/>
        <source>Name of the dataset the samples are for *</source>
        <translation>Nome do conjunto de dados a que se destinam as amostras *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="52"/>
        <source>Name of the dataset being audited *</source>
        <translation>Nome do conjunto de dados auditado *</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/new_study_dialog.py" line="55"/>
        <source>The samples will be used to audit (or train) this dataset. FairSample uses its name to warn you when the dataset and the groups come from the same data.</source>
        <translation>As amostras vão servir para auditar (ou treinar) este conjunto de dados. O FairSample usa o seu nome para o avisar quando o conjunto de dados e os grupos vêm dos mesmos dados.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="22"/>
        <source>FairSample: notes</source>
        <translation>FairSample: notas</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="31"/>
        <source>A group</source>
        <translation>Um grupo</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="32"/>
        <source>A place</source>
        <translation>Um local</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="42"/>
        <source>Write the note here</source>
        <translation>Escreva a nota aqui</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="46"/>
        <source>Save note</source>
        <translation>Guardar a nota</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="48"/>
        <source>Remove note</source>
        <translation>Remover a nota</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="64"/>
        <source>Close</source>
        <translation>Fechar</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="26"/>
        <source>Notes are for you and your readers. They never change a number or the sample.</source>
        <translation>As notas são para si e para os seus leitores. Nunca alteram um número nem a amostra.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="36"/>
        <source>Note on</source>
        <translation>Nota sobre</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="59"/>
        <source>&lt;b&gt;Notes so far&lt;/b&gt;</source>
        <translation>&lt;b&gt;Notas até agora&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="92"/>
        <source>Place number (unit_id)</source>
        <translation>Número do local (unit_id)</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="125"/>
        <source>Saved the note on {kind} {key}.</source>
        <translation>Nota guardada sobre {kind} {key}.</translation>
    </message>
    <message>
        <location filename="../gui/dialogs/notes_dialog.py" line="72"/>
        <source>Could not read the groups: {error}</source>
        <translation>Não foi possível ler os grupos: {error}</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Area</source>
        <translation>Área</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Product</source>
        <translation>Produto</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Groups</source>
        <translation>Grupos</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="34"/>
        <source>Size</source>
        <translation>Tamanho</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="35"/>
        <source>Sample</source>
        <translation>Amostra</translation>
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
        <translation>Ficheiro de definições</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="94"/>
        <source>Show</source>
        <translation>Mostrar</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="262"/>
        <source>Validate checks the settings; Budget shows how many places to label.</source>
        <translation>Validar verifica as definições; Orçamento mostra quantos locais há a etiquetar.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="267"/>
        <source>Validate</source>
        <translation>Validar</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="268"/>
        <source>Check the settings file. Refusals cannot be overridden.</source>
        <translation>Verificar o ficheiro de definições. As recusas não podem ser contornadas.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="271"/>
        <source>Budget</source>
        <translation>Orçamento</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="273"/>
        <source>How many places you will need to label</source>
        <translation>Quantos locais terá de etiquetar</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="280"/>
        <source>Back</source>
        <translation>Anterior</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="281"/>
        <source>Next</source>
        <translation>Seguinte</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="284"/>
        <source>Run audit</source>
        <translation>Executar a auditoria</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="285"/>
        <source>Measure the dataset against the reference (runs in the background; Cancel in the task list)</source>
        <translation>Medir o conjunto de dados em relação à referência (executa em segundo plano; Cancelar na lista de tarefas)</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="289"/>
        <source>Run design</source>
        <translation>Executar o desenho</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="290"/>
        <source>Draw the sample (runs in the background; Cancel in the task list)</source>
        <translation>Sortear a amostra (executa em segundo plano; Cancelar na lista de tarefas)</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="376"/>
        <source>Working...</source>
        <translation>A trabalhar...</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="429"/>
        <source>Restart QGIS</source>
        <translation>Reiniciar o QGIS</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="431"/>
        <source>Run anyway</source>
        <translation>Executar mesmo assim</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="507"/>
        <source>Your drawn outlines are filled in as the reference. Choose the dataset you are auditing, then save.</source>
        <translation>Os seus contornos desenhados foram indicados como referência. Escolha o conjunto de dados que está a auditar e depois guarde.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="533"/>
        <source>FairSample</source>
        <translation>FairSample</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="608"/>
        <source>Open study</source>
        <translation>Abrir um estudo</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="623"/>
        <source>How do you want to work with this study?</source>
        <translation>Como pretende trabalhar com este estudo?</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="624"/>
        <source>Audit an existing dataset</source>
        <translation>Auditar um conjunto de dados existente</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="626"/>
        <source>Plan where to collect samples</source>
        <translation>Planear onde recolher amostras</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="373"/>
        <source>Open a study settings file first.</source>
        <translation>Abra primeiro um ficheiro de definições de estudo.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="480"/>
        <source>Audit</source>
        <translation>Auditar</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="480"/>
        <source>Plan</source>
        <translation>Planear</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="483"/>
        <source>Switch to Plan mode</source>
        <translation>Mudar para o modo Planear</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="484"/>
        <source>Switch to Audit mode</source>
        <translation>Mudar para o modo Auditar</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="249"/>
        <source>&lt;b&gt;Step {n}: {name}&lt;/b&gt;&lt;br&gt;Not built yet.</source>
        <translation>&lt;b&gt;Passo {n}: {name}&lt;/b&gt;&lt;br&gt;Ainda não está feito.</translation>
    </message>
    <message>
        <location filename="../gui/dock.py" line="79"/>
        <source>Could not open the file: {error}</source>
        <translation>Não foi possível abrir o ficheiro: {error}</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="76"/>
        <source>STUDY</source>
        <translation>ESTUDO</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="79"/>
        <source>No study open</source>
        <translation>Nenhum estudo aberto</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="92"/>
        <source>Studies</source>
        <translation>Estudos</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="98"/>
        <source>Back to the start screen: open or create another study</source>
        <translation>Voltar ao ecrã inicial: abrir ou criar outro estudo</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="122"/>
        <source>Settings: check installation</source>
        <translation>Definições: verificar a instalação</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="233"/>
        <source>Step {n} of {total}</source>
        <translation>Passo {n} de {total}</translation>
    </message>
    <message>
        <location filename="../gui/header.py" line="253"/>
        <source>{step}: create a sample first.</source>
        <translation>{step}: crie primeiro uma amostra.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="25"/>
        <source>&lt;b&gt;Only audit inside these areas (optional)&lt;/b&gt;. Add one row per area, with the reason. With several rows, places inside any of them are kept.</source>
        <translation>&lt;b&gt;Auditar apenas dentro destas áreas (opcional)&lt;/b&gt;. Adicione uma linha por área, com o motivo. Com várias linhas, os locais dentro de qualquer uma delas são mantidos.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="28"/>
        <source>&lt;b&gt;Only sample inside these areas (optional)&lt;/b&gt;. Add one row per area, with the reason. With several rows, places inside any of them are kept.</source>
        <translation>&lt;b&gt;Amostrar só dentro destas áreas (opcional)&lt;/b&gt;. Adicione uma linha por área, com o motivo. Com várias linhas, os locais dentro de qualquer uma delas são mantidos.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="46"/>
        <source>Where do you want to check the dataset? Choose the area your team will cover.</source>
        <translation>Onde quer verificar o conjunto de dados? Escolha a área que a sua equipa vai cobrir.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="51"/>
        <source>A layer in this project</source>
        <translation>Uma camada deste projeto</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="52"/>
        <source>A file on my computer</source>
        <translation>Um ficheiro no meu computador</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="59"/>
        <source>Shapefile, GeoPackage or GeoJSON</source>
        <translation>Shapefile, GeoPackage ou GeoJSON</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="69"/>
        <source>Copy files into the study folder (recommended, keeps the study portable)</source>
        <translation>Copiar os ficheiros para a pasta do estudo (recomendado, mantém o estudo portátil)</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="80"/>
        <source>Add an area to keep...</source>
        <translation>Adicionar uma área a manter...</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="83"/>
        <source>Places outside every area you keep are left out. Marking areas to leave out (for example unsafe places) is not available yet. This is decided before the places are drawn. You cannot add places by hand afterwards.</source>
        <translation>Os locais fora de todas as áreas mantidas são deixados de fora. Marcar áreas a excluir (por exemplo locais inseguros) ainda não é possível. Isto decide-se antes de os locais serem sorteados. Não é possível acrescentar locais à mão depois.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="90"/>
        <source>Check and save</source>
        <translation>Verificar e guardar</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="163"/>
        <source>Why only this area? (e.g. 'built-up area 2020', 'project districts')</source>
        <translation>Porque apenas esta área? (p. ex. «área edificada 2020», «distritos do projeto»)</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="165"/>
        <source>Remove</source>
        <translation>Remover</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="198"/>
        <source>Choose the area</source>
        <translation>Escolher a área</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="100"/>
        <source>Where do you want to audit the dataset? Choose the area your team will cover.</source>
        <translation>Onde quer auditar o conjunto de dados? Escolha a área que a sua equipa vai cobrir.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="102"/>
        <source>Where do you want to collect samples? Choose the area your team will cover.</source>
        <translation>Onde quer recolher amostras? Escolha a área que a sua equipa vai cobrir.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="219"/>
        <source>Create or open a study first.</source>
        <translation>Crie ou abra primeiro um estudo.</translation>
    </message>
    <message>
        <location filename="../gui/pages/area.py" line="232"/>
        <source>Note: {note}</source>
        <translation>Nota: {note}</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="48"/>
        <source>Zoom to place</source>
        <translation>Ampliar para o local</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="53"/>
        <source>Start drawing</source>
        <translation>Começar a desenhar</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="57"/>
        <source>Mark place done</source>
        <translation>Marcar o local como concluído</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="58"/>
        <source>No buildings here</source>
        <translation>Aqui não há edifícios</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="59"/>
        <source>Can't tell</source>
        <translation>Não é possível dizer</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="63"/>
        <source>Could not reach this place</source>
        <translation>Não foi possível chegar a este local</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="64"/>
        <source>The place cannot be visited (unsafe, private, flooded). The next reserve place of its group is added to the end of the list.</source>
        <translation>O local não pode ser visitado (inseguro, privado, inundado). O local de reserva seguinte do seu grupo é acrescentado ao fim da lista.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="71"/>
        <source>Use my outlines as the reference</source>
        <translation>Usar os meus contornos como referência</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="74"/>
        <source>Show my outlines on the map</source>
        <translation>Mostrar os meus contornos no mapa</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="75"/>
        <source>Adds the layer 'Buildings you draw' again if it was removed, turns it on and zooms to your outlines</source>
        <translation>Volta a adicionar a camada «Buildings you draw» se foi removida, ativa-a e faz zoom aos seus contornos</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="95"/>
        <source>These outlines are training data: they are saved in the study folder (inputs/reference_buildings.gpkg). Never use them to audit a dataset trained on them.</source>
        <translation>Estes contornos são dados de treino: estão guardados na pasta do estudo (inputs/reference_buildings.gpkg). Nunca os use para auditar um conjunto de dados treinado com eles.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="308"/>
        <source>done</source>
        <translation>concluído</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="308"/>
        <source>no buildings here</source>
        <translation>aqui não há edifícios</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="309"/>
        <source>can't tell</source>
        <translation>não é possível dizer</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="309"/>
        <source>not yet</source>
        <translation>ainda não</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="310"/>
        <source>could not reach</source>
        <translation>não foi possível chegar</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="117"/>
        <source>Audit a dataset against these outlines</source>
        <translation>Auditar um conjunto de dados com estes contornos</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="118"/>
        <source>Your outlines are saved in the study folder. This opens the study in Audit mode with them as the reference; you then choose the dataset you are auditing.</source>
        <translation>Os seus contornos estão guardados na pasta do estudo. Isto abre o estudo no modo Auditar com eles como referência; depois escolhe o conjunto de dados que está a auditar.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="183"/>
        <source>The outlines file could not be opened.</source>
        <translation>Não foi possível abrir o ficheiro de contornos.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="240"/>
        <source>No outlines drawn yet. The layer 'Buildings you draw' is on the map, ready for drawing.</source>
        <translation>Ainda não há contornos desenhados. A camada «Buildings you draw» está no mapa, pronta para desenhar.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="256"/>
        <source>Stop drawing</source>
        <translation>Parar de desenhar</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="389"/>
        <source>Choose the dataset you are auditing under 'Dataset and reference' on the Product step first, then use your outlines as the reference.</source>
        <translation>Escolha primeiro o conjunto de dados que está a auditar em «Conjunto de dados e referência» no passo «Produto» e depois use os seus contornos como referência.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="394"/>
        <source>Saved: the audit now uses your outlines as the reference.</source>
        <translation>Guardado: a auditoria passa agora a usar os seus contornos como referência.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="141"/>
        <source>Draw the outline of every building you see in each place, then press 'Mark place done'. If there are none, press 'No buildings here'. Keep the dataset's own buildings hidden while you draw. </source>
        <translation>Desenhe o contorno de cada edifício que vir em cada local e depois prima «Marcar o local como concluído». Se não houver nenhum, prima «Aqui não há edifícios». Mantenha ocultos os edifícios do próprio conjunto de dados enquanto desenha. </translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="268"/>
        <source>The outlines could not be saved. Is the file open in another program?</source>
        <translation>Não foi possível guardar os contornos. O ficheiro está aberto noutro programa?</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="238"/>
        <source>Your outlines are on the map in the layer 'Buildings you draw': %1 drawn.</source>
        <translation>Os seus contornos estão no mapa na camada «Buildings you draw»: %1 desenhados.</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="156"/>
        <source>Drawing outlines is not available: %1</source>
        <translation>Desenhar contornos não está disponível: %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="311"/>
        <source>Place %1 of %2 (unit_id %3): %4</source>
        <translation>Local %1 de %2 (unit_id %3): %4</translation>
    </message>
    <message>
        <location filename="../gui/pages/building_labels.py" line="319"/>
        <source>drawn %1, no buildings %2, can't tell %3, not yet %4 of %5</source>
        <translation>desenhados %1, sem edifícios %2, não é possível dizer %3, ainda não %4 de %5</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="395"/>
        <source>This place is marked as not reached. Its group has no reserve place left, so the audit counts it as missing in its group.</source>
        <translation>Este local foi marcado como não alcançado. O seu grupo já não tem locais de reserva, por isso a auditoria conta-o como em falta no seu grupo.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="69"/>
        <source>Next unfinished</source>
        <translation>Seguinte por terminar</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="70"/>
        <source>Go to the next place with no class yet or marked "Can't tell".</source>
        <translation>Ir para o local seguinte sem classe ou marcado como "Não é possível dizer".</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="84"/>
        <source>Save a copy of the labels...</source>
        <translation>Guardar uma cópia das etiquetas...</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="85"/>
        <source>Optional. Run audit writes the labels file itself from your labelling.</source>
        <translation>Opcional. "Executar a auditoria" escreve o próprio ficheiro de etiquetas a partir da sua etiquetagem.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="126"/>
        <source>Label each sampled place. Look only at the image; the dataset's own answer is not shown.</source>
        <translation>Etiquete cada local amostrado. Olhe apenas para a imagem; a resposta do próprio conjunto de dados não é mostrada.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="335"/>
        <source>Save a copy of the labels</source>
        <translation>Guardar uma cópia das etiquetas</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="388"/>
        <source>Could not reach: %1. Reserve places in use: %2.</source>
        <translation>Não alcançados: %1. Locais de reserva em uso: %2.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="363"/>
        <source>Saved %1 labelled places to %2. Places marked "Can't tell" or not reached are in the file with no class; the audit leaves them out.</source>
        <translation>Foram guardados %1 locais etiquetados em %2. Os locais marcados como "Não é possível dizer" ou não alcançados estão no ficheiro sem classe; a auditoria deixa-os de fora.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="368"/>
        <source>The dataset's class is NOT in the file: %1</source>
        <translation>A classe do conjunto de dados NÃO está no ficheiro: %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="382"/>
        <source>(reserve %1 of group %2)</source>
        <translation>(reserva %1 do grupo %2)</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="189"/>
        <source>no class yet</source>
        <translation>ainda sem classe</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="398"/>
        <source>This place is marked as not reached. Reserve place %1 of its group was added as place %2 of %3.</source>
        <translation>Este local foi marcado como não alcançado. O local de reserva %1 do seu grupo foi acrescentado como local %2 de %3.</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="217"/>
        <source>Unfinished: place %1</source>
        <translation>Por terminar: local %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="205"/>
        <source>done %1, skipped %2, remaining %3 of %4</source>
        <translation>concluídos %1, ignorados %2, restantes %3 de %4</translation>
    </message>
    <message>
        <location filename="../gui/pages/field_labels.py" line="190"/>
        <source>Place %1 of %2 (unit_id %3)</source>
        <translation>Local %1 de %2 (unit_id %3)</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="124"/>
        <source>Your own layer</source>
        <translation>A sua própria camada</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="148"/>
        <source>Split the numbers into:</source>
        <translation>Dividir os números por:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="171"/>
        <source>Advanced</source>
        <translation>Avançado</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="191"/>
        <source>only if it came from another dataset</source>
        <translation>apenas se provém de outro conjunto de dados</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="311"/>
        <source>Advanced: smallest group size</source>
        <translation>Avançado: tamanho mínimo de um grupo</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="61"/>
        <source>Use for:</source>
        <translation>Usar para:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="127"/>
        <source>Any polygon layer: districts, remoteness, damage, assistance received.</source>
        <translation>Qualquer camada de polígonos: distritos, afastamento, danos, assistência recebida.</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="133"/>
        <source>Layer:</source>
        <translation>Camada:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="139"/>
        <source>Field:</source>
        <translation>Campo:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="189"/>
        <source>What was this layer made from?</source>
        <translation>A partir de que foi feita esta camada?</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="293"/>
        <source>Which socio-economic or geographic areas do you want to compare?&lt;br&gt;The sample will cover each group fairly, and results are reported per group.</source>
        <translation>Que zonas socioeconómicas ou geográficas quer comparar?&lt;br&gt;A amostra cobrirá cada grupo de forma justa e os resultados são comunicados por grupo.</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="319"/>
        <source>Smallest group size (places); smaller groups are merged</source>
        <translation>Tamanho mínimo de um grupo (locais); os grupos mais pequenos são fundidos</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="73"/>
        <source>Detail:</source>
        <translation>Detalhe:</translation>
    </message>
    <message>
        <location filename="../gui/pages/groups.py" line="53"/>
        <source>How is this group made, and what are its limits?</source>
        <translation>Como é feito este grupo e quais são os seus limites?</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="34"/>
        <source>Only needed if you have no reference for the sampled places. With a reference file chosen on the Product step, go straight to Run audit.</source>
        <translation>Só é necessário se não tiver referência para os locais da amostra. Com um ficheiro de referência escolhido no passo «Produto», avance diretamente para "Executar a auditoria".</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="46"/>
        <source>What to show under the places while you label. Choosing one hides the other backgrounds in the list.</source>
        <translation>O que é mostrado sob os locais enquanto etiqueta. Escolher um oculta os outros fundos da lista.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="52"/>
        <source>For satellite imagery, add it to the project as an XYZ layer (Browser panel: XYZ Tiles, New Connection), then choose it here. Use only imagery whose terms allow your use.</source>
        <translation>Para imagens de satélite, adicione-as ao projeto como camada XYZ (painel Navegador: Mosaicos XYZ, Nova ligação) e escolha-as aqui. Use apenas imagens cujas condições permitam o seu uso.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="63"/>
        <source>OpenStreetMap is for finding your way. Draw what you see on the imagery, not the OpenStreetMap outlines. If the dataset you audit comes from OpenStreetMap, do not use it here.</source>
        <translation>O OpenStreetMap serve para se orientar. Desenhe o que vê nas imagens, não os contornos do OpenStreetMap. Se o conjunto de dados que audita vem do OpenStreetMap, não o use aqui.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="85"/>
        <source>Labels made elsewhere</source>
        <translation>Etiquetas feitas noutro local</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="110"/>
        <source>Column with the dataset's class</source>
        <translation>Coluna com a classe do conjunto de dados</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="111"/>
        <source>Column with the checked class</source>
        <translation>Coluna com a classe verificada</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="117"/>
        <source>Load labels</source>
        <translation>Carregar etiquetas</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="140"/>
        <source>Choose file</source>
        <translation>Escolher ficheiro</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="204"/>
        <source>None</source>
        <translation>Nenhum</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="293"/>
        <source>Loading...</source>
        <translation>A carregar...</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="322"/>
        <source>The audit will use this file.</source>
        <translation>A auditoria vai usar este ficheiro.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="44"/>
        <source>Background:</source>
        <translation>Fundo:</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="93"/>
        <source>Load the labels you interpreted for the sample tiles. Each row must keep the &lt;i&gt;unit_id&lt;/i&gt; from the sample file.</source>
        <translation>Carregue as etiquetas que interpretou para os locais da amostra. Cada linha deve manter o &lt;i&gt;unit_id&lt;/i&gt; do ficheiro da amostra.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="220"/>
        <source>The background could not be added. Check the internet connection, or add your own imagery layer.</source>
        <translation>Não foi possível adicionar o fundo. Verifique a ligação à internet ou adicione a sua própria camada de imagens.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="231"/>
        <source>Credit: %1. Keep this credit on screenshots or maps you share.</source>
        <translation>Crédito: %1. Mantenha este crédito nas capturas de ecrã ou mapas que partilhar.</translation>
    </message>
    <message>
        <location filename="../gui/pages/labels.py" line="289"/>
        <source>Not loaded.</source>
        <translation>Não carregado.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="89"/>
        <source>Click a point on the map</source>
        <translation>Clique num ponto do mapa</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="97"/>
        <source>Save labels file...</source>
        <translation>Guardar o ficheiro de etiquetas...</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="346"/>
        <source>in progress</source>
        <translation>em curso</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="405"/>
        <source>The class could not be saved. Is the points file open in another program?</source>
        <translation>Não foi possível guardar a classe. O ficheiro de pontos está aberto noutro programa?</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="530"/>
        <source>Save labels file</source>
        <translation>Guardar o ficheiro de etiquetas</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="132"/>
        <source>Look at each point on the image and give it one class: click the point, then a class button or the class's number key. A place is finished when all its points have a class; if you cannot tell, press "Can't tell" for the whole place. Only the image is shown, not the dataset's own answer.</source>
        <translation>Olhe para cada ponto na imagem e dê-lhe uma classe: clique no ponto e depois num botão de classe ou na tecla numérica da classe. Um local está concluído quando todos os seus pontos têm uma classe; se não conseguir decidir, prima «Não é possível dizer» para todo o local. Só é mostrada a imagem, não a resposta do próprio conjunto de dados.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="179"/>
        <source>The points file could not be opened.</source>
        <translation>Não foi possível abrir o ficheiro de pontos.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="199"/>
        <source>not set</source>
        <translation>não definido</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="556"/>
        <source>Saved the class shares of %1 finished places to %2. Places marked "Can't tell" are in the file with no shares; the audit leaves them out. Places not finished are not in the file.</source>
        <translation>Foram guardadas as proporções de classe de %1 locais terminados em %2. Os locais marcados como "Não é possível dizer" estão no ficheiro sem proporções; a auditoria deixa-os de fora. Os locais não terminados não estão no ficheiro.</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="562"/>
        <source>The dataset's shares are NOT in the file, so the audit cannot use it yet: %1</source>
        <translation>As proporções do conjunto de dados NÃO estão no ficheiro, por isso a auditoria ainda não o pode usar: %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="149"/>
        <source>The point grid is not available: %1</source>
        <translation>A grelha de pontos não está disponível: %1</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="354"/>
        <source>Point %1 of %2: %3 (points with a class: %4)</source>
        <translation>Ponto %1 de %2: %3 (pontos com classe: %4)</translation>
    </message>
    <message>
        <location filename="../gui/pages/land_cover_labels.py" line="369"/>
        <source>done %1, can't tell %2, remaining %3 of %4</source>
        <translation>concluídos %1, não é possível dizer %2, restantes %3 de %4</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="21"/>
        <source>The dataset's class (read when you run the audit)</source>
        <translation>A classe do conjunto de dados (lida ao executar a auditoria)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="31"/>
        <source>Field with the dataset's class</source>
        <translation>Campo com a classe do conjunto de dados</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="34"/>
        <source>At the centre of the place</source>
        <translation>No centro do local</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="35"/>
        <source>Covering most of the place</source>
        <translation>A que cobre a maior parte do local</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="36"/>
        <source>The dataset's class of a place is</source>
        <translation>A classe do conjunto de dados de um local é</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="41"/>
        <source>Ground the dataset leaves empty counts as</source>
        <translation>O terreno que o conjunto de dados deixa vazio conta como</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="71"/>
        <source>(not counted: refuse)</source>
        <translation>(não contado: recusar)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="72"/>
        <source>(no class)</source>
        <translation>(sem classe)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="79"/>
        <source>Choose the dataset under 'Dataset and reference' first.</source>
        <translation>Escolha primeiro o conjunto de dados em «Conjunto de dados e referência».</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="82"/>
        <source>The dataset is a raster: the dataset value of each class is set under 'Classes' on the Product step.</source>
        <translation>O conjunto de dados é um raster: o valor do conjunto de dados de cada classe é indicado em «Classes» no passo «Produto».</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_class_box.py" line="86"/>
        <source>Only read when you run the audit, so the dataset's answer is never shown while you label.</source>
        <translation>Só é lida ao executar a auditoria, por isso a resposta do conjunto de dados nunca é mostrada enquanto etiqueta.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="252"/>
        <source>The class buttons on the Label step follow this order.</source>
        <translation>Os botões de classe do passo «Etiquetas» seguem esta ordem.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="57"/>
        <source>I don't have this dataset: download it for my area</source>
        <translation>Não tenho este conjunto de dados: baixá-lo para a minha área</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="64"/>
        <source>Name for the report *</source>
        <translation>Nome para o relatório *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="67"/>
        <source>column name (optional)</source>
        <translation>nome da coluna (opcional)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="69"/>
        <source>e.g. 0.5</source>
        <translation>p. ex. 0.5</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="70"/>
        <source>Confidence column</source>
        <translation>Coluna de confiança</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="71"/>
        <source>Minimum confidence</source>
        <translation>Confiança mínima</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="96"/>
        <source>I will draw the buildings in FairSample (Label step)</source>
        <translation>Vou desenhar os edifícios no FairSample (passo «Etiquetas»)</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="97"/>
        <source>I have a reference file</source>
        <translation>Tenho um ficheiro de referência</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="112"/>
        <source>Checked reference *</source>
        <translation>Referência verificada *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="114"/>
        <source>The checked class of each place is given on the Label step: label the sampled places in FairSample, or load labels made elsewhere.</source>
        <translation>A classe verificada de cada local é dada no passo «Etiquetas»: etiquete os locais da amostra no FairSample, ou carregue etiquetas feitas noutro lugar.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="132"/>
        <source>The whole area</source>
        <translation>Toda a área</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="133"/>
        <source>It is complete in some zones only</source>
        <translation>Está completa apenas em algumas zonas</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="134"/>
        <source>Only some places, collected where it was convenient</source>
        <translation>Apenas alguns locais, recolhidos onde foi conveniente</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="155"/>
        <source>Who made it and when, e.g. 'drawn by the 2025 field team'</source>
        <translation>Quem a fez e quando, p. ex. 'desenhada pela equipa de campo de 2025'</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="190"/>
        <source>Where is the reference complete?</source>
        <translation>Onde está a referência completa?</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="246"/>
        <source>Read classes from the dataset</source>
        <translation>Ler as classes do conjunto de dados</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="248"/>
        <source>Add</source>
        <translation>Adicionar</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="253"/>
        <source>Move up</source>
        <translation>Subir</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="256"/>
        <source>Move down</source>
        <translation>Descer</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="306"/>
        <source>Choose the dataset first, then press 'Read classes from the dataset'.</source>
        <translation>Escolha primeiro o conjunto de dados e depois prima «Ler as classes do conjunto de dados».</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="396"/>
        <source>Advanced settings</source>
        <translation>Definições avançadas</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="436"/>
        <source>Check and save below saves these too.</source>
        <translation>«Verificar e guardar» abaixo também os guarda.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="604"/>
        <source>Product settings saved.</source>
        <translation>Definições do produto guardadas.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="613"/>
        <source>The confidence limit must be a number, for example 0.5.</source>
        <translation>O limite de confiança tem de ser um número, por exemplo 0.5.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="621"/>
        <source>Checking...</source>
        <translation>A verificar...</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="50"/>
        <source>&lt;b&gt;Dataset and reference&lt;/b&gt;&lt;br&gt;Which dataset are you auditing, and what is it compared with?</source>
        <translation>&lt;b&gt;Conjunto de dados e referência&lt;/b&gt;&lt;br&gt;Que conjunto de dados está a auditar e em relação a quê?</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="130"/>
        <source>Does your reference cover the whole area, or only some places?</source>
        <translation>A sua referência cobre toda a área ou apenas alguns locais?</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="144"/>
        <source>Where is the reference complete? *</source>
        <translation>Onde está a referência completa? *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="157"/>
        <source>Describe it for the report *</source>
        <translation>Descreva-a para o relatório *</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="175"/>
        <source>Only places wholly inside these zones are sampled and audited. The report says so.</source>
        <translation>Só os locais inteiramente dentro destas zonas são amostrados e auditados. O relatório indica-o.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="177"/>
        <source>No lights: FairSample shows where your reference is, what it shows there, and which sampled places still need it. Draw those in FairSample to get a full audit.</source>
        <translation>Sem semáforos: o FairSample mostra onde está a sua referência, o que ela mostra aí e que locais da amostra ainda precisam dela. Desenhe-os no FairSample para obter uma auditoria completa.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="225"/>
        <source>&lt;b&gt;Classes&lt;/b&gt;&lt;br&gt;The classes the dataset uses. You give each sampled place one of them on the Label step.</source>
        <translation>&lt;b&gt;Classes&lt;/b&gt;&lt;br&gt;As classes que o conjunto de dados usa. No passo «Etiquetas» dá uma delas a cada local da amostra.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="237"/>
        <source>Class</source>
        <translation>Classe</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="237"/>
        <source>Dataset value</source>
        <translation>Valor do conjunto de dados</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="309"/>
        <source>The dataset stores each class as a number (its dataset value). Rename a class if you like; keep its value.</source>
        <translation>O conjunto de dados guarda cada classe como um número (o seu valor do conjunto de dados). Pode mudar o nome de uma classe; mantenha o seu valor.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="312"/>
        <source>The dataset stores the class names in this field. Keep the names as the dataset writes them.</source>
        <translation>O conjunto de dados guarda os nomes das classes neste campo. Mantenha os nomes tal como o conjunto de dados os escreve.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="412"/>
        <source>How much overlap counts as a match</source>
        <translation>Que sobreposição conta como correspondência</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="424"/>
        <source>Where to read the dataset and the reference</source>
        <translation>Onde ler o conjunto de dados e a referência</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="524"/>
        <source>Open or create a study first.</source>
        <translation>Abra ou crie primeiro um estudo.</translation>
    </message>
    <message>
        <location filename="../gui/pages/map_reference.py" line="379"/>
        <source>%1 classes read from the dataset. Check the names, then press Check and save.</source>
        <translation>%1 classes lidas do conjunto de dados. Verifique os nomes e depois prima «Verificar e guardar».</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="19"/>
        <source>outlines of buildings</source>
        <translation>contornos de edifícios</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="20"/>
        <source>a dataset of classes</source>
        <translation>um conjunto de dados de classes</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="21"/>
        <source>damage levels per building</source>
        <translation>níveis de danos por edifício</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="47"/>
        <source>What dataset are you checking?</source>
        <translation>Que conjunto de dados está a verificar?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="74"/>
        <source>Why are you sampling?</source>
        <translation>Porque está a amostrar?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="93"/>
        <source>How big is one place to check?</source>
        <translation>Qual é o tamanho de um local a verificar?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="102"/>
        <source>Custom</source>
        <translation>Personalizado</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="117"/>
        <source>Advanced: random seed, dataset sources, cores</source>
        <translation>Avançado: semente aleatória, fontes do conjunto de dados, núcleos</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="130"/>
        <source>New random seed</source>
        <translation>Nova semente aleatória</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="132"/>
        <source>Seed</source>
        <translation>Semente</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="142"/>
        <source>e.g. vhr_imagery, another_model</source>
        <translation>p. ex. vhr_imagery, outro_modelo</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="252"/>
        <source>Advanced: random seed, dataset sources</source>
        <translation>Avançado: semente aleatória, fontes do conjunto de dados</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="139"/>
        <source>What was this dataset made from? (only if not in the list)</source>
        <translation>A partir de que foi feito este conjunto de dados? (apenas se não estiver na lista)</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="156"/>
        <source>Use up to</source>
        <translation>Usar até</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="158"/>
        <source>cores</source>
        <translation>núcleos</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="205"/>
        <source>What dataset are you auditing?</source>
        <translation>Que conjunto de dados está a auditar?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="207"/>
        <source>What kind of dataset are the samples for?</source>
        <translation>A que tipo de conjunto de dados se destinam as amostras?</translation>
    </message>
    <message>
        <location filename="../gui/pages/product.py" line="210"/>
        <source>How big is one place to sample?</source>
        <translation>Qual é o tamanho de um local a amostrar?</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="65"/>
        <source>&lt;b&gt;Results&lt;/b&gt;</source>
        <translation>&lt;b&gt;Resultados&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="66"/>
        <source>Open results folder...</source>
        <translation>Abrir a pasta de resultados...</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="72"/>
        <source>No results yet. Run the audit first, or open a results folder.</source>
        <translation>Ainda não há resultados. Execute primeiro a auditoria ou abra uma pasta de resultados.</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="78"/>
        <source>Groups by</source>
        <translation>Grupos por</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="101"/>
        <source>ⓘ What do the colours mean?</source>
        <translation>ⓘ O que significam as cores?</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="122"/>
        <source>Show the design on the map</source>
        <translation>Mostrar o desenho no mapa</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="123"/>
        <source>Adds all places coloured by group and the sampled places outlined</source>
        <translation>Adiciona todos os locais coloridos por grupo e os locais amostrados com contorno</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="126"/>
        <source>Full technical report (HTML)</source>
        <translation>Relatório técnico completo (HTML)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="128"/>
        <source>Notes...</source>
        <translation>Notas...</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="129"/>
        <source>Write notes on a group or a place. Notes never change a number.</source>
        <translation>Escreva notas sobre um grupo ou um local. As notas nunca alteram um número.</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="132"/>
        <source>Save a copy...</source>
        <translation>Guardar uma cópia...</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="133"/>
        <source>Save the results or the design as CSV or GeoJSON. PDF comes later.</source>
        <translation>Guarde os resultados ou o desenho como CSV ou GeoJSON. O PDF virá mais tarde.</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="156"/>
        <source>&lt;b&gt;1. Where the reference is&lt;/b&gt;</source>
        <translation>&lt;b&gt;1. Onde está a referência&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="163"/>
        <source>&lt;b&gt;2. What it shows there&lt;/b&gt; (not representative; not an estimate)</source>
        <translation>&lt;b&gt;2. O que mostra aí&lt;/b&gt; (não representativo; não é uma estimativa)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="178"/>
        <source>Show places to label on the map</source>
        <translation>Mostrar no mapa os locais por etiquetar</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="180"/>
        <source>Draw the missing buildings</source>
        <translation>Desenhar os edifícios em falta</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="181"/>
        <source>Copies your outlines into the study and opens the Label step with the places still to label</source>
        <translation>Copia os seus contornos para o estudo e abre o passo Etiquetar com os locais ainda por etiquetar</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="413"/>
        <source>Open results folder</source>
        <translation>Abrir a pasta de resultados</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="170"/>
        <source>&lt;b&gt;3. What is missing for a real audit&lt;/b&gt;</source>
        <translation>&lt;b&gt;3. O que falta para uma auditoria real&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="375"/>
        <source>Group</source>
        <translation>Grupo</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="375"/>
        <source>Share of the area</source>
        <translation>Parte da área</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="376"/>
        <source>Places with the reference</source>
        <translation>Locais com a referência</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="377"/>
        <source>Share of those places</source>
        <translation>Parte desses locais</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="387"/>
        <source>Places</source>
        <translation>Locais</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="387"/>
        <source>Missed (omission)</source>
        <translation>Em falta (omissão)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="388"/>
        <source>Extra (commission)</source>
        <translation>A mais (comissão)</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="393"/>
        <source>Sampled</source>
        <translation>Na amostra</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="393"/>
        <source>Already there</source>
        <translation>Já existem</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="394"/>
        <source>To label</source>
        <translation>Por etiquetar</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="436"/>
        <source>Places to label</source>
        <translation>Locais por etiquetar</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="215"/>
        <source>&lt;b&gt;Results: {name}&lt;/b&gt;</source>
        <translation>&lt;b&gt;Resultados: {name}&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="267"/>
        <source>&lt;b&gt;Design: {name}&lt;/b&gt;</source>
        <translation>&lt;b&gt;Desenho: {name}&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="467"/>
        <source>Could not save</source>
        <translation>Não foi possível guardar</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="469"/>
        <source>Saved {path}</source>
        <translation>{path} guardado</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="286"/>
        <source>Next: on the Label step, label the sampled places, then press Run audit.</source>
        <translation>A seguir: no passo «Etiquetas», etiquete os locais da amostra e depois clique em "Executar a auditoria".</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="406"/>
        <source>{n} places</source>
        <translation>{n} locais</translation>
    </message>
    <message>
        <location filename="../gui/pages/results.py" line="335"/>
        <source>Does the dataset work equally well for every group?</source>
        <translation>O conjunto de dados funciona igualmente bem para cada grupo?</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="17"/>
        <source>To change the area, the groups or the number of places, open this study in Plan mode and draw a new sample. Places already labelled will not match it.</source>
        <translation>Para alterar a área, os grupos ou o número de locais, abra este estudo no modo Planear e sorteie uma nova amostra. Os locais já etiquetados deixarão de corresponder.</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="48"/>
        <source>To include an area, add it as a group (or keep only some areas) before the draw. Places cannot be added afterwards.</source>
        <translation>Para incluir uma área, adicione-a como grupo (ou mantenha apenas algumas áreas) antes do sorteio. Não é possível acrescentar locais depois.</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="56"/>
        <source>Open in Plan mode</source>
        <translation>Abrir no modo Planear</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="96"/>
        <source>Advanced: extra files to save</source>
        <translation>Avançado: ficheiros adicionais a guardar</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="119"/>
        <source>Save this choice</source>
        <translation>Guardar esta escolha</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="190"/>
        <source>A sample already exists</source>
        <translation>Já existe uma amostra</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="196"/>
        <source>Create new</source>
        <translation>Criar nova</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="103"/>
        <source>Also save:</source>
        <translation>Guardar também:</translation>
    </message>
    <message>
        <location filename="../gui/pages/sample.py" line="165"/>
        <source>The sample was drawn with</source>
        <translation>A amostra foi sorteada com</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="25"/>
        <source>Recommended (worked out from your settings)</source>
        <translation>Recomendado (calculado a partir das suas definições)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="27"/>
        <source>Our own number</source>
        <translation>O nosso próprio número</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="80"/>
        <source>Some groups get more (set in the settings file)</source>
        <translation>Alguns grupos recebem mais (definido no ficheiro de definições)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="89"/>
        <source>Advanced: optimal allocation</source>
        <translation>Avançado: repartição ótima</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="104"/>
        <source>Show expected numbers</source>
        <translation>Mostrar os números esperados</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="105"/>
        <source>An estimate from the saved settings</source>
        <translation>Uma estimativa a partir das definições guardadas</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="130"/>
        <source>Advanced: precision and expected accuracy</source>
        <translation>Avançado: precisão e exatidão esperada</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="181"/>
        <source>Advanced: reserve places</source>
        <translation>Avançado: locais de reserva</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="299"/>
        <source>Working it out...</source>
        <translation>A calcular...</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="23"/>
        <source>How many places can your team label?</source>
        <translation>Quantos locais pode a sua equipa etiquetar?</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="47"/>
        <source>Minutes per place (your estimate)</source>
        <translation>Minutos por local (a sua estimativa)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="61"/>
        <source>How should places be shared between groups?</source>
        <translation>Como devem ser repartidos os locais entre os grupos?</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="139"/>
        <source>Precision wanted per group (plus or minus)</source>
        <translation>Precisão pretendida por grupo (mais ou menos)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="150"/>
        <source>How accurate do you expect the dataset to be? (a guess)</source>
        <translation>Que exatidão espera do conjunto de dados? (uma estimativa)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="189"/>
        <source>Reserve places per group (share of its sample)</source>
        <translation>Locais de reserva por grupo (proporção da sua amostra)</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="282"/>
        <source>Choose your own number to see the time it needs, or use Show expected numbers below.</source>
        <translation>Escolha o seu próprio número para ver o tempo necessário, ou use Mostrar os números esperados abaixo.</translation>
    </message>
    <message>
        <location filename="../gui/pages/size.py" line="279"/>
        <source>Your own number: {n}</source>
        <translation>O seu próprio número: {n}</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="19"/>
        <source>Find out whether a dataset (for example building footprints from AI) works equally well for different socio-economic or geographic areas.</source>
        <translation>Verifique se um conjunto de dados (por exemplo, contornos de edifícios obtidos com IA) funciona igualmente bem para as diferentes zonas socioeconómicas ou geográficas.</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="21"/>
        <source>New audit</source>
        <translation>Nova auditoria</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="23"/>
        <source>Get a list of places to label so every socio-economic or geographic area is covered fairly.</source>
        <translation>Obtenha uma lista de locais a etiquetar para que cada zona socioeconómica ou geográfica fique coberta de forma justa.</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="25"/>
        <source>New plan</source>
        <translation>Novo plano</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="38"/>
        <source>&lt;h3&gt;Welcome to FairSample&lt;/h3&gt;What do you want to do?</source>
        <translation>&lt;h3&gt;Bem-vindo ao FairSample&lt;/h3&gt;O que quer fazer?</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="58"/>
        <source>Open study...</source>
        <translation>Abrir um estudo...</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="64"/>
        <source>Recent: none yet</source>
        <translation>Recente: nenhum ainda</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="83"/>
        <source>audit</source>
        <translation>auditoria</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="83"/>
        <source>plan</source>
        <translation>planeamento</translation>
    </message>
    <message>
        <location filename="../gui/pages/start.py" line="88"/>
        <source>Recent:</source>
        <translation>Recentes:</translation>
    </message>
</context>
</TS>
