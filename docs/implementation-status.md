# Реестр содержимого и журнал проверки — Christmas Collection

Последнее обновление: 10 декабря 2026 года  
Источник ресурсов: `assets-source/packs/ChristmasPack_26.3_v3.3.zip`. Это единственный источник текстур и остальных скопированных ресурсов мода.
Текущая production-сборка: `christmas-collection-2.0.62.jar` в корне репозитория.
Кандидат клиентской проверки: `christmas-collection-2.0.71.jar` в PR #63; он не заменяет production-сборку до слияния.
В репозитории сохраняется текущий production JAR в корне и до 10 предыдущих версий в `archive/`. Более старые архивные JAR автоматически удаляются; исторические записи ниже могут описывать сборки, которые больше не хранятся для скачивания.

## Учёт версий основного JAR

- Текущий архив скачиваемых предыдущих сборок ограничен версиями `2.0.53`–`2.0.61`; более старые JAR удалены из Git, но исторические записи и контрольные суммы ниже сохранены для справки.
- Предыдущая production-сборка: `archive/christmas-collection-2.0.21.jar`; размер 1 609 910 байт. Git blob SHA: `b423dfc54a716fa85e4674191f27418438aa7afe`.
- Предыдущая production-сборка: `archive/christmas-collection-2.0.24.jar`; размер 1 668 323 байта. Git blob SHA до переноса в архив: `8fe46a0729435b24b2deaf55f1ab6b711fbe7478`.
- Предыдущая production-сборка: `archive/christmas-collection-2.0.25.jar`; размер 1 747 545 байт. Git blob SHA: `d82d6b717fa7dad31d76af69afc59f5be01b0d81`.
- Предыдущая production-сборка: `archive/christmas-collection-2.0.27.jar`; размер 1 776 770 байт. Git blob SHA: `646492b9bea2071f78735dd4a76b0a78195769b3`.
- Предыдущая production-сборка: `archive/christmas-collection-2.0.28.jar`; размер 1 778 694 байта. Git blob SHA: `4fd64133cd9112fc182b91e2de3786bc6466c905`; SHA-256: `57f2330f98b70a29145e86acba49bb89b068d9d1b6534febc3f08d7a3650bcf5`.
- В версии 2.0.10 объединены рождественское растение какао и какао-бобы: один предмет `christmas_cocoa_beans` одновременно используется для размещения рождественского блока какао и для выпадения его loot table. Отдельного нерабочего предмета `christmas_cocoa` больше нет.
- Добавлены снежки к прямым рецептам превращения девяти предметов, у которых ванильный одиночный предмет уже является ингредиентом отдельного рецепта: какао-бобы, сахарный тростник, блок слизи, розовые лепестки, пион, сирень, розовый куст, подсолнух и полевые цветы. Обратные превращения остаются 1:1. Для 12 цветов сохранены прямые рецепты со снежком и добавлены обратные рецепты 1:1.
- Теперь имеется 144 общих рецепта обмена для 39 block-item и 33 отдельных предметов, плюс 24 рецепта цветов. `potted_spruce_sapling` остаётся исключением: в Minecraft это block-only блок без самостоятельного предмета. Блок какао и какао-бобы используют один общий предмет и не дублируются.
- Для всех 91 копий блоков и 34 исходных ID предметов заданы проверенные английские и русские названия. Креативная вкладка показывает какао-бобы один раз.
- В версии 2.0.12 исправлено окрашивание рождественских подарков и носков. Все 17 рождественских носков добавлены в vanilla item tag `minecraft:bundles`, а все 17 вариантов подарков — в `minecraft:shulker_boxes`. Теги расширяются с `replace: false`; исходные 17 ванильных значений каждого набора сохранены. `ModTransmute` явно регистрирует все цвета шалкербоксов как пары для dye-transmute, а `TransmuteRecipeMixin` оставляет рождественский ID и сохраняет содержимое/компоненты предмета при смене цвета.
- Названия лодок с рождественским сундуком, носков, рождественской кружки, гирлянды, вагонетки с рождественским сундуком, блока рождественской слизи, ёлочки, снеговика, сгустков и яйца призыва сохранены в общей карте `en_us`/`ru_ru`; все 91 блока и 34 item ID проходят точную проверку переводов.
- GitHub Actions run #156 завершился успешно: оба item tag файла, полный набор vanilla/Christmas значений, генерация ресурсов, локализация, сборка 2.0.12, проверка упакованного JAR и smoke-test выделенного сервера с загрузкой datapack пройдены. Само окрашивание ещё нужно подтвердить в игровом клиенте; счётчик игровых проверок остаётся 51/91.
- В версии 2.0.13 добавлен отдельный блок `christmas_leaves:christmas_garland` на основе `assets-source/blockbench/oeoqf.bbmodel`; в ней были проверены модель из 59 кубов, четыре горизонтальные ориентации, `light_emission: 15` у 35 кубов `light` и world light level 15. PR CI #47087919304 и production GitHub Actions run #161 (ID `47088879023`) проверили сборку и серверную загрузку. Первичная установка ещё ожидала клиентской проверки.
- В версии 2.0.14 добавлена LabPBR-карта `christmas_garland_s.png`, извлекаемая вместе с основной 128×128 текстурой непосредственно из `assets-source/blockbench/oeoqf.bbmodel`. У модели пять общих UV-островков лампочек; их emissive-данные задаются `_s` картой. Блок ставится в обычные позиции размещения без требования опоры, на любую кликнутую грань, но остаётся вертикальным. Направление берётся из горизонтального взгляда игрока; тонкая кромка модели находится на дальней от игрока стороне ячейки. PR CI #47104845895 и production GitHub Actions run #167 (ID `47105287303`) успешно проверили обе текстуры, ресурсы, компиляцию, JAR и загрузку на выделенном сервере. Production run переместил `christmas-collection-2.0.13.jar` в `archive/` и записал JAR 2.0.14 в корень репозитория. На момент выпуска 2.0.14 угловой/стыковочный вариант с отдельной геометрией был отложен; автоматический внешний угол реализован в версии 2.0.17. Визуальный эффект LabPBR с Complementary, цепочки, ориентации и реальное освещение пока требуют проверки в клиенте.
- В версии 2.0.15 генератор начал извлекать основную текстуру `texture` и LabPBR `texture_s.png` из `assets-source/blockbench/oeoqf.bbmodel` побайтно, без перекраски и изменения альфы. В preflight и проверке JAR добавлено точное сравнение обеих PNG с исходником.
- В версии 2.0.16 после загрузки новой `assets-source/blockbench/oeoqf.bbmodel` production workflow #177 (run ID `47123144480`, commit `e90dda8697c126a972e618a9bdd15135f9bb241d`) автоматически заново сгенерировал и опубликовал JAR из актуальной модели. Шаг генерации модели, проверка всех ресурсов, компиляция, проверка упакованного JAR и smoke-test выделенного сервера завершились успешно. Обе встроенные текстуры `texture` и `texture_s.png` были извлечены из актуального Blockbench-файла и сверены побайтно с выходными PNG. Предыдущий JAR 2.0.15 перемещён в `archive/`; актуальный JAR 2.0.16 опубликован в корне репозитория.
- Последняя загрузка `assets-source/blockbench/oeoqf.bbmodel` с коммитом `23b64655d06d9105ec3b016fe8daaaa4795a53f0` была включена следующим автоматическим production workflow #179 (run ID `47140622102`). Генерация модели и всех ресурсов, компиляция, JAR validation и серверный smoke-test завершились успешно. Обновлённый JAR 2.0.16 опубликован в корне; размер 1 596 202 байта.
- Версия 2.0.17 была первой попыткой углового соединения, но её условие проверяло соседнюю клетку вместо диагональной пары через общий опорный блок. Эта реализация не соответствовала нужной схеме и заменена в версии 2.0.18.
- В версии 2.0.18 уголок из `assets-source/blockbench/garland_outer_corner.bbmodel` подключён как дополнительная геометрия той же `christmas_garland` через `multipart`; отдельный блок или предмет не создаётся. Основная геометрия из 59 кубов, исходные PNG и LabPBR-освещение не меняются. Production workflow #184 (run ID `47159111594`, commit `9c14bdb042fea0484dae8728c4e03d6f4dc0063e`) успешно выполнил генерацию, проверки, компиляцию и smoke-test; предыдущий JAR 2.0.17 перемещён в `archive/`, JAR 2.0.18 опубликован в корне.
- В версии 2.0.19 исправлено обнаружение углового соединения на листьях и других блоках без sturdy-граней. Теперь условие проверяет, что опорная клетка не является воздухом, в диагональной клетке находится вторая `christmas_garland`, а её `FACING` и вычисленная опора указывают на ту же общую клетку. Проверки `isFaceSturdy` больше нет. Установка/разрушение, multipart-модель, блок и предмет остались прежними; отдельный блок уголка не добавлялся. Production workflow #186 (run ID `47173146754`, commit `5bb73d1c99cce23d818eabde0510480691002446`) успешно выполнил генерацию, preflight, компиляцию, проверку JAR и smoke-test выделенного сервера; JAR 2.0.18 перемещён в `archive/`, JAR 2.0.19 опубликован в корне. Визуальный тест на стороне клиента ещё нужен.
- В версии 2.0.20 добавлены chest-slot equipment asset и glider-компонент для копии элитры, отдельная текстура надетых крыльев, исправления item-моделей книжной полки/замёрзшей кувшинки/листового опада и настройка flammability.
- В версии 2.0.21 добавлены отдельная текстура луча маяка и `ChristmasBeaconRenderer`. Рендерер использует ванильную геометрию, анимацию и оба слоя луча, меняя текстуру только для рождественской копии. Run #201 прошёл сборку и серверный smoke-test; клиентская визуальная проверка ещё не выполнена.
- В версии 2.0.22 добавлены девять отдельных сущностей `ChestBoat` и одна `ChestRaft`. Копии `BoatItem` ссылаются на новые типы сущностей, а фабрики возвращают соответствующий рождественский предмет при подборе/дропе. Восемь пород лодок и бамбуковый плот используют оригинальные PNG ресурспака; Pale Oak использует ванильную текстуру, потому что отдельной Pale Oak PNG в паке нет. Run #204 успешно проверил компиляцию, упаковку JAR и загрузку на выделенном сервере. Клиентские проверки установки, катания и сундуков ещё не выполнялись.
- В версии 2.0.23 исправлен идентификатор текстуры луча рождественского маяка: теперь он включает `.png` и совпадает с путём скопированного ресурса. Preflight проверяет точный путь, а Run #211 успешно прошёл всю сборку и серверный smoke-test.
- В корне хранится только самый новый JAR; все предыдущие версии перемещаются в `archive/`.
- Номер меняется только у основного production JAR (Gradle task `remapJar`) и его файла в корне репозитория.
- Версия мода в `fabric.mod.json`, registry ID, namespace `christmas_leaves` и имена исходных пакетов не меняются при таком повышении номера JAR.
- Предыдущие JAR сохраняются под уникальными именами в папке `archive/`, чтобы их можно было скачать отдельно.

## Версия 2.0.32 — удаление незапрошенного варианта −12 px

- Убран ручной режим −12 px из цикла переключения. После −8 px теперь сразу выбирается −13 px; диапазон `mode` снова 0–8, все существовавшие до 2.0.31 режимы сохранены.
- Генератор больше не создаёт основную и угловые модели со смещением −12 px. Preflight проверяет их отсутствие и в ресурсах, и в собранном JAR.
- Снежные слои 0–8 на том же блоке сохранены. Предмет `minecraft:snow` добавляет слой, предметы `minecraft:shovels` снимают слой.
- Автоматический выбор −8 px для нижних полублоков/нижней стороны прямых нижних ступенек и −13 px для закрытых нижних люков сохранён без изменений.
- PR #32 объединён коммитом `e6d372e52f16bab7875eba8c397bb1662aa6f6cf`. Production run `47416823626` завершился успешно: генерация ресурсов, Preflight, Java build, JAR validation и dedicated-server smoke test пройдены.
- JAR 2.0.32 опубликован в корне коммитом `f8b551a050902bd6c7c6586e920069b646d6ef3c`; размер 1 788 992 байта; Git blob SHA `6d3c455e1e5d77855d15244df4a7091b2f2f409b`; SHA-256 `ed9cb4baa82068264e1b575f6aa16c7b74ec70bb261270ccbd2802c819bc6c30`.
- JAR 2.0.31 перемещён в `archive/christmas-collection-2.0.31.jar`. Клиентская проверка рендера и взаимодействий в Minecraft 26.3 с Sodium, Iris и EMF ещё требуется.

## Версия 2.0.31 — снежные слои гирлянды

- Сохранена базовая реализация 2.0.30: автоматический offset −8 px на нижнем полублоке/нижней стороне прямой нижней ступеньки, offset −13 px на закрытом нижнем люке, а также исправленные зеркальные варианты диагональной пары.
- В 2.0.31 ошибочно попал дополнительный ручной вариант −12 px, которого пользователь не просил. Исправление убирает его в 2.0.32; автоматические варианты −8/−13 px и остальные режимы сохраняются.
- В тот же блок добавлено `snow_layers` 0–8. Предмет `minecraft:snow` добавляет слой, предметы тега `minecraft:shovels` снимают слой; для рендера используются ванильные `snow_height2`…`snow_height14` и `snow_block`. Форма снега объединяется с формой гирлянды, отдельный блок или предмет мода не создаётся.
- Production GitHub Actions run `47414688792` завершился успешно: генерация ресурсов, Preflight, компиляция Java, проверка упакованного JAR и dedicated-server smoke test пройдены. PR #31 объединён коммитом `478d2ecce2defd9674db07be2e64325bd67f2250`; production JAR опубликован в корне коммитом `ec00779f67a542b7a0d95b22c0f5373487cf4858`.

## Предыдущая production-сборка 2.0.31

- Файл: `christmas-collection-2.0.31.jar`; размер 1 793 209 байт.
- Git blob SHA: `39ca8970faf0a6a39d449ccfcccb41428b4cba72`.
- SHA-256: `68213169b7235e1a469688a3df16edc52ae2b65aae63f4c435fd26293204063b`.
- Предыдущий JAR 2.0.30 перемещён в `archive/christmas-collection-2.0.30.jar`.
- Визуальную/интерактивную проверку в клиенте Minecraft 26.3 с Sodium, Iris и EMF ещё требуется выполнить; CI не подтверждает клиентский рендер.

## Версия 2.0.30 — смещённые варианты гирлянды и исправление диагональных пар

- Отдельная `polyblockinair.bbmodel` удалена. Генератор создаёт производные модели основной геометрии со смещением на 8 px для нижнего полублока и нижней стороны нижней ступеньки, а также на 13 px для закрытого нижнего люка толщиной 3 px. Угловые overlay-модели генерируются с теми же смещениями и зеркальными вариантами.
- ПКМ пустой рукой на любой опоре циклически переключает основную модель, −8 px, −13 px, воздушную, обе ориентации `stypenka`, обе ориентации `stypenka2`, затем автоматический выбор.
- Исправлен диагональный blockstate: `pair_reversed=false` выбирает исходную `stypenka2`, а `pair_reversed=true` — её горизонтальное зеркало. Ранее в 2.0.29 оба случая выбирали исходную модель, несмотря на правильное вычисление свойства в Java.
- Production GitHub Actions run `47411916738` завершился успешно: генерация ресурсов, Preflight, компиляция Java, проверка JAR и серверный smoke-test пройдены. JAR 2.0.29 перемещён в `archive/`; JAR 2.0.30 опубликован в корне коммитом `69c4d021b6ef853185be81107346b2be68406930`.
- JAR 2.0.30: 1 788 102 байта; Git blob SHA `2b40b4dea7a5d0bfdbd7d68d08c93f89084bcb10`; SHA-256 `4cd7850e1fb023ddec9e2b571fea35c0df1b4309b44572a2fc6608511524dc12`.
- Клиентская проверка в Minecraft с Sodium, Iris и EMF ещё требуется. Автоматические тесты подтверждают состав JAR, но не реальное отображение смещённой модели и уголков в клиенте.
- Добавление снежных слоёв в тот же блок гирлянды остаётся следующей отдельной задачей; в версии 2.0.30 оно не реализовано.

## Версия 2.0.29 — модели гирлянды на полублоках и ручное переключение

- `polyblockinair.bbmodel` автоматически используется как геометрия гирлянды, опирающейся на одиночный верхний или нижний полублок. Её базовая текстура и LabPBR побайтно совпадают с основной моделью и повторно используют те же PNG.
- В паре гирлянд на одном уровне, если одна опирается на полублок, эта сторона по умолчанию использует `polyblockinair`, а соседняя сторона на обычной опоре или в воздухе — `stypenka` с наклоном в сторону полублока. Для `stypenka` выбирается соответствующее зеркальное направление.
- ПКМ пустой рукой на полублочной опоре переключает `polyblockinair` и зеркальную `stypenka`. На остальных опорах цикл позволяет выбрать основную модель, модель для воздуха, `stypenka` и её зеркало, `stypenka2` и её зеркало, `polyblockinair`, затем вернуться к автоматическому выбору.
- GitHub Actions production run `47401159293` завершился успешно: генерация ресурсов, Preflight, компиляция Java, проверка упакованного JAR и smoke-test выделенного сервера пройдены. JAR 2.0.28 перемещён в `archive/`, JAR 2.0.29 опубликован в корне коммитом `741e5d2668be360a58e127634e795c1f361bcf0f`.
- Клиентская проверка в Minecraft с Sodium, Iris и EMF ещё не выполнена; автоматические тесты не подтверждают визуальную корректность моделей в игре.

## Учёт JAR

- Предыдущая production-сборка: `archive/christmas-collection-2.0.29.jar`; размер 1 782 004 байта; Git blob SHA `28dfb77f3c5dd16ae8b0e434cacdff95220c049f`.

## Текущая production-сборка 2.0.32

- Файл: `christmas-collection-2.0.32.jar`; размер 1 788 992 байта.
- Git blob SHA: `6d3c455e1e5d77855d15244df4a7091b2f2f409b`.
- SHA-256: `ed9cb4baa82068264e1b575f6aa16c7b74ec70bb261270ccbd2802c819bc6c30`.

## Предыдущая production-сборка 2.0.30

- Файл: `christmas-collection-2.0.30.jar`; размер 1 788 102 байта.
- Git blob SHA: `2b40b4dea7a5d0bfdbd7d68d08c93f89084bcb10`.
- SHA-256: `4cd7850e1fb023ddec9e2b571fea35c0df1b4309b44572a2fc6608511524dc12`.

## Сводка регистрации

| Тип | Количество | Статус игрового тестирования |
|---|---:|---|
| Копии блоков | **91** | 51 блок проверен в игре без выявленных замечаний (17 шалкербоксов, 9 видов листвы, 10 дверей, 3 сундука и 12 цветов); остальные 40 ожидают первичной проверки |
| Отдельные копии предметов из `ModItems` | **33** | Ожидают проверки; какао-бобы используют общий предмет рождественского блока какао |
| Отдельный собственный блок модели `christmas_garland` | **1** | Ожидает клиентской проверки; не входит в число 91 копии ванильных блоков |
| Block-item для копий блоков | Создаётся автоматически, когда у исходного ванильного блока есть предмет | Проверяется вместе с соответствующим блоком |

Итого: 91 зарегистрированная копия ванильного блока, один отдельный собственный блок гирлянды, 33 самостоятельные копии предметов и один общий предмет `christmas_cocoa_beans`, который одновременно является block-item блока `christmas_cocoa`. Общий предмет учитывается один раз; остальные block-item, создаваемые вместе с блоками, отдельно к числу предметов не прибавляются.

## Полировка локализации и перекрашивания — версия 2.0.11

- Все 17 копий bundle получили название рождественских носков; в том числе отдельно локализованы все цветовые варианты.
- Названия лодок приведены к единому шаблону «[порода древесины] лодка с рождественским сундуком». Бамбуковый вариант называется «Бамбуковый плот с рождественским сундуком».
- Дополнительные названия: цветочный горшок — «Рождественская кружка», железные прутья — «Рождественская гирлянда», вагонетка — «Вагонетка с рождественским сундуком», блок слизи — «Блок рождественской слизи», большой папоротник — «Рождественская ёлочка», пион — «Снеговик», сгустки магмы и слизи получили названия «Сгусток рождественской магмы» и «Сгусток рождественской слизи», яйцо — «Яйцо призыва рождественского слизня».
- Добавлен `TransmuteRecipeMixin` для ванильных рецептов `minecraft:crafting_transmute`: окрашивание рождественского подарка-шалкера или носка сохраняет предмет в рождественском namespace и меняет только цветовой вариант. Содержимое и компоненты ItemStack переносятся.
- Пары носков для перекрашивания хранятся отдельно от общего реестра трансмутации 1:1, чтобы не создавать конкурирующие рецепты обычного обмена.
- Английские и русские названия проверяются генератором и preflight для всех зарегистрированных копий.

## 1. Все добавленные блоки

В каждой строке указан исходный ванильный ID и ID копии мода. Отметка означает, что соответствующий объект уже проверен в игровом клиенте, а не только прошёл сборку.

### Отдельная собственная модель — настенная гирлянда

- [ ] `christmas_leaves:christmas_garland` — отдельный блок, не копия ванильного блока. Ставится в обычные позиции размещения без опорного блока; остаётся вертикальным при клике по любой из шести граней и поворачивается по горизонтальному направлению взгляда игрока так, чтобы тонкая кромка была на дальней стороне ячейки. Блок излучает свет уровня 15. В модели 59 кубов: 35 кубов с именем `light` имеют `light_emission: 15`, оставшиеся 24 — `light_emission: 0`. Дополнительная LabPBR `_s`-карта задаёт эмиссию пяти общих UV-областей лампочек; обе PNG копируются из Blockbench без изменения байтов.
- [ ] Проверить все четыре горизонтальные ориентации, цепочки между заборами/блоками, размещение после клика по полу и потолку, LabPBR/Bloom в Complementary, освещение ближайших блоков, дроп и вид предмета в инвентаре. Угловой соединительный вариант добавлен в 2.0.18; условие обнаружения исправлено в 2.0.19, чтобы уголок работал и на листьях без sturdy-граней.
- [ ] В 2.0.26 добавлено зеркальное состояние уголка `outer_corner_reversed`; алгоритм проверяет соседнюю гирлянду с обеих сторон. Проверить обе стороны на схеме из трёх гирлянд на лестнице.
- [ ] Проверить `stypenka` на обеих сторонах нижней прямой ступеньки. В 2.0.26 пустая рука переключает три формы по циклу `обычная → stypenka → stypenka2 → обычная`. Для свободно размещённой диагональной пары ручной режим переключает обычную форму и `stypenka2`. Новых block/item ID нет; визуальная проверка в клиенте ещё не выполнена.

- [ ] Версия 2.0.26: при пустой опорной клетке применяется `assets-source/blockbench/garlandinair.bbmodel`; пара со смещением на один блок по горизонтали и вертикали автоматически использует `assets-source/blockbench/stypenka2.bbmodel` на обоих сегментах. Созданы зеркальные модели для противоположной стороны и верхнего/нижнего участника пары. Разрушение создаёт преимущественно частицы провода и несколько частиц лампочек; спрайты вырезаются из исходной текстуры. PR #24 и production CI `47383457583` прошли. Проверить в клиенте все 4 горизонтальных направления, обе стороны пары, установку/разрушение, переключение режимов, частицы и отсутствие влияния на соседние блоки.
- [ ] В версии 2.0.27 исправлен resource location для двух particle sprites: в particle JSON указывается ID без префикса `particle/`, поскольку эта папка добавляется движком автоматически. Для диагональной пары удалено вертикальное отражение `stypenka2`: верхний и нижний сегменты используют одну из двух горизонтальных ориентаций. Угловой `multipart` теперь выбирается и при пустой общей опорной клетке, поэтому свободно висящие сегменты тоже соединяются. CI проверяет пути спрайтов, две модели пары и corner-state; визуальная проверка пользователем ожидается.
- [x] Версия 2.0.28: оба сегмента диагональной пары вычисляют общий наклон и выбирают одинаковую горизонтальную ориентацию `stypenka2`; вертикального отражения нет. Вместо `EndRodParticle` используется `GarlandParticle` на базе `SingleQuadParticle`: размер `quadSize / 2`, гравитация 1.0, стандартный короткий срок жизни, трение и столкновения с блоками по обычной физике частиц ландшафта. Полные исходные wire/bulb спрайты оставлены. PR #26 и production CI `47392001971` прошли генерацию, Preflight, компиляцию, JAR validation и dedicated-server smoke-test. Проверка внешнего вида в клиенте Sodium/Iris/EMF всё ещё ожидается.

### Листва

- [x] `minecraft:oak_leaves` → `christmas_leaves:christmas_oak_leaves` — проверены внешний вид, добыча, горение и распад листвы
- [x] `minecraft:spruce_leaves` → `christmas_leaves:christmas_spruce_leaves` — проверены внешний вид, добыча, горение и распад листвы
- [x] `minecraft:birch_leaves` → `christmas_leaves:christmas_birch_leaves` — проверены внешний вид, добыча, горение и распад листвы
- [x] `minecraft:jungle_leaves` → `christmas_leaves:christmas_jungle_leaves` — проверены внешний вид, добыча, горение и распад листвы
- [x] `minecraft:acacia_leaves` → `christmas_leaves:christmas_acacia_leaves` — проверены внешний вид, добыча, горение и распад листвы
- [x] `minecraft:dark_oak_leaves` → `christmas_leaves:christmas_dark_oak_leaves` — проверены внешний вид, добыча, горение и распад листвы
- [x] `minecraft:mangrove_leaves` → `christmas_leaves:christmas_mangrove_leaves` — проверены внешний вид, добыча, горение и распад листвы
- [x] `minecraft:cherry_leaves` → `christmas_leaves:christmas_cherry_leaves` — проверены внешний вид, добыча, горение и распад листвы
- [x] `minecraft:pale_oak_leaves` → `christmas_leaves:christmas_pale_oak_leaves` — проверены внешний вид, добыча, горение и распад листвы

Пользователь подтвердил базовую проверку всех девяти вариантов: внешний вид соответствует ожидаемому, ножницы дают сам блок, обычное разрушение — дроп, горение и распад работают как у ванильной листвы. Отдельная проверка нового дропа рождественских саженцев после установки версии 2.0.2 остаётся ожидающей.

### Саженцы

- [ ] `minecraft:oak_sapling` → `christmas_leaves:christmas_oak_sapling`
- [ ] `minecraft:spruce_sapling` → `christmas_leaves:christmas_spruce_sapling`
- [ ] `minecraft:birch_sapling` → `christmas_leaves:christmas_birch_sapling`
- [ ] `minecraft:jungle_sapling` → `christmas_leaves:christmas_jungle_sapling`
- [ ] `minecraft:acacia_sapling` → `christmas_leaves:christmas_acacia_sapling`
- [ ] `minecraft:dark_oak_sapling` → `christmas_leaves:christmas_dark_oak_sapling`
- [ ] `minecraft:cherry_sapling` → `christmas_leaves:christmas_cherry_sapling`
- [ ] `minecraft:pale_oak_sapling` → `christmas_leaves:christmas_pale_oak_sapling`

Названия в русском интерфейсе для версии 2.0.6:

- `christmas_oak_sapling` — Саженец рождественского дуба
- `christmas_spruce_sapling` — Саженец рождественской ели
- `christmas_birch_sapling` — Саженец рождественской берёзы
- `christmas_jungle_sapling` — Саженец рождественского тропического дерева
- `christmas_acacia_sapling` — Саженец рождественской акации
- `christmas_dark_oak_sapling` — Саженец рождественского тёмного дуба
- `christmas_cherry_sapling` — Саженец рождественской вишни
- `christmas_pale_oak_sapling` — Саженец рождественского бледного дуба

### Проверка роста деревьев из рождественских саженцев

- [x] Все восемь копий саженцев используют соответствующие ванильные `TreeGrower` и выбирают стандартные генераторы деревьев.
- [x] При передаче `FoliageSetter` генератору кроны обёртка заменяет только размещаемые блоки из тега листвы на соответствующий рождественский блок; проверка свободных позиций и запись блоков делегируются исходному setter.
- [x] Пользователь подтвердил в игре, что рождественские саженцы корректно растут, а выращенные деревья получают рождественскую листву (версия JAR 2.0.4).
- [ ] Отдельно пройти полный матричный тест всех восьми видов, схем 2×2 для тёмного и бледного дуба, соответствия типа листвы каждому саженцу и неизменности ванильных саженцев.

### Двери

- [x] `minecraft:oak_door` → `christmas_leaves:christmas_oak_door`
- [x] `minecraft:spruce_door` → `christmas_leaves:christmas_spruce_door`
- [x] `minecraft:birch_door` → `christmas_leaves:christmas_birch_door`
- [x] `minecraft:jungle_door` → `christmas_leaves:christmas_jungle_door`
- [x] `minecraft:acacia_door` → `christmas_leaves:christmas_acacia_door`
- [x] `minecraft:dark_oak_door` → `christmas_leaves:christmas_dark_oak_door`
- [x] `minecraft:mangrove_door` → `christmas_leaves:christmas_mangrove_door`
- [x] `minecraft:cherry_door` → `christmas_leaves:christmas_cherry_door`
- [x] `minecraft:bamboo_door` → `christmas_leaves:christmas_bamboo_door`
- [x] `minecraft:iron_door` → `christmas_leaves:christmas_iron_door`

Пользователь проверил все 10 дверей в игре и подтвердил, что они работают; единственный выявленный недостаток — их названия.

Названия в русском интерфейсе для версии 2.0.6:

- `christmas_oak_door` — Рождественская дубовая дверь
- `christmas_spruce_door` — Рождественская еловая дверь
- `christmas_birch_door` — Рождественская берёзовая дверь
- `christmas_jungle_door` — Рождественская дверь из тропического дерева
- `christmas_acacia_door` — Рождественская акациевая дверь
- `christmas_dark_oak_door` — Рождественская дверь из тёмного дуба
- `christmas_mangrove_door` — Рождественская мангровая дверь
- `christmas_cherry_door` — Рождественская вишнёвая дверь
- `christmas_bamboo_door` — Рождественская бамбуковая дверь
- `christmas_iron_door` — Рождественская железная дверь

### Сундуки

- [x] `minecraft:chest` → `christmas_leaves:christmas_chest` — пользователь подтвердил правильную скорость добычи топором в JAR 2.0.7; ранее проверены объединение в двойной сундук, сохранение содержимого и дроп
- [x] `minecraft:trapped_chest` → `christmas_leaves:christmas_trapped_chest` — пользователь подтвердил правильную скорость добычи топором в JAR 2.0.7; ранее проверено объединение в двойной сундук
- [x] `minecraft:ender_chest` → `christmas_leaves:christmas_ender_chest` — пользователь подтвердил правильную скорость добычи киркой и работу анимации крышки в JAR 2.0.7; ранее проверены сохранение содержимого и дроп

Все три сундука прошли повторную проверку в клиенте после исправлений 2.0.7.

### Шалкербоксы

- [x] `minecraft:shulker_box` → `christmas_leaves:christmas_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:white_shulker_box` → `christmas_leaves:christmas_white_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:orange_shulker_box` → `christmas_leaves:christmas_orange_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:magenta_shulker_box` → `christmas_leaves:christmas_magenta_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:light_blue_shulker_box` → `christmas_leaves:christmas_light_blue_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:yellow_shulker_box` → `christmas_leaves:christmas_yellow_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:lime_shulker_box` → `christmas_leaves:christmas_lime_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:pink_shulker_box` → `christmas_leaves:christmas_pink_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:gray_shulker_box` → `christmas_leaves:christmas_gray_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:light_gray_shulker_box` → `christmas_leaves:christmas_light_gray_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:cyan_shulker_box` → `christmas_leaves:christmas_cyan_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:purple_shulker_box` → `christmas_leaves:christmas_purple_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:blue_shulker_box` → `christmas_leaves:christmas_blue_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:brown_shulker_box` → `christmas_leaves:christmas_brown_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:green_shulker_box` → `christmas_leaves:christmas_green_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:red_shulker_box` → `christmas_leaves:christmas_red_shulker_box` — проверен пользователем в игре (внешний вид и текстура)
- [x] `minecraft:black_shulker_box` → `christmas_leaves:christmas_black_shulker_box` — проверен пользователем в игре (внешний вид и текстура)

### Цветы

Пользователь подтвердил, что все 12 цветочных копий корректно выглядят и работают в игре; единственное замечание касалось получения предметов: ванильные цветы уходят в рецепты красителей. В версии 2.0.8 добавлены отдельные shapeless-рецепты: **один снежок + соответствующий ванильный цветок = одна рождественская копия**. Положение ингредиентов не важно. Эти рецепты отличаются от ванильного крафта красителей дополнительным снежком. CI успешно проверил наличие всех 12 рецептов, их ингредиенты и результат, а также русские переводы внутри production JAR 2.0.8. Пользователь подтвердил в клиенте, что крафт тоже работает. Все 12 цветочных копий теперь считаются полностью проверенными.

Русские названия сверены с локализацией Minecraft 26.3:

- `christmas_allium` — Рождественский лук-батун
- `christmas_azure_bluet` — Рождественская хаустония серая
- `christmas_blue_orchid` — Рождественская синяя орхидея
- `christmas_cornflower` — Рождественский синий василёк
- `christmas_dandelion` — Рождественский одуванчик
- `christmas_lily_of_the_valley` — Рождественский ландыш
- `christmas_oxeye_daisy` — Рождественская ромашка
- `christmas_poppy` — Рождественский мак
- `christmas_orange_tulip` — Рождественский оранжевый тюльпан
- `christmas_pink_tulip` — Рождественский розовый тюльпан
- `christmas_red_tulip` — Рождественский красный тюльпан
- `christmas_white_tulip` — Рождественский белый тюльпан

- [x] `minecraft:allium` → `christmas_leaves:christmas_allium`
- [x] `minecraft:azure_bluet` → `christmas_leaves:christmas_azure_bluet`
- [x] `minecraft:blue_orchid` → `christmas_leaves:christmas_blue_orchid`
- [x] `minecraft:cornflower` → `christmas_leaves:christmas_cornflower`
- [x] `minecraft:dandelion` → `christmas_leaves:christmas_dandelion`
- [x] `minecraft:lily_of_the_valley` → `christmas_leaves:christmas_lily_of_the_valley`
- [x] `minecraft:oxeye_daisy` → `christmas_leaves:christmas_oxeye_daisy`
- [x] `minecraft:poppy` → `christmas_leaves:christmas_poppy`
- [x] `minecraft:orange_tulip` → `christmas_leaves:christmas_orange_tulip`
- [x] `minecraft:pink_tulip` → `christmas_leaves:christmas_pink_tulip`
- [x] `minecraft:red_tulip` → `christmas_leaves:christmas_red_tulip`
- [x] `minecraft:white_tulip` → `christmas_leaves:christmas_white_tulip`

### Прочие блоки

- [ ] `minecraft:dirt` → `christmas_leaves:christmas_dirt`
- [ ] `minecraft:coarse_dirt` → `christmas_leaves:christmas_coarse_dirt`
- [ ] `minecraft:rooted_dirt` → `christmas_leaves:christmas_rooted_dirt`
- [ ] `minecraft:mycelium` → `christmas_leaves:christmas_mycelium`
- [ ] `minecraft:podzol` → `christmas_leaves:christmas_podzol`
- [ ] `minecraft:dirt_path` → `christmas_leaves:christmas_dirt_path`
- [ ] `minecraft:grass_block` → `christmas_leaves:christmas_grass_block`
- [ ] `minecraft:fern` → `christmas_leaves:christmas_fern`
- [ ] `minecraft:short_grass` → `christmas_leaves:christmas_short_grass`
- [ ] `minecraft:tall_grass` → `christmas_leaves:christmas_tall_grass`
- [ ] `minecraft:large_fern` → `christmas_leaves:christmas_large_fern`
- [ ] `minecraft:bush` → `christmas_leaves:christmas_bush`
- [ ] `minecraft:vine` → `christmas_leaves:christmas_vine`
- [ ] `minecraft:lily_pad` → `christmas_leaves:christmas_lily_pad`
- [ ] `minecraft:sugar_cane` → `christmas_leaves:christmas_sugar_cane`
- [ ] `minecraft:cocoa` → `christmas_leaves:christmas_cocoa`
- [ ] `minecraft:leaf_litter` → `christmas_leaves:christmas_leaf_litter`
- [ ] `minecraft:pink_petals` → `christmas_leaves:christmas_pink_petals`
- [ ] `minecraft:wildflowers` → `christmas_leaves:christmas_wildflowers`
- [ ] `minecraft:flower_pot` → `christmas_leaves:christmas_flower_pot`
- [ ] `minecraft:potted_spruce_sapling` → `christmas_leaves:christmas_potted_spruce_sapling`
- [ ] `minecraft:bookshelf` → `christmas_leaves:christmas_bookshelf`
- [ ] `minecraft:iron_bars` → `christmas_leaves:christmas_iron_bars`
- [ ] `minecraft:beacon` → `christmas_leaves:christmas_beacon`
- [ ] `minecraft:lectern` → `christmas_leaves:christmas_lectern`
- [ ] `minecraft:lever` → `christmas_leaves:christmas_lever`
- [ ] `minecraft:sticky_piston` → `christmas_leaves:christmas_sticky_piston`
- [ ] `minecraft:slime_block` → `christmas_leaves:christmas_slime_block`
- [ ] `minecraft:peony` → `christmas_leaves:christmas_peony`
- [ ] `minecraft:lilac` → `christmas_leaves:christmas_lilac`
- [ ] `minecraft:rose_bush` → `christmas_leaves:christmas_rose_bush`
- [ ] `minecraft:sunflower` → `christmas_leaves:christmas_sunflower`

## 2. Все отдельные добавленные предметы

В `ModItems` остаются 34 исходных ID: 33 предмета регистрируются отдельно, а `cocoa_beans` использует тот же единственный `christmas_cocoa_beans` BlockItem, что и рождественский блок какао. Поэтому в игре это один предмет, а не две копии.

### Bundles (17)

- [ ] В рабочей ветке исправлена инициализация `minecraft:bundle_contents`: все 17 рождественских носков получают `BundleContents.EMPTY` и размер стака 1. Проверить добавление/извлечение предметов и сохранение содержимого после перезахода.

- [ ] `minecraft:bundle` → `christmas_leaves:christmas_bundle`
- [ ] `minecraft:white_bundle` → `christmas_leaves:christmas_white_bundle`
- [ ] `minecraft:orange_bundle` → `christmas_leaves:christmas_orange_bundle`
- [ ] `minecraft:magenta_bundle` → `christmas_leaves:christmas_magenta_bundle`
- [ ] `minecraft:light_blue_bundle` → `christmas_leaves:christmas_light_blue_bundle`
- [ ] `minecraft:yellow_bundle` → `christmas_leaves:christmas_yellow_bundle`
- [ ] `minecraft:lime_bundle` → `christmas_leaves:christmas_lime_bundle`
- [ ] `minecraft:pink_bundle` → `christmas_leaves:christmas_pink_bundle`
- [ ] `minecraft:gray_bundle` → `christmas_leaves:christmas_gray_bundle`
- [ ] `minecraft:light_gray_bundle` → `christmas_leaves:christmas_light_gray_bundle`
- [ ] `minecraft:cyan_bundle` → `christmas_leaves:christmas_cyan_bundle`
- [ ] `minecraft:purple_bundle` → `christmas_leaves:christmas_purple_bundle`
- [ ] `minecraft:blue_bundle` → `christmas_leaves:christmas_blue_bundle`
- [ ] `minecraft:brown_bundle` → `christmas_leaves:christmas_brown_bundle`
- [ ] `minecraft:green_bundle` → `christmas_leaves:christmas_green_bundle`
- [ ] `minecraft:red_bundle` → `christmas_leaves:christmas_red_bundle`
- [ ] `minecraft:black_bundle` → `christmas_leaves:christmas_black_bundle`

### Chest boats and raft (10)

- [ ] `minecraft:oak_chest_boat` → `christmas_leaves:christmas_oak_chest_boat`
- [ ] `minecraft:spruce_chest_boat` → `christmas_leaves:christmas_spruce_chest_boat`
- [ ] `minecraft:birch_chest_boat` → `christmas_leaves:christmas_birch_chest_boat`
- [ ] `minecraft:jungle_chest_boat` → `christmas_leaves:christmas_jungle_chest_boat`
- [ ] `minecraft:acacia_chest_boat` → `christmas_leaves:christmas_acacia_chest_boat`
- [ ] `minecraft:dark_oak_chest_boat` → `christmas_leaves:christmas_dark_oak_chest_boat`
- [ ] `minecraft:mangrove_chest_boat` → `christmas_leaves:christmas_mangrove_chest_boat`
- [ ] `minecraft:cherry_chest_boat` → `christmas_leaves:christmas_cherry_chest_boat`
- [ ] `minecraft:pale_oak_chest_boat` → `christmas_leaves:christmas_pale_oak_chest_boat`
- [ ] `minecraft:bamboo_chest_raft` → `christmas_leaves:christmas_bamboo_chest_raft`

### Other standalone items (7)

- [ ] `minecraft:elytra` → `christmas_leaves:christmas_elytra`
- [ ] `minecraft:chest_minecart` → `christmas_leaves:christmas_chest_minecart`
- [ ] `minecraft:cocoa_beans` → `christmas_leaves:christmas_cocoa_beans`
  Это единственный предмет какао: он же размещает блок `christmas_leaves:christmas_cocoa` и выпадает из его растения. Отдельного предмета `christmas_cocoa` нет.
- [ ] `minecraft:cookie` → `christmas_leaves:christmas_cookie` — в 2.0.25 добавлены ванильные компоненты еды (2 голода, 0.1 насыщения).
- [ ] `minecraft:magma_cream` → `christmas_leaves:christmas_magma_cream`
- [ ] `minecraft:slime_ball` → `christmas_leaves:christmas_slime_ball`
- [ ] `minecraft:slime_spawn_egg` → `christmas_leaves:christmas_slime_spawn_egg`

- [ ] Рецепт блока рождественской слизи из 9 рождественских сгустков слизи (3×3) добавлен в генератор; проверить крафт в игре.

## 3. Дополнительные реализации и ресурсы

### Реализации, включённые в выпуск 2.0.25

- **Рождественская кружка и цветы в кружках.** Пустая `christmas_flower_pot` выбирает один из восьми дизайнов случайно на сервере. Специальный `ChristmasMugItem` пропускает пакет установки, но не выполняет предсказанное размещение на клиенте: сервер ставит кружку с настоящим случайным вариантом, после чего клиент получает подтверждённое состояние. Ручка направлена вправо относительно игрока. Кружка принимает 12 рождественских и 12 соответствующих обычных ванильных цветов; после посадки дизайн/направление сохраняются, извлечение возвращает тот же цветок. Пустая и заполненная кружки используют маленькую форму `Block.column(6.0, 0.0, 6.0)`, как ванильный горшок. Кружки не наследуются от `FlowerPotBlock`, поэтому не влияют на глобальную таблицу ванильных горшков; рождественские цветы имеют отдельные стандартные potted-блоки. Пользователь проверил в игре случайность дизайнов (включая повторную установку на те же координаты), отсутствие вспышки текстуры, посадку обычных/рождественских цветов и форму контура выделения — всё работает. **Остаётся отдельно улучшить русские и английские названия заполненных кружек и обычных горшков с рождественскими цветами.**
- **Липкий поршень.** Для `christmas_sticky_piston` создаётся отдельный служебный `PistonHeadBlock`; `PistonBaseBlockMixin` подменяет `Blocks.PISTON_HEAD` только внутри вызова рождественской базы. Модель использует ванильную геометрию и текстуру `piston_top_sticky.png` из исходного пака без изменения байтов. Пользователь проверил поршень в клиенте и сообщил, что он работает; отдельный регрессионный тест обычного ванильного поршня ещё не описан.
- **Декоратор лиан.** Mixin для `TreeDecorator.Context.setBlock` принимает стёртый тип аргумента `Object` от `BiConsumer.accept(Object, Object)` и заменяет только аргументы, являющиеся `BlockState`. CI #233 (run ID `47255010063`) прошёл полный серверный smoke-test после этого исправления.


### Листва и выпадение саженцев

- Для восьми видов листвы дроп саженца перенаправлен на соответствующий предмет `christmas_leaves:christmas_*_sapling`; ванильные шансы, Fortune и остальные условия loot table сохранены.
- Мангровая листва не получает саженец: в ванильной таблице Minecraft 26.3 для неё саженец не предусмотрен, остаётся ванильное выпадение палок.
- [ ] В игре проверить, что восемь видов листвы действительно выбрасывают соответствующие рождественские саженцы.
- [ ] Кувшинка: исходные модели используют ванильную текстуру `block/packed_ice` без namespace; в 2.0.25 генератор должен явно указывать `minecraft:block/packed_ice`, чтобы перенесённая модель не искала отсутствующую текстуру внутри `christmas_leaves`. Проверить внешний вид и уточнить, какие именно эффекты ходьбы ожидаются: ванильный `LilyPadBlock` не имеет отдельного эффекта шагов.
- Выращивание деревьев из рождественских саженцев подключено отдельно от ванильной генерации деревьев в биомах; пользователь подтвердил, что рост работает и крона получает рождественскую листву на JAR 2.0.4. Генерация рождественских деревьев непосредственно при создании мира остаётся отдельной задачей.
- [ ] В рабочей ветке добавлена замена декораторных `minecraft:vine` на `christmas_vine` в области генерации рождественского саженца; проверить тропическое дерево. Ванильные лианы в обычном мире и у ванильных саженцев не должны меняться.

### Шалкербоксы

- [x] Все 17 цветовых вариантов ранее визуально проверены пользователем в Minecraft после встраивания оригинальных PNG из ZIP в сам мод.
- [ ] Shader-only баг остаётся открытым: некоторые поставленные шалкеры становятся полностью чёрными, а после установки следующего чёрным может стать другой. Сверены vanilla 26.3 `ModelPart.Polygon` и `ModelFeatureRenderer`, EMF `EMFModelPart.compile()` и Sodium 0.9.4-beta.2 `CubeMixin`: Sodium создаёт собственный `ModelCuboid` из аргументов конструктора, тогда как наш `CemFaceCube.compile()` отправляет собственные полигоны напрямую, обходя оптимизированную реализацию базового `Cube.compile()`. Схема UV/нормалей в ручном compile повторяет ванильный алгоритм; доказанной причины артефакта пока нет. Не менять UV/геометрию без установленной причины. Для изоляции нужен клиентский тест с точными версиями Sodium/Iris и названием шейдера.
- [x] Все 17 исходных текстур лежат в ресурсах мода и проверяются CI на точный набор и корректный PNG.
- [x] Для копий используется отдельный renderer; исходные ванильные шалкеры остаются на ванильном отображении.
- [ ] Отдельно проверить в клиенте локализованный заголовок контейнера «Рождественский подарок».
- [ ] Отдельно проверить сохранность содержимого, custom name, lock, loot и поведение при разрушении/подборе.

Список текстур: `shulker.png`, `shulker_white.png`, `shulker_orange.png`, `shulker_magenta.png`, `shulker_light_blue.png`, `shulker_yellow.png`, `shulker_lime.png`, `shulker_pink.png`, `shulker_gray.png`, `shulker_light_gray.png`, `shulker_cyan.png`, `shulker_purple.png`, `shulker_blue.png`, `shulker_brown.png`, `shulker_green.png`, `shulker_red.png`, `shulker_black.png`.

### Сундуки

Зарегистрированы копии `chest`, `trapped_chest`, `ender_chest`; добавлен `ChristmasChestRenderer`, специальные item definitions и семь текстур атласа:

- `normal.png`
- `normal_left.png`
- `normal_right.png`
- `trapped.png`
- `trapped_left.png`
- `trapped_right.png`
- `ender.png`

Пользователь подтвердил, что все три типа сундуков работают корректно в Minecraft. Основные визуальные и функциональные проверки, включая объединение обычного/сундука-ловушки в двойной, сохранение содержимого, дроп и трансмутацию, пройдены. Исторические проблемы с анимацией крышки эндер-сундука и скоростью добычи устранены в 2.0.7 и повторно проверены пользователем. На данный момент открытых замечаний по сундукам нет.

### Рождественская вагонетка с сундуком (рабочая ветка)

- В рабочей ветке предмет `christmas_chest_minecart` создаёт отдельную сущность `ChristmasChestMinecart`, а не ванильную `MinecartChest`. Сущность сохраняет ванильные 27 слотов, меню и взаимодействие, но выдаёт рождественский предмет при разрушении/подборе и использует рождественский сундук в качестве display block. Клиентский renderer переиспользует ванильную геометрию вагонетки и модель сундука с рождественским спрайтом атласа. Добавлены отдельные переводы для десяти лодочных entity types и вагонетки. CI #225 ранее успешно подтвердил компиляцию и загрузку на сервере до добавления части нового функционала; CI #234 повторно прошёл полную сборку и серверный smoke-test текущей ветки. Клиентская проверка установки, катания, сундука, дропа и сетевой синхронизации ещё не выполнена.

### Другие специальные текстурные группы

| Группа | Ресурсы в исходном ZIP | Что уже есть в моде | Что ещё нужно |
|---|---:|---|---|
| Chest boats | 9 текстур | 9 отдельных `ChestBoat` entity types и один `ChestRaft`; копии `BoatItem` указывают на них; восемь лодок и бамбуковый плот используют текстуры пака, Pale Oak — ванильную текстуру | Проверить установку, катание, сундук, дроп/подбор, сохранение и сетевую синхронизацию |
| Beacon beam | 1 текстура | `ChristmasBeaconRenderer` использует ванильную геометрию/анимацию и подменяет текстуру только для рождественского маяка; исходная PNG проверяется побайтно | Проверить луч в клиенте и с шейдерами |
| Worn elytra | 1 текстура | В 2.0.20 добавлены `equippable`, `glider`, equipment asset и исходная 64×32 текстура | Проверить надевание, полёт, текстуру крыльев, прочность и сломанное состояние |

### Дополнительные ресурсы, явно описанные в ZIP

- Blockstate-файлы: `bookshelf`, `cocoa`, `flower_pot`, `grass_block`, `lily_pad`, `peony`, `short_grass`, `spruce_leaves`.
- Item-definition-файлы: `bush`, `fern`, `grass_block`, `large_fern`, `short_grass`, `tall_grass`.
- Item-model-файлы: `grass`, `grass_block`, `iron_bars`, `peony`, `short_grass`, `shulker_box`, `spruce_leaves`, `template_shulker_box`.
- Для `cocoa` и `potted_spruce_sapling` генератор добавляет item-model aliases, поскольку их ванильные block/item формы используют общие предметы (`cocoa_beans` и `flower_pot`).

### Общие возможности мода

- [x] Отдельная creative tab Christmas Collection; иконка — рождественские еловые листья.
- [x] Shapeless-рецепт обмена 1:1 между ванильным предметом и его рождественской копией в обе стороны.
- [x] Трансмутация копирует компоненты ItemStack (имя, зачарования, повреждение, содержимое bundle и прочие компоненты).
- [x] Копии сохраняют внутренний namespace `christmas_leaves`, чтобы не менять существующие registry ID.
- [x] Ресурсы собираются из committed ZIP; текстуры не выбираются из внешних или случайных альтернативных источников.

### Исправление интерфейса маяка (рабочая ветка)

- Добавлен `BeaconMenuMixin`: `BeaconMenu.stillValid()` принимает рождественскую копию маяка с ванильным радиусом взаимодействия 4 блока. Обычная проверка ванильного маяка остаётся неизменной. Проверка загрузки mixin и наличия класса в JAR добавлена в Preflight; игровая проверка интерфейса ещё ожидается.

## 4. Порядок дальнейшего тестирования

Для каждого объекта снимаем отметку только после проверки в клиенте. Проверка CI сама по себе не считается игровым тестом.

1. Предмет в creative tab и поиск по названию.
2. Вид в инвентаре, в руке и в выброшенном состоянии.
3. Размещение блока, текстура со всех сторон, состояние блока и освещение.
4. Взаимодействие: открытие, анимация, GUI, изменение состояния.
5. Разрушение и подбор: правильный дроп, сохранение компонентов и содержимого.
6. Трансмутация в обе стороны и сохранение всех компонентов предмета.
7. Проверка, что оригинальный ванильный объект не изменился.

Порядок тестирования ведём по чекбоксам выше. После каждого подтверждённого теста обновляем эту запись отдельным коммитом и повышаем номер основного JAR на следующий patch.


## Версия 2.0.33 — две перпендикулярные гирлянды в одной клетке

- Повторная установка того же предмета на перпендикулярную горизонтальную сторону уже занятой клетки добавляет второе крепление в существующий блок `christmas_garland`.
- Составная геометрия берётся из `assets-source/blockbench/stikblockov.bbmodel`: 115 кубов, из них 59 без поворота и 56 с поворотом −90°. Обе встроенные текстуры сверяются побайтно с `oeoqf.bbmodel`; дополнительные block/item registry ID и отдельные текстуры не добавляются.
- Внутреннее `mode=9` зарезервировано для составной модели и не входит в ручной цикл. Режимы 0–8 и снежные слои сохранены.
- Коллизия составного состояния объединяет обе стороны. Клиентское отображение и повторное размещение требуют проверки в Minecraft 26.3 с Sodium, Iris и EMF.
- Модель перенесена из корня в `assets-source/blockbench/stikblockov.bbmodel`; генератор и Preflight проверяют модель, исходные текстуры и JAR.
- PR #35 объединён в `main` коммитом `f7be5206d7a013ff13614ddef87e81011cf4fd38`; PR CI run `47428963884` завершился успешно.
- Production workflow run `47429405490` завершился успешно: генерация ресурсов, Preflight, Java build, JAR validation и dedicated-server/datapack smoke test прошли; JAR скопирован в корень репозитория и загружен как artifact `christmas-collection-2.0.33`.
- Production JAR: `christmas-collection-2.0.33.jar`, 1,794,847 bytes; Git blob SHA-1 `3852bcce65f9a2dbbbd7cfe536ae86ddaf2ac8ab`; SHA-256 `bcbdb18b1b2552b87af67e44b80aaa8df3eaf24a92fa14dbc47a0c8402e4759c`.
- Проверка в клиенте Minecraft 26.3 с Sodium, Iris и EMF (визуальный рендер и реальное повторное размещение) ещё не выполнена.

## Версия 2.0.34 — уголки для всех вариантов и непрерывных поворотов

- Уголок теперь генерируется отдельным multipart-слоем независимо от основной модели. Автоматические `stypenka` и `stypenka2`, ручные режимы 5–8 и составной режим 9 получают тот же внешний соединитель; для автоматической установки сохраняются смещения уголка на 8/13 пикселей у соответствующих опор.
- Проверка внешнего соединения теперь распознаёт оба направления составной гирлянды `mode=9`, а не только её основное `facing`. Это позволяет следующему сегменту корректно определить предыдущую перпендикулярную ветку.
- После установки и удаления пересчитываются гирлянды вокруг каждого опорного блока текущего состояния. Для составной гирлянды обновляются оба опорных блока; соседние углы и диагональные пары не остаются со старым blockstate.
- Исходные Blockbench-модели, текстуры, registry ID, ручной цикл 0–8, составной режим 9 и снежные слои не менялись.
- Новая production-версия: `christmas-collection-2.0.34.jar`. CI и клиентская проверка будут записаны после фактического запуска.

## Версия 2.0.35 — один уголок на физический стык по концам моделей

- Проверка угла больше не сравнивает только позиции опор или общие габариты моделей. Она определяет, какой конец каждой модели обращён к общему углу, и сравнивает диапазоны Y именно этих концов.
- Для исходных моделей зафиксированы endpoint-профили: `stypenka` start 2..16 px / end 0.25..8 px; `stypenka2` start 1.5..16 px / end −7.25..0.25 px; базовая и воздушная гирлянды start 4.25..16 px / end 4..16 px.
- Один физический стык получает ровно один уголок. При равной высоте конца выбирается один канонический владелец; при вертикальном смещении проверяется верхний сосед, а нижняя модель владеет соединением только если конец верхней модели доходит до её точки соединения.
- Положение уголка выбирается отдельно для каждого конца: 0, 8, 13 или 15.75 px. Добавлены normal/reversed модели уголка со смещением 15.75 px для нижнего конца `stypenka2`.
- Для примера `stypenka` north на `(-1387,63,1066)` и `stypenka2` west на `(-1388,64,1067)`: первый конец находится на Y=64; второй занимает Y=63.546875..64.015625. Поэтому один уголок размещается на верхнем конце нижней `stypenka`; верхняя `stypenka2` второй уголок не рисует.
- Исходные текстуры и основные модели не меняются. Версия сборки: `christmas-collection-2.0.35.jar`.
- Клиентский рендер в Minecraft 26.3 с Sodium, Iris и EMF остаётся обязательной ручной проверкой после CI.

### Проверки и публикация версии 2.0.35

- PR #37 объединён в `main` коммитом `51297285dbf41b12baf6b9e4ab6c97b16a7016e6`; PR CI run `47443793487` завершился успешно.
- Production workflow run `47444386849` завершился успешно: генерация ресурсов, Preflight, Java build, packaged JAR validation и dedicated-server/datapack smoke test прошли; artifact загружен, JAR добавлен в корень репозитория.
- Artifact `christmas-collection-2.0.35` ID `15898058899`, ZIP 1,361,897 bytes; SHA-256 `b3716d327fbfa99018031d0c2b9d47f9462c5d2fe9fb0c701cc3a83e2d676fa9`.
- Production JAR: `christmas-collection-2.0.35.jar`, 1,799,387 bytes; Git blob SHA-1 `a68d9f2bb320505aa5091dae85701d745424765b`; SHA-256 `a61a354531dd059fdc9ce1f02b6679abbd96b894e29c8729f99bff580dd3a4dc`. Git blob SHA-1 рассчитан по скачанному artifact и совпал с опубликованным объектом JAR в `main`.
- Проверка в клиенте Minecraft 26.3 с Sodium, Iris и EMF (визуальный рендер и размещение уголков в мире) ещё не выполнена.


## Версия 2.0.36 — независимое вычисление профилей концов гирлянды

- Устранена зависимость проверки углов от ранее сохранённых производных свойств соседней гирлянды. Раньше `hasOuterCorner()` читал `DIAGONAL_PAIR`, `STAIR_SIDE` и другие вычисленные флаги непосредственно из blockstate соседа; при однопроходном обновлении соседей эти флаги могли быть устаревшими.
- Расчёт разделён на структурную часть и угловые overlay-свойства. Для соседнего конца структурная часть (`AIR_SUPPORT`, `SLAB_SUPPORT`, `TRAPDOOR_SUPPORT`, `DIAGONAL_PAIR`, `PAIR_*`, `STAIR_*`) пересчитывается по текущим `MODE`, `FACING` и блокам-опорам перед чтением его endpoint-диапазона.
- Правило одного уголка на физический стык и канонический владелец не меняются. Пересчёт не использует `OUTER_CORNER` другого блока и поэтому не зависит от того, какая гирлянда обновилась первой.
- В Preflight добавлены регрессионные проверки: запрет чтения endpoint-профиля непосредственно из закэшированного blockstate соседа и обязательный повторный расчёт blockstate установленной гирлянды в `setPlacedBy()` перед обновлением соседей.
- Исходные Blockbench-модели, текстуры, освещение, registry ID, ручные режимы 0–8, составной режим 9 и снежные слои не меняются.
- PR #38 слит в `main` коммитом `0491d0b8e851ff3fb36943520af2b14ba6743ff6`; PR CI run `47448926257` завершился успешно.
- Production workflow run `47449442504` завершился успешно: генерация ресурсов, Preflight, Java build, packaged JAR validation и dedicated-server/datapack smoke test прошли; JAR добавлен в корень репозитория.
- Artifact `christmas-collection-2.0.36` ID `15902460706`, ZIP 1,362,043 bytes; SHA-256 `9ef280626504314f30c5ec50a770c768793bc60905c3232100a462989bae6848`.
- Production JAR: `christmas-collection-2.0.36.jar`, 1,799,552 bytes; Git blob SHA-1 `399d7cf1cf9d5642b772a15263299e1266bda42e`; SHA-256 `12acc39b17d70acc0ee547a9680d8daead76d361b7a4a08a06eea815c62f80eb`. Git blob SHA-1 вычислен по скачанному artifact и совпал с опубликованным объектом JAR в `main`.
- Клиентский тест в Minecraft 26.3 с Sodium, Iris и EMF (визуальный рендер, порядок установки и повторное размещение) ещё не выполнен.


## Версия 2.0.37 — распространение пересчёта уголков по цепочке

- Пересчёт соседей больше не заканчивается на одном кольце вокруг только что установленной/изменённой гирлянды. Если у соседнего блока изменились производные свойства или автоматический вариант модели, в очередь добавляются все возможные зависимые гирлянды в его окрестности 3×3×3; пересчёт продолжается дальше по затронутому кластеру.
- Это учитывает случай, когда третья гирлянда меняет `DIAGONAL_PAIR` или `STAIR_SIDE` уже существующего сегмента. Его endpoint-профиль и высота конца могут измениться, поэтому необходимо повторно проверить не только его собственный угол, но и стык с гирляндой за ним.
- Для каждого изменившегося сегмента проверяется вся окрестность 3×3×3 (кроме самой позиции), а не только блоки вокруг его собственных опор. Это покрывает все обратные зависимости: `DIAGONAL_PAIR` проверяет диагонального соседа выше/ниже, `STAIR_SIDE` — соседнюю гирлянду по горизонтали, а `hasOuterCorner()` — диагональную позицию вокруг общего support. Очередь удаляет позицию из множества при извлечении, поэтому позднейшее изменение может поставить её повторно. Расчёт завершается, когда ни один из затронутых блоков больше не меняет blockstate.
- Сохранены пересчёт соседского endpoint из актуальных support/mode/facing в 2.0.36, повторный расчёт самого установленного блока в `setPlacedBy()`, точное сравнение профилей концов и канонический владелец одного уголка на физический стык. Ручное переключение модели через `useWithoutItem()` теперь также пересчитывает новый `MODE` и обновляет весь затронутый кластер.
- Исходные Blockbench-модели, текстуры, освещение, registry ID, ручные режимы 0–8, составной режим 9 и снежные слои не меняются.
- PR #39 слит в `main` коммитом `ceb9209acfb57341dd20ea006f93e2d230844701`; PR CI run `47453875008` завершился успешно.
- Production workflow run `47454179775` завершился успешно: генерация ресурсов, Preflight, Java build, packaged JAR validation и dedicated-server/datapack smoke test прошли; JAR добавлен в корень репозитория.
- Artifact `christmas-collection-2.0.37` ID `15903227892`, ZIP 1,362,404 bytes; SHA-256 `b52ee1608b7196bd61b06994f16593630f3e1d256b346c01c59052640c71d63d`.
- Production JAR: `christmas-collection-2.0.37.jar`, 1,799,930 bytes; Git blob SHA-1 `f2f3ed5a5d5e87f90a6e715f09237f94200f6079`; SHA-256 `dd01fcaa17f7b55930f5553887ade43a5c49f11256f8caecdc5059718c0cad69`. Git blob SHA-1 совпал с опубликованным объектом JAR в корне `main`.
- Клиентский тест в Minecraft 26.3 с Sodium, Iris и EMF (визуальный рендер, зеркальные ориентации, порядок установки, добавление третьей гирлянды и ручное переключение модели) ещё не выполнен.


## Версия 2.0.38 — уголки второго крепления двойной гирлянды

- Исправлен пропущенный уголок для стыка, который использует только второе крепление `mode=9`. Раньше `hasOuterCorner()` всегда вычислял опору через основное `FACING`, поэтому второе перпендикулярное крепление не проверяло собственную точку опоры.
- Для `mode=9` вычисляются отдельные флаги второго уголка через Java-алиасы `OUTER_CORNER_DUAL` и `OUTER_CORNER_DUAL_REVERSED` на основе уже существующих свойств `PAIR_UP` и `PAIR_REVERSED`. Они используют второе направление (`FACING.getClockWise()`), его собственную опору и правильную ориентацию start/end для обоих концов. Новые BooleanProperty не добавляются, поэтому число комбинаций blockstate не растёт.
- Генератор добавляет отдельные multipart-уголки для второго крепления по `pair_up`/`pair_reversed` только при `mode=9` и поворачивает их относительно основного направления на 90°. Основные уголки первого крепления остаются прежними. В остальных режимах pair-свойства сохраняют исходный смысл. Каждый физический стык по-прежнему имеет одного канонического владельца; существующая проверка высоты концов не ослабляется.
- Регрессионный случай: двойная гирлянда `(-1360, 63, 1082)`, `facing east`, `mode 9`; соседняя обычная гирлянда `(-1359, 63, 1081)`, `facing east`, `mode 0`. Вторая, направленная на юг, опора двойной гирлянды и западная опора обычной гирлянды совпадают в `(-1360, 63, 1081)`.
- Исходные Blockbench-модели, текстуры, LabPBR, свет, registry ID, составной режим 9 и остальные режимы не меняются.
- PR #40 слит в `main` коммитом `a66030644e2f18abbbb6028307a5e1513eeced61`; PR CI run `47456715334` завершился успешно.
- Production workflow run `47457068082` завершился успешно: генерация ресурсов, Preflight, Java build, packaged JAR validation и dedicated-server/datapack smoke test прошли; JAR добавлен в корень репозитория.
- Artifact `christmas-collection-2.0.38` ID `15904873699`, ZIP 1,362,578 bytes; SHA-256 `17352ba06c98f0ce04f6fd75bfa80e2ca68cf4f29c8c1fd3820dbe858c9e2d98`.
- Production JAR: `christmas-collection-2.0.38.jar`, 1,800,097 bytes; Git blob SHA-1 `db561981a3d1a4bbe09b0341af02d0bd643c1aef`; SHA-256 `ba65c714ea9f28450f19cbc6151f6c36c31977e4c5110346d2d009c64866e358`. Git blob SHA-1 вычислен по скачанному artifact и совпал с опубликованным объектом JAR в корне `main`.
- Клиентский тест в Minecraft 26.3 с Sodium, Iris и EMF (визуальный рендер вторичного уголка, порядок установки и повторное размещение) ещё не выполнен.


## Версия 2.0.39 — автоматическая и ручная модель 2vodnoi

- Добавлена модель из двух зеркальных `stypenka2`-нитей: обычная часть и часть, повёрнутая на 180° вокруг вертикальной оси. Источник перенесён из корня в `assets-source/blockbench/2vodnoi.bbmodel`; base и LabPBR используют текстуры `stypenka2` байт-в-байт.
- Автоматический вариант включается только при четырёх реальных диагональных соединениях: две перпендикулярные стороны основного `FACING` × соседи на один блок выше и ниже. Для каждой позиции проверяются совпадение опор X/Z, направление соседней гирлянды и симметричное пересечение фактических вертикальных профилей концов. Поэтому учитывается и вариант, когда верхний/нижний конец соседа ниже собственного endpoint `2vodnoi`. Обычные видимые уголки при этом сохраняют прежнее асимметричное правило выбора единственного канонического владельца. `stypenka` учитывается только подходящим концом; перевёрнутый `stypenka2` использует противоположный профиль.
- Автоматический режим хранится отдельно от ручного режима `2vodnoi`. Ручная модель доступна через ПКМ независимо от числа соседей и остаётся выбранной, пока пользователь сам не переключит её. После удаления любого из четырёх диагональных соединений автоматический вариант возвращается к обычному.
- Для `2vodnoi` endpoint profiles содержат оба конца двух зеркальных нитей: на каждом facing одна высокая и одна низкая ветвь. Верхние уголки используют обычную модель, нижние — отдельные `corner_offset_15_75` и зеркальную модель. Флаги верхних и нижних уголков независимы. Поиск соседей и уголков сравнивает каждый профиль отдельно, не склеивая их в один широкий диапазон.
- PR #41 слит squash-коммитом `16ab2729ae61c6aecd3c8075e4dee7a12d24c113` в `main`. PR CI run `47463875368` для commit `69ddcf16e6ff5389a62fa4e239ac029205c11aec` завершился успешно: генерация ресурсов, Preflight, Java build, packaged JAR validation и dedicated-server/datapack smoke test прошли.
- Production workflow run `47464200089` для merge commit завершился успешно. Прошли resource validation, Preflight, Java build, packaged JAR validation, dedicated-server smoke test, архивирование предыдущего JAR, загрузка artifact и запись новой версии JAR в корень `main`.
- Artifact `christmas-collection-2.0.39`, ID `15908199320`: ZIP 1,368,899 bytes; SHA-256 `938f2718574b5cccb841fb0ea9bfcc29b9580a94ba5ecf9867b6c94553f6cbe2`.
- Production JAR `christmas-collection-2.0.39.jar`: 1,806,565 bytes; Git blob SHA-1 `0391b5c38a749201f44f423c7d1537192f6f7205`; SHA-256 `eb3cdf24849e3cde470f77e3d3fd6f2f84c53aec53ce8658a78de7bd8d440398`. JAR из скачанного artifact извлечён и проверен; вычисленный Git blob SHA-1 точно совпал с объектом JAR в корне `main`. В packaged JAR присутствуют двухниточная модель и обе нижние offset-модели уголков; mode 10 и 11 ссылаются на все пять требуемых моделей.
- Реальный клиентский тест в Minecraft 26.3 с Sodium, Iris и EMF — отображение, автоматическое распознавание четырёх диагоналей, все четыре уголка и ручной цикл ПКМ — ещё не выполнен.


## Версия 2.0.40 — same-facing диагонали вокруг 2vodnoi

- Сохранён прежний способ распознавания диагоналей через общую X/Z опору и перпендикулярные `facing` (пример `stypenka NORTH` + `stypenka2 WEST`). Добавлен второй способ для диагоналей, расположенных относительно самой позиции целевой гирлянды: `neighborPos = pos.relative(side).above(verticalOffset)`, при совпадающем направлении `facing`. Для этого варианта не требуется общая X/Z опора, потому что четыре соседних блока находятся в той же Z-плоскости, что и центральный блок.
- Оба способа проверяют актуальные `mode`/`facing` и реальное пересечение вертикальных профилей концов. Авто-режим по-прежнему включается только при четырёх успешных соединениях (две стороны × Y−1/Y+1), а ручной `mode=11` сохраняется независимо от количества соседей.
- Новый способ используется и для видимых corner-profile флагов с прежним каноническим выбором владельца, поэтому на один физический стык остаётся один уголок. Старый общий-support алгоритм и его поведение не заменены.
- Регрессионный шаблон: центр `(-1392,64,1081)`, `facing north`; восток-низ `(-1391,63,1081)` mode 5/7; запад-низ `(-1393,63,1081)` mode 6/8; запад-верх `(-1393,65,1081)` mode 7; восток-верх `(-1391,65,1081)` mode 8. Preflight отдельно проверяет реальные endpoint overlaps для обоих вариантов нижних режимов.
- Blockbench-модель `2vodnoi`, её 130 элементов, UV, base/LabPBR, registry IDs, режимы 10/11 и ручной цикл ПКМ не изменялись.
- PR #42 слит squash-коммитом `0be2033c0c95346604cb0b896ebad000f842213c`. PR CI run `47468054430` завершился успешно: генерация ресурсов, endpoint regression Preflight, Java build, packaged JAR validation и dedicated-server/datapack smoke test прошли.
- Production workflow run `47468365866` завершился успешно. Пройдены resource validation, Preflight, Java build, packaged JAR validation, dedicated-server smoke test, архивирование `2.0.39`, публикация JAR `2.0.40` в корень `main` и загрузка artifact.
- Artifact `christmas-collection-2.0.40`, ID `15910855875`: ZIP 1,369,560 bytes; SHA-256 `f875cbce0901206a135d8b5643957b139334493fb3774e14adaa9fd2cfbe5295`.
- Production JAR `christmas-collection-2.0.40.jar`: 1,807,139 bytes; Git blob SHA-1 `2685677c5d61aeb5b73182b40ea32f5983184a68`; SHA-256 `6558fb0863d65315344e55bb960a6f4f6416be47b02174f1865a2867c99a93c0`. JAR из скачанного artifact извлечён; его Git blob SHA-1 точно совпал с опубликованным объектом JAR в корне `main`.
- Регрессионный шаблон Preflight включает четыре одинаково ориентированные диагонали вокруг `(-1392,64,1081)` и обе допустимые комбинации нижних `mode 5/7` + `mode 6/8`. Все интервалы концов пересекаются; отдельная численная проверка также подтвердила 4/4 для каждой комбинации.
- Клиентский тест в Minecraft 26.3 с Sodium, Iris и EMF — отображение `2vodnoi`, автоматическое включение на указанной схеме, корректные четыре уголка, исчезновение при удалении соседа и сохранение ручного выбора через ПКМ — ещё не выполнен.
- Рабочая ветка `fix/2vodnoi-same-facing-diagonal-topology-2.0.40` удалена после слияния; в списке остались `main` и две защищённые ветки шалкера.
- Сеанс 2026-12-05, Europe/Brussels: примерно `03:22–03:38` (около 16 минут). Изменения: Java matcher + Preflight + AGENTS/docs/README/Gradle/workflow; commit `882c1ac178298ce8862473a304e17dd3e4026998`, merge `0be2033c0c95346604cb0b896ebad000f842213c`, production JAR commit `0a0fe5bcc6a25bf61e4c7f7ca0b11d0c6679db27`.


## Версия 2.0.41 — 2vodnoiforstairs с одним верхним концом

- Исходная модель `2vodnoiforstairs.bbmodel` переносится в `assets-source/blockbench/2vodnoiforstairs.bbmodel`. Генератор создаёт две ориентации: normal (верхняя ветвь на counter-clockwise/start стороне) и reversed (верхняя ветвь на clockwise/end стороне). Модель содержит 103 элемента (66 normal + 37 зеркальных) и использует base/LabPBR stypenka2 byte-for-byte.
- Автоматические mode 12/13 выбираются, если найдены оба нижних диагональных соединения и верхнее соединение только на соответствующей высокой ветви. Полный `2vodnoi` mode 10 проверяется первым и имеет приоритет при четырёх соединениях. Ручные mode 14/15 выбираются ПКМ и не зависят от соседей.
- Corner overlays рассчитываются независимо для трёх соединений: один верхний полный corner и два нижних `corner_offset_15_75`. Для каждого стыка сохраняется один canonical owner.
- Preflight проверяет точные endpoint-профили обеих ориентаций, нижние соединения слева/справа, обе альтернативы верхнего соседа и отсутствие второго верхнего соединения, модели normal/reversed, три corner overlays и содержимое packaged JAR.
- PR CI run `47472300025` и production workflow run `47472764149` для версии 2.0.41 завершились успешно. Клиентский визуальный тест в Minecraft 26.3 с Sodium, Iris и EMF остаётся обязательным отдельно.


## Версия 2.0.42 — рождественская тема главного меню

- В мод встраиваются шесть кадров панорамы из `textures/gui/title/background/panorama_0..5.png`, Java Edition badge, фоновые/разделительные текстуры экранов и набор `textures/gui/sprites/widget/` из ChristmasPack 26.3 v3.3.
- Кнопки сохраняют обычное, наведённое и отключённое состояния, варианты locked/unlocked; копируются вкладки и ползунки настроек. Сопутствующие `.png.mcmeta` переносятся без изменений, чтобы Minecraft продолжал применять nine-slice масштабирование. HUD и социальные кнопки не копируются.
- Добавлен `tools/generate_menu_assets.py`; Preflight сравнивает каждый сгенерированный GUI-файл с ZIP-источником и повторяет проверку внутри packaged JAR.
- Используются штатные пути ресурсов Minecraft 26.3; Java-код и обработчики кнопок не меняются, поэтому действия кнопок остаются ванильными. Визуальный тест главного меню в клиенте предстоит выполнить отдельно.
- Исправление пути назначения генератора: commit `89a2ae8803a7913cedcf251777bce30b0989d850`; повторный PR CI run `47524548133` завершился успешно. Первый запуск `47524312625` поймал пропущенную директорию `assets/`; после исправления Preflight прошёл.
- PR #44 объединён squash-коммитом `bed7bba32682932d026a8375566959061be9de56`.
- Production workflow run `47524849220` завершился успешно: генерация ресурсов, Preflight, Java build, packaged JAR validation, dedicated-server smoke test, архивирование `2.0.41`, публикация JAR `2.0.42` и загрузка artifact прошли.
- Artifact `christmas-collection-2.0.42`, ID `15934807896`; production JAR `christmas-collection-2.0.42.jar`: 9,628,245 bytes; SHA-256 `04d1b7ad51557fa6df13badb38ad92d5f95ea8846b846ebcc819bb55f403167b`; Git blob SHA-1 `477fad176532c7f8be393b541ff08ff5641f310e`. Git blob SHA-1 скачанного JAR совпал с объектом файла в корне `main`.
- Рабочая ветка `feat/menu-theme-2.0.42` удалена; остались `main` и две защищённые ветки шалкера.
- Клиентский визуальный тест главного меню в Minecraft 26.3 ещё не выполнен: требуется проверить панораму, обычное/hover/disabled-состояния кнопок, вкладки и ползунки.

- Сеанс реализации 2026-12-05, Europe/Brussels: примерно `14:09–14:27` (около 18 минут). Изменения: GUI generator, workflow, Preflight, README/docs; основной commit `4990e8bc40cdfd79e4bf1886db50f7065ff43ba6`, исправление `89a2ae8803a7913cedcf251777bce30b0989d850`, PR merge `bed7bba32682932d026a8375566959061be9de56`.


## Версия 2.0.43 — полный HUD, новые картины и праздничные надписи

- В GUI-генератор включены все 47 HUD-текстур сердец и все 7 кнопок социальных взаимодействий из исходного пака. Они копируются байт-в-байт по штатным путям `assets/minecraft/textures/gui/sprites/**`; ванильный код HUD и обработчики социальных действий не меняются.
- Добавлены три самостоятельных варианта картин: `christmas_graham` (1×2 блока), `christmas_skeleton` (4×3) и `christmas_wither` (2×2). Текстуры хранятся в пространстве имён мода, записи находятся в `data/christmas_leaves/painting_variant/`, а их идентификаторы добавляются к `minecraft:painting_variant/placeable` с `replace: false`. Используется обычный предмет Painting; отдельный предмет или registry item не добавляется, ванильные варианты сохраняются.
- 54 праздничные строки копируются в `assets/christmas_leaves/texts/splashes.txt`. Клиентский `SplashManagerMixin` дописывает их к уже загруженному списку в `apply`, не заменяя ванильные заставки.
- Preflight проверяет количество и байтовое совпадение HUD/social GUI ресурсов, размеры и байтовое совпадение картин, JSON painting variants, объединяющий placeable tag, splash-строки и наличие client-only mixin как в сгенерированных ресурсах, так и в packaged JAR.
- PR #45 объединён squash-коммитом `3d3c3396430f207472b4ba63e45ae4369430baa5`. PR CI run `47528084148` завершился успешно: генерация ресурсов, Preflight, Java build, packaged JAR validation и dedicated-server/datapack smoke test прошли. Первый запуск `47527889865` остановился только на слишком строгой строковой проверке `Component.literal`; проверка исправлена и повторный запуск прошёл.
- Production workflow run `47528461029` завершился успешно: генерация ресурсов, Preflight, Java build, packaged JAR validation, dedicated-server/datapack smoke test, архивирование версии 2.0.42, публикация JAR 2.0.43 в корень `main` и загрузка artifact прошли.
- Production JAR `christmas-collection-2.0.43.jar`: 9,677,829 bytes; SHA-256 `7e96e4b1e27de2c822e36bf9fbdd3564a90b404beddb6b079c636929ca0bb1ad`; Git blob SHA-1 `8e23606c67b2a0b895111f51934ffbe5e45806b5`. SHA-1 скачанного JAR совпал с объектом JAR в корне `main`.
- Клиентская проверка в Minecraft 26.3 с Sodium, Iris и EMF ещё не выполнена: нужно визуально проверить все состояния сердец, социальные кнопки, случайное выпадение/размещение трёх новых картин и смешивание праздничных/ванильных заставок. Серверный smoke-test не подтверждает клиентский рендер.

## Отложенные решения по ресурсам текстурпака

- **Частицы падающих листьев (24 текстуры: 12 обычных и 12 pale oak):** пользователь пока не решил, добавлять ли их. Не реализовывать без отдельного подтверждения.
- **`bettergrass.properties` и `emissive.properties`:** пока не переносить и не реализовывать; вернуться к вопросу после решения пользователя.
- **Цветовые карты `grass.png`, `foliage.png`, `dry_foliage.png`:** пользователь явно пропустил эту категорию; не добавлять.
- **Текстуры других мобов, отдельные копии мобов, CEM-модели и Random Entities:** в этом шаге запрошено только техническое объяснение возможностей. Не добавлять существ, их варианты или правила случайных текстур без отдельного решения пользователя.


## Версия 2.0.44 — независимые рождественские копии существ

- Добавлены отдельные EntityType `christmas_witch`, `christmas_iron_golem`, `christmas_pig`, `christmas_enderman`, `christmas_slime`, `christmas_bee`, `christmas_creeper` и `christmas_shulker`. Создаются соответствующие ванильные классы мобов, сохраняя ИИ, атрибуты, атаки и логику; новые ID и текстуры изолированы от оригинальных существ.
- Добавлены отдельные spawn eggs в рождественскую вкладку. Уже существовавшее `christmas_slime_spawn_egg` направлено на рождественский тип слизня. Естественные правила появления описаны ниже: зимние биомы, 50/50 с ванильными видами, отдельное болото для слизней и отдельные условия для деревенского голема.
- Client renderers используют модовый namespace. Пчела сохраняет четыре текстурных состояния; шалкер сохраняет выбор базовой текстуры по цвету. Creeper использует `creeper2.png` как базовую праздничную текстуру, потому что исходный пак задаёт для него безусловное правило `textures.1=2`.
- CEM: переносятся четыре именно mob-модели (`bee.jem`, `creeper.jem`, `iron_golem.jem`, `shulker.jem`) в `assets/christmas_leaves/optifine/cem/` и создаются отдельные model layers, чтобы EMF не менял vanilla-мобов. В самом архиве нет CEM-моделей witch, pig, enderman и slime.
- ETF: варианты текстур пчелы и 17 цветов шалкера переносятся в namespace мода с сохранением random-entity структуры и свойств; vanilla entities не затрагиваются.
- Default loot table каждого нового типа направляется к соответствующей ванильной таблице дропа через mixin; новые копии не теряют обычные дропы из-за собственного registry namespace.
- Клиентская проверка должна подтвердить spawn eggs, поведение, Bee/Shulker состояния, EMF CEM и ETF random variants. CI/server smoke-test не подтверждает клиентский рендер.


### Естественный спавн и снеговый голем (2.0.44)

- Естественный спавн для зимнего набора обрабатывается через `NaturalSpawner.mobsAt` и `getRandomSpawnMobAt`: после выбора базового ванильного кандидата используется независимое 50/50 решение, не меняющее исходные веса и состав остальных мобов. Если конкретного базового вида нет в списке зимнего биома, он добавляется с малым весом, после чего выбирается ванильный/рождественский тип 50/50.
- Зимний whitelist: snowy_plains, ice_spikes, snowy_taiga, grove, snowy_slopes, frozen_peaks, jagged_peaks, frozen_river, snowy_beach, frozen_ocean, deep_frozen_ocean. В списки зимних биомов добавляются недостающие варианты Pig, Bee, Witch, Shulker, Creeper и Enderman. Slime 50/50 подменяется только в стандартном minecraft:swamp.
- Копируются vanilla SpawnPlacements данные в новые EntityType, чтобы проверка допустимых позиций и правил появления оставалась той же, что у оригинала.
- В деревне рождественский голем появляется вместо обычного только тогда, когда ванильный алгоритм сам решил его создать, и биом жителя входит в зимний whitelist. Порог жителей, слухи, тайминги и обычные деревни не меняются.
- Ручная сборка: стандартная схема тыква + три железных блока в средней строке + железный блок снизу по центру становится рождественской только при наличии хотя бы одного SNOW_BLOCK в нижней боковой ячейке. Одна или обе стороны допустимы; боковой снег расходуется. Четыре железных блока без бокового снега создают обычного голема.
- Исправление Mixin target выполнено в commit `d55d920`: зимний деревенский голем подменяет только первый аргумент `EntityType` вызова `SpawnUtil.trySpawnMob` внутри `Villager.spawnGolemIfNeeded`, сохраняя остальные ванильные аргументы. PR CI run `47539000548` прошёл генерацию, Preflight, Java build, packaged-JAR validation и dedicated-server smoke-test.
- PR #46 объединён squash-коммитом `a7c0c602d02b8ccb9f3fcb3b939f64cb34a84ad5`. Production run `47539288411` завершился успешно; `christmas-collection-2.0.44.jar` добавлен в корень репозитория, предыдущий `2.0.43.jar` перемещён в `archive/`. Размер JAR: 9 902 966 байт; SHA-256: `dd89d86209c968d410f44faa24f22f586187612c8c0c152408dd269e19869b0e`.
- Dedicated-server smoke-test подтверждён; фактические игровые natural spawn rates, village replacement, обе ориентации снежной конструкции и клиентский CEM/ETF rendering требуют отдельной проверки в Minecraft 26.3 с EMF/ETF/Sodium/Iris.
- Дополнительная проверка PR #47 объединена squash-коммитом `cf71fad774a294b9549f48fcda891680838ed9f5`. CI run `47539727867` завершился успешно. Preflight теперь сравнивает байт-в-байт исходные изображения всех восьми мобов, четыре mob CEM и 106 Bee/Shulker ETF-файлов, запрещает перенос двух не-мобовых CEM и проверяет отдельную renderer/model-layer регистрацию Christmas-сущностей. Игровые классы, EntityType и содержимое выпущенного JAR этим PR не менялись.


## Версия 2.0.45 — крафт и выпадение настенной гирлянды

- Добавлен shaped-рецепт `christmas_garland`: верхний ряд — три `minecraft:iron_ingot`, средний ряд — `minecraft:glass` слева и справа, центр и нижний ряд пустые. Результат — 16 `christmas_leaves:christmas_garland`.
- Рецепт создаётся `tools/generate_garland_assets.py` в `data/christmas_leaves/recipe/christmas_garland.json`.
- Проверено по исходному генератору: loot table уже выдаёт саму гирлянду при разрушении; единственное условие — `minecraft:survives_explosion`. Требование подходящего инструмента отсутствует, поэтому ломание рукой также выдаёт блок. Поведение дропа не менялось.
- Preflight сверяет точный рецепт и loot table и в сгенерированных ресурсах, и в packaged JAR.
- Проверка в самом Minecraft 26.3 остаётся за пользователем после установки новой сборки.


## Версия 2.0.46 — исправление вылета при открытии инвентаря

- Исправлено дублирование яйца призыва рождественского слизня в креативной вкладке. До исправления один и тот же объект Item уже находился в `ModItems.ITEMS` под ключом `slime_spawn_egg`, после чего `ChristmasMobSpawnEggs.register()` добавлял тот же объект повторно под ключом `christmas_slime_spawn_egg`.
- Убрана повторная запись. Сам предмет остаётся зарегистрированным как `christmas_leaves:christmas_slime_spawn_egg`; его `SpawnEggItem` по-прежнему сконфигурирован на `ModChristmasMobs.SLIME`. ID, перевод, модель и поведение остальных яиц не меняются.
- Preflight теперь проверяет, что яйцо слизня зарегистрировано клонированием через `ModItems`, привязано к `christmas_slime` и не получает второй alias в `ChristmasMobSpawnEggs`.
- Причина подтверждена пользовательским логом: одинаковый ItemStack добавлялся в `Рождественская коллекция` при заполнении вкладки, после чего Minecraft выбрасывал `IllegalStateException`. JEI ранее выдавал ту же ошибку при построении списка ингредиентов.
- Клиентская проверка открытия инвентаря, креативной вкладки и JEI в Minecraft 26.3 остаётся необходимой после установки 2.0.46.


## Версия 2.0.47 — рендер spawn egg и CEM рождественских мобов

- Восемь item definitions spawn egg используют ванильный minecraft:item/template_spawn_egg с двумя minecraft:constant tint-значениями: отдельные цвета основы и отметин яйца. Цветовые пары заданы в генераторе, а не зависят от случайного состояния или runtime-миксинов.
- Для отдельных mod-namespaced model layers EMF 3.3.12 ищет OptiFine part mapping по model ID с namespace; поэтому стандартные vanilla mapping-таблицы bee и creeper не совпадают с ключами christmas_leaves:bee и christmas_leaves:creeper. Генератор нормализует только models[*].part в двух CEM-файлах: Bee body → bone, torso → body; Creeper leg1–leg4 → соответствующие right/left_hind/front_leg. Геометрия кубов, UV, размеры текстур, текстуры, transform и анимационные данные не меняются; исходный ZIP остаётся источником.
- Preflight сопоставляет сгенерированные и упакованные CEM JSON с исходной моделью после этих ограниченных замен, тем самым проверяет неизменность всех остальных полей, включая geometry/UV. Также проверяет ровно две constant tint-записи для каждого яйца в ресурсах и packaged JAR.
- В AGENTS.md сохранён клиентский профиль пользователя: полный список модов 26.3 и включённые resource packs (Fresh Animations и зимний/рождественский пакет). Автоматическая проверка JAR/сервера не подтверждает внешний вид в игре; обязательна ручная клиентская проверка в Minecraft 26.3 при Sodium, Iris, EMF/ETF и обоих ресурс-паках.

## Версия 2.0.52 — 70/30 для рождественских мобов в холодных биомах

- В холодном whitelist для естественных кандидатов Pig, Bee, Creeper, Enderman и Witch вероятность выбора рождественского варианта составляет 70%, ванильного — 30%. Во всех остальных биомах, где ванильный вариант уже является допустимым natural-spawn кандидатом, рождественская копия выбирается с шансом 50%, а ванильная — с шансом 50%. Это также распространяется на ванильных Slime, если они уже выбраны как кандидат; в стандартном болоте сохраняется добавление отсутствующей ванильной записи Slime с малым весом и её разделение 50/50.
- Деревенский Iron Golem использует те же пропорции: 70/30 внутри холодного whitelist и 50/50 во всех остальных биомах. Замена выполняется при штатной попытке создания голема; пороги жителей, тайминги и остальные параметры алгоритма деревни не меняются.
- Эти правила не добавляют виды мобов в биомы, где ванильный моб не был допустимым кандидатом. Вес уже существующей ванильной записи не дублируется. Шалкер не добавляется в естественный спавн; для него остаются яйцо призыва и команды.
- Проценты вынесены в общие константы ChristmasMobSpawns; Preflight проверяет оба значения и то, что natural-spawn и village-golem mixin используют эти константы. JAR версии 2.0.52 собирается штатным workflow.
- Фактическое распределение вариантов при длительном игровом спавне и клиентский рендер требуют отдельной проверки в Minecraft 26.3. Автоматическая компиляция и серверный smoke-test не подменяют такую игровую проверку.


## Версия 2.0.53 — исправление положения шапок на рождественских мобах

- Пересмотрена склейка CEM-моделей рождественского голема и крипера с Fresh Animations. Прежняя логика сохраняла абсолютную координату декора относительно корня модели, хотя геометрия головы Fresh Animations использует другую высоту локальной коробки; из-за этого шапка могла проваливаться внутрь головы.
- Теперь положение каждого украшения по Y привязывается к верхней границе геометрии головы: сохраняется исходное расстояние от верхней грани головы до верхней грани самого украшения. X/Z-привязка к анимируемой голове сохраняется отдельно.
- По фактическим CEM-файлам исходного пакета получаются такие координаты локального Y: шапка голема 6 вместо -4; шапка крипера 5 вместо -6; кость крипера -0.75 вместо -11.75. Тот же расчёт применяется к модели заряженного крипера.
- Preflight повторяет геометрическую привязку, проверяет сохранение расстояния до верхней границы головы и сверяет итоговые модели как в generated resources, так и в packaged JAR.
- Release JAR обновлён до 2.0.53. CI проверяет генерацию, Preflight, сборку, содержимое JAR и загрузку dedicated server/datapack. Визуальный результат всё ещё требует проверки в клиенте Minecraft 26.3 с EMF/ETF и Fresh Animations.


## Версия 2.0.54 — исправление естественного спавна рождественских мобов

- Исправлена причина полного отсутствия рождественских вариантов в естественном спавне. Прежний код менял уже выбранный ванильный `SpawnerData` в `NaturalSpawner.getRandomSpawnMobAt`. Minecraft 26.3 затем повторно проверяет, что выбранная запись присутствует в списке кандидатов для конкретной позиции; подменённой записи там не было, поэтому рождественский вариант отклонялся.
- Теперь ванильный и рождественский варианты добавляются в `WeightedList` ещё до выбора и проверки позиции. Исходная суммарная доля каждого кандидата сохраняется: в холодном whitelist веса делятся 3:7, в остальных биомах — 5:5. Вес всех остальных кандидатов равномерно масштабируется, поэтому относительная частота прочих мобов не меняется.
- Убрано добавление Bee в список самостоятельного естественного спавна зимних биомов. Пчёлы не должны появляться как свободные кандидаты без привязки к пчелиным гнёздам. Bee остаётся отдельной сущностью для яйца призыва; существующий Bee-кандидат от другого источника может быть разделён только если он действительно уже есть в списке.
- Preflight проверяет наличие обеих сущностей в weighted candidates, точное соотношение весов 70/30 и 50/50, отсутствие post-selection подмены и отсутствие искусственного добавления Bee. CI должен пройти генерацию, Preflight, Java build, packaged-JAR validation и dedicated-server smoke-test; фактическое появление мобов всё равно требует клиентского теста в новом мире Minecraft 26.3.


## Версия 2.0.55 — отдельный нижний блок продолжения гирлянды

- Добавлен самостоятельный блок и предмет `christmas_leaves:christmas_garland_continuation`. Его можно установить только непосредственно под совместимой обычной настенной гирляндой; направление и вертикальное смещение автоматически синхронизируются с верхним блоком. Для блока добавлены английское/русское имя, собственная модель, blockstate и loot table; рецепт не добавлялся.
- При наличии продолжения нижние четыре физических световых куба верхней гирлянды скрываются через выделенную укороченную модель. Удаление продолжения возвращает полную модель. Верхняя часть поддерживает обычный вариант и уже существующие смещения для нижней плиты/закрытого люка; прочие сложные режимы гирлянды не допускают продолжение.
- Каноническая `oeoqf.bbmodel` и её текстуры не изменяются. `oeoqfforp.bbmodel` проверяется как точная копия исходной модели минус пять элементов `light` (включая совпадающий дубликат одного куба); нижняя граница укороченной модели отдельно проверяется как Y=3.75 вместо Y=2.75 у полной модели; `prodolzhenie.bbmodel` служит геометрией нижнего блока. Все три исходника находятся в `assets-source/blockbench/`. Шесть повёрнутых кубов продолжения сохраняют исходный вектор `[0, -180, 0]`: генератор выводит его как новые поля `x/y/z` для Java-модели 26.3 и не использует некорректное вспомогательное значение `rotation_axis="cube"`.
- Preflight проверяет точный набор удалённых UUID, неизменность всех оставшихся элементов/UV, повторное использование исходных текстур, все 4 ориентации и 3 высотных варианта, регистрацию блока/предмета и содержимое packaged JAR. Сборка и dedicated-server smoke-test проверяют загрузку ресурсов; визуальную стыковку и работу установки/снятия всё равно нужно подтвердить в клиенте Minecraft 26.3.

## Версия 2.0.56 — масштаб предметов и частицы гирлянды

- Для обычной гирлянды и отдельного блока продолжения заданы явные уменьшенные display transforms для обеих рук от первого и третьего лица, а также для выброшенного предмета: масштаб 0.25. Это заменяет отсутствующие контексты стандартным крупным отображением и уменьшает прежний масштаб 0.5 обычной гирлянды.
- Инвентарный ракурс обеих моделей унифицирован с обычной гирляндой: rotation [22.5, 300, 0], translation [0, 0, 0], scale [0.7, 0.7, 0.7]. Верхняя укороченная модель при установленном продолжении использует те же настройки предмета.
- Блок продолжения теперь вызывает тот же эффект разрушения, что и обычная гирлянда: 18 частиц провода и 4 частицы лампочек, с одинаковой серверной и клиентской обработкой. Геометрия, UV и текстуры моделей не менялись.
- Preflight проверяет transforms обеих моделей и всех offset-вариантов, а также общие обработчики частиц. Визуальный размер и инвентарный ракурс требуют финальной проверки в клиенте Minecraft 26.3.


## Версия 2.0.57 — контур и модель продолжения stypenka

- Выделение нижнего блока продолжения теперь использует ту же facing-зависимую тонкую форму шириной 2 пикселя, что и основная гирлянда; для stypenka-варианта вертикальный диапазон формы начинается от низа блока, как у основной stypenka.
- Отображение существующего предмета `christmas_garland_continuation` в GUI сдвинуто на 1 единицу вправо и на 1 вниз; угол и масштаб сохранены. Отображение обычной гирлянды не изменено.
- `assets-source/blockbench/stypenka.bbmodel` заменён новой пользовательской моделью. `stypenkaprodolzhenie.bbmodel` используется как объединённая нижняя модель только у уже существующего блока продолжения, когда верхняя гирлянда выбрала stypenka (автоматически или вручную, включая обратную ориентацию). Верхняя отдельная stypenka-модель в этом случае подавляется через существующий `PAIR_UP` sentinel; угловые overlay-модели остаются независимыми.
- Новые варианты продолжения кодируются существующим `offset` (3/4); новые блоки, предметы, registry ID, boolean properties и значения `MODE` не добавлялись. Обе ориентации объединённой модели используют те же base и LabPBR текстуры, что и обновлённая stypenka.
- Preflight сверяет source/generated/JAR модели, текстуры, 20 facing/offset вариантов, существующую регистрацию и общую форму выделения. Визуальный контур, стыковку и положение предмета всё равно нужно проверить в клиенте Minecraft 26.3.


## Версия 2.0.58 — укороченная верхняя stypenka при продолжении

- Исправлено исчезновение `stypenka` при установленном снизу блоке продолжения. Причина была в том, что полный верхний multipart отключался по `PAIR_UP=true`, но отдельная укороченная верхняя модель для этого состояния ещё не была подключена.
- `stypenkaforp.bbmodel` перенесён из корня в `assets-source/blockbench/`. Он проверяется как точная копия `stypenka.bbmodel` без четырёх нижних световых кубов; остальные 59 элементов, UV и обе встроенные текстуры сохраняются без изменений. Генерируются обычная и обратная ориентации укороченной модели.
- Когда нижнее продолжение действительно присутствует, верхний блок теперь выбирает `stypenkaforp` для автоматического и ручного режимов stypenka в обоих направлениях. Полная `stypenka` остаётся без изменений для состояния без продолжения; нижний блок продолжает использовать `stypenkaprodolzhenie` и существующие offset 3/4. Новые блоки, предметы, registry ID и свойства не добавляются.
- Preflight сверяет точные UUID удалённых кубов, все оставшиеся элементы/UV, обе текстуры, обе generated-модели, 16 blockstate-сочетаний и соответствующее содержимое packaged JAR. Клиентскую стыковку с Sodium/Iris/EMF всё равно нужно проверить визуально в Minecraft 26.3.


## Версия 2.0.59 — обновлённая геометрия stypenka и установка продолжения

- Обе пользовательские модели stypenka.bbmodel и stypenkaforp.bbmodel заменены актуальными версиями и находятся только в assets-source/blockbench/. В обеих версиях изменён один световой куб (UUID 79571218-ff86-a7a9-5b22-2e453bf69a92): его координата X сдвинута на 0.25 пикселя; остальные элементы и текстуры сохранены.
- Исправлен отказ установки christmas_garland_continuation под ручной stypenka (mode=5/6) при наличии диагонального соседа. Ранее общая проверка DIAGONAL_PAIR выполнялась раньше допуска этих двух режимов и блокировала размещение. Ручная stypenka теперь допускается первой; установленное продолжение использует существующий PAIR_UP для выбора укороченной модели stypenkaforp.
- Автоматический режим и прочие варианты сохраняют прежние ограничения. Новые блоки, предметы, registry ID, свойства и значения MODE не добавлены. Продолжение по-прежнему использует существующие offset 3/4 и модель stypenkaprodolzhenie.
- Preflight дополнительно проверяет порядок условий допуска ручной stypenka и отсутствие исходных моделей в корне. Полная сборка/проверка JAR и dedicated-server smoke-test выполняются в CI; визуальный тест размещения в клиенте Minecraft остаётся отдельной проверкой.


## Версия 2.0.60 — продолжение stypenka2

- Для уже существующего блока `christmas_garland_continuation` добавлены варианты модели от `stypenka2prodolzhenie.bbmodel` в обычном и обратном направлении. Они выбираются только когда верхняя гирлянда действительно использует вариант `stypenka2`: автоматически определённую диагональную пару или ручные режимы 7/8.
- При установленном продолжении верхняя гирлянда переключается с полной `stypenka2` на `stypenka2forp`. Укороченная модель отличается только четырьмя нижними световыми кубами; остальные 81 элемент и обе текстуры должны совпадать с полной моделью. Обе новые пользовательские модели хранятся в `assets-source/blockbench/`.
- Для вариантов stypenka2 используются существующие значения `offset=5/6`; прежние `offset=3/4` для stypenka остаются без изменений. Допускается установка продолжения под автоматической диагональной stypenka2 и ручными режимами 7/8, в том числе при наличии диагонального соседа. `pair_up` для этих вариантов трактуется строго как наличие реального блока продолжения снизу, а флаги угловой геометрии и обратного направления сохраняются отдельно.
- Новые блоки, предметы, registry ID, свойства и значения `MODE` не добавляются. Выделение продолжения по-прежнему использует общую facing-зависимую форму гирлянды; высота полного контура применяется для обоих вариантов stypenka.
- Preflight сверяет исходные UUID, все сохранённые элементы, текстуры, обе ориентации моделей, blockstate для всех четырёх направлений, шесть смещений продолжения и содержимое packaged JAR. CI выполняет сборку и dedicated-server smoke-test; визуальную стыковку и установку всё ещё нужно отдельно подтвердить в клиенте Minecraft 26.3 с Sodium/Iris/EMF.

## Версия 2.0.61 — задние лампочки на нижнем продолжении гирлянды

- Для существующего блока `christmas_garland_continuation` подключены три переданные модели с дополнительными лампочками на задней стороне: обычная, `stypenka` и `stypenka2`. Это по-прежнему те же нижние блоки продолжения, не отдельные предметы и не вариант верхней гирлянды.
- Выбор выполняется автоматически по позиции крепления за нижним блоком: если `pos.relative(facing.getOpposite())` пустая, используется соответствующая `inair`-модель; если там находится блок — прежняя модель без задних лампочек. Проверка выполняется при размещении и при обновлении соседей.
- Сохранены существующие смещения `offset=0..6`, все направления и обе ориентации `stypenka`/`stypenka2`. Свойство `rear_air` добавлено только к состоянию уже существующего блока продолжения; новые registry ID, блоки и предметы не добавляются.
- Исходные `*.bbmodel` хранятся в `assets-source/blockbench/`. Preflight проверяет новые задние световые кубы, неизменность старых элементов, UV-исключение для западных граней stypenka, обе текстуры, обе ориентации моделей и все 56 вариантов blockstate. CI должен проверить и содержимое packaged JAR.
- Визуальную смену модели при установке/удалении заднего блока и стыковку нужно отдельно подтвердить в клиенте Minecraft 26.3 с Sodium/Iris/EMF.

## Версия 2.0.62 — совместимость рождественской травы со Snow! Real Magic!

- Исправлен `SpreadingSnowyBlockMixin`: собственный тик теперь перехватывает только `christmas_grass_block` и `christmas_mycelium`, не затрагивая ванильную траву и мицелий. Для них полностью сохраняется исходный `randomTick` Minecraft и вмешательства других модов.
- Проверка выживания рождественских блоков теперь вызывает исходный приватный `SpreadingSnowyBlock.canStayAlive` через Mixin `@Invoker`. Поэтому внедрение Snow! Real Magic! в этот метод применяется и к рождественским копиям; больше нет дублированной проверки, которая вручную разрешала только один слой снега.
- Распространение рождественской травы и мицелия по-прежнему допускает и обычную, и рождественскую землю; при недостаточном освещении рождественские копии превращаются в рождественскую землю.
- Preflight проверяет, что миксин ограничен двумя рождественскими блоками, не перехватывает ванильные экземпляры и вызывает изменённый метод `canStayAlive`, а не содержит собственную проверку слоёв снега.
- CI должен выполнить полный Preflight, сборку JAR и dedicated-server smoke-test. Проверка в клиенте Minecraft остаётся отдельной: после полного перезапуска игры нужно проверить два слоя снега над ванильной травой и рождественской травой/мицелием со включённым `sustainGrassIfLayerMoreThanOne`.



## Версия 2.0.63 — надеваемая рождественская шапка для кошек

- Добавлен отдельный предмет `christmas_leaves:christmas_hat` с названием «Рождественская шапка». Он использует стандартный слот `HEAD` и разрешён `minecraft:cat` и `minecraft:wolf`; взрослые животные и детёныши используют соответствующий общий EntityType.
- Обычный ПКМ с шапкой по кошке надевает один предмет через `Equippable.equipOnTarget`. При приседании взаимодействие возвращает `PASS`, оставляя crouch-right-click Punchy! x Tiny Takeover нетронутым. Ножницы снимают экипировку штатным механизмом `Equippable.can_be_sheared`; ванильное снятие экипировки само не выполняется при приседании.
- Модели кошки и волка, их текстуры, варианты, поведение и AI не заменяются. Отдельные render layers рисуют геометрию группы `hat` из Blockbench: семь кубов, вложенные повороты и исходные per-face UV. Для котёнка, взрослой кошки, щенка и взрослого волка используются отдельные исходные модели.
- Иконка предмета — переданная 32×32 PNG; отдельная 128×128 текстура аксессуара извлекается из встроенной текстуры `ChristmasHat` в `ChristmasCat.bbmodel` и проверяется на точное совпадение с сохранённой копией.
- Генератор создаёт item definition/model, текстуры и Java-геометрию из исходного Blockbench файла. CI проверяет генерацию, Preflight, компиляцию, наличие ресурсов в JAR и dedicated-server smoke-test.
- Клиентская проверка остаётся отдельной: визуальное положение на взрослых кошках, котятах, взрослых волках и щенках, скрытие/возврат волчьих ушей, все позы, снятие ножницами, сохранение/синхронизация в мультиплеере и совместимость с Punchy, EMF/ETF, Sodium и Iris ещё нужно проверить в игре.

## 2026-12-09 — GitHub Actions artifact storage cleanup

- The GitHub Actions artifact API reported 538 stored artifacts in this repository. Most were repeated copies of the committed 26.3 resource-pack ZIP (325 artifacts) and generated JARs. The API-reported sum of their sizes was approximately 3.43 GiB; the GitHub Free billing overview showed Actions compute at $6.71 / $12.00 included and Actions artifact storage at 0.5 / 0.5 GB.
- The main build no longer uploads the already-committed resource-pack ZIP or the generated JAR as Actions artifacts. The source ZIP remains in `assets-source/packs/`; the production JAR remains committed at the repository root and previous versions in `archive/`.
- Added `tools/cleanup_actions_artifacts.py`, which paginates through the repository's existing Actions artifacts and deletes them using the workflow token. It is run only on a push or manual dispatch to `main`, before generation/build. The workflow requires `actions: write` for this deletion and validates the cleanup utility's Python syntax before running it.
- Gradle's separate Actions cache is intentionally preserved. Do not delete it as part of artifact cleanup.
- Deletion of the existing artifacts is pending the first successful main-branch workflow run after this change is merged; do not report the cleanup complete until the API confirms the artifact count is zero.

- PR CI also exposed a no-op publication bug: the pull-request JAR step attempted an empty commit when the built JAR was identical to the already-committed JAR. The step now checks the staged diff and pushes the branch without creating an empty commit. The full build, packaged-JAR validation and dedicated-server smoke-test all passed before this final publication-step failure.


## Кандидат 2.0.64 — исправление сброса позы шапки кошки

- Причина предыдущего дефекта: генератор задавал координаты и вращение вручную созданным `ModelPart`, но не сохранял эти параметры в начальную позу. Вызов `Model.setupAnim()` сбрасывает модель перед отрисовкой, поэтому все компоненты аксессуара теряли смещения и наклоны.
- Генератор теперь вызывает `setInitialPose(storePose())` для каждой группы и каждого куба, сохраняя исходные трансформации при сбросе позы.
- Добавлен регрессионный тест, проверяющий создание начальной позы в обоих построителях частей.
- Эта версия предназначена для одной клиентской проверки с полным набором модов из `docs/client-test-profile.md`, включая EMF/ETF, Sodium, Iris, Fresh Animations и зимний ресурс-пак.
- GitHub Actions run #501 завершился успешно: 7 Python-тестов, генерация модели из 7 кубов и 42 UV-граней, полная проверка ресурсов, Java-сборка, Preflight JAR, проверка упакованных ресурсов шапки и dedicated-server smoke-test пройдены. JAR опубликован в корне PR-ветки; `2.0.63` сохранён в `archive/`.
- В клиенте Minecraft визуальный результат ещё не подтверждён: нужно проверить положение на взрослой кошке и котёнке, анимационные позы, Fresh Animations/EMF/ETF, Sodium/Iris, надевание/снятие и мультиплеер.


## История кандидата 2.0.65 — отдельная модель шапки котёнка и статичная модель в руке

- Для котят генератор использует отдельный источник `assets-source/accessories/cat_hat/cat_baby.bbmodel`; pivot группы `hat` рассчитывается относительно pivot группы `head` из этой модели. Взрослая кошка продолжает использовать исходную `ChristmasCat.bbmodel`.
- Новая 32×32 иконка из загруженного `ChristmasHat.png` становится inventory icon. 128×128 текстура аксессуара остаётся общей и проверяется на точное совпадение с встраиваемой текстурой обеих Blockbench-моделей.
- Добавлена статичная Punchy! Model Parts definition для `christmas_leaves:christmas_hat`. Её Bedrock-геометрия генерируется из той же взрослой 7-кубовой Blockbench-группы `hat`; используется та же текстура. В definition намеренно отсутствуют physics, animations и modelPartsAnimation.
- `Refined_Buckets_3.0.zip` сохранён только как исходный справочный архив. В JAR попадают только сгенерированные файлы шапки, не сторонний ресурс-пак.
- Для клиентской проверки требуется Punchy! 3.0+ (в профиле используется 3.2a). Model Parts заменяет предмет только в собственной руке от первого лица; GUI, выброшенный предмет и руки других игроков используют обычную модель/иконку.
- До отправки тестового JAR CI должен проверить генерацию обеих Cat-моделей, UV/геометрию Punchy, новую иконку, состав упакованного JAR, Preflight и dedicated-server smoke-test. Клиентскую визуальную проверку этого кандидата пока не проводили.


## История кандидата 2.0.66 — изменение масштаба не исправило геометрию

- В definition добавлен отдельный `display` для обеих рук. Клиентский тест 2.0.66 показал, что это не исправило геометрию: вместо цельной шапки отрисовывались крупные несогласованные блоки.
- Масштаб 1.0 оказался слишком большим для стандартного предметного отображения; этот кандидат не исправляет исходную проблему модели.


## Кандидат 2.0.67 — корректная конвертация модели шапки для Punchy

- Скриншот клиента после 2.0.66 подтвердил, что простая передача геометрии OptiFine Entity в Bedrock без преобразования не сохраняет форму шапки.
- Конвертер теперь повторяет геометрические правила Blockbench Bedrock exporter: X-отражение координат кубов и X у pivots, инверсию X/Y-поворотов, а также перенос UV верхней/нижней граней на противоположный угол с отрицательным размером.
- Сами семь кубов, их размеры и исходная текстура не уменьшаются и не редактируются; смещается только общая точка отсчёта модели, чтобы центрировать сборку в руке.
- В обеих руках задан стандартный предметный масштаб 0.68. Это только transform отображения Punchy, не изменение геометрии Blockbench. Physics/animations по-прежнему отсутствуют.
- Python-тесты и Preflight проверяют конкретные координаты, pivots, знаки поворотов и UV. Клиентский рендер остаётся отдельной проверкой после установки.


## Кандидат 2.0.68 — небольшой размер и новый поворот в руке

- По клиентской проверке 2.0.67 геометрия наконец выглядит правильно; пользователь попросил немного увеличить модель и развернуть помпон к камере с небольшим направлением вправо.
- В Punchy `display` обеих рук установлен scale `0.72` и rotation `[0, 12, 25]`. Клиентская проверка показала, что геометрия и размер подходят, но помпон всё ещё направлен к камере.
- Новый кандидат меняет только Y-поворот с `+12°` на `+168°`: направление по глубине разворачивается от камеры, а небольшой компонент вправо сохраняется. Scale `0.72`, геометрия, UV и текстура остаются прежними.
- Тест генератора и Preflight проверяют одинаковые параметры обеих рук. Клиентский результат `2.0.69` ещё предстоит проверить.


## Кандидат 2.0.69 — помпон направлен от камеры и вправо

- По клиентскому результату 2.0.69 помпон уже направлен от камеры, но шапка всё ещё заваливается вправо; пользователь попросил выровнять её, немного увеличить и сильнее довернуть вправо.
- В 2.0.70 scale меняется с 0.72 на 0.75, Y — с +168° на +185°, Z — с +25° на +10°. Z отвечает за вращение в плоскости экрана, поэтому уменьшение Z должно уменьшить наклон набок.
- Меняется только Punchy display. Кубы Blockbench, Bedrock-геометрия, UV и текстура остаются без изменений; клиентский результат нового кандидата ещё предстоит проверить.


## Кандидат 2.0.71 — шапка для волков и щенков, поворот в руке

- Добавлены переданные `wolf.bbmodel` и `wolf_baby.bbmodel` в `assets-source/accessories/cat_hat/`. Генератор проверяет, что обе модели используют ту же встроенную текстуру ChristmasHat, что и модели кошки, и создаёт отдельную модельную геометрию для взрослого волка и щенка.
- Тот же предмет `christmas_leaves:christmas_hat` теперь разрешён в HEAD-слоте кошек и волков. ПКМ, Shift-right-click и снятие ножницами проходят через общий vanilla Equippable-механизм.
- Уши волка скрываются только пока в HEAD-слоте именно эта шапка. У детёныша это отдельные ModelPart `left_ear/right_ear`; у взрослой ванильной модели уши — два куба внутри `head/real_head`. Исходные visibility/cube lists сохраняются и восстанавливаются при снятии предмета.
- В Punchy display scale увеличен с 0.75 до 0.85, Y-поворот — с +185° до +200°; Z +10° и translation оставлены прежними. Геометрия, UV и текстура шапки в руке не редактировались.
- Добавлены регрессионные проверки генерации волчьих моделей, разрешённых EntityType, переключения ушей, состава JAR и нового display transform. Полный CI и клиентский рендер этого кандидата должны быть подтверждены отдельно.

## Кандидат 2.0.70 — выровнять шапку и чуть увеличить

- По скриншоту клиента после 2.0.69 направление помпона уже от камеры, но сама шапка заметно завалена вправо. Также пользователь просит немного увеличить её и сильнее повернуть вправо.
- В обеих руках scale увеличен с 0.72 до 0.75 (примерно +4.2%). Y изменён с +168° до +185° для дополнительного поворота вправо. Z снижен с +25° до +10°, чтобы шапка стояла ровнее в плоскости экрана.
- По документации Punchy rotation задаётся в градусах вокруг X/Y/Z; для левой руки Y и Z автоматически зеркалятся. Геометрия, UV, текстура и конвертер Bedrock не изменены.
- Python-тесты и Preflight проверяют новый transform обеих рук. Клиентский вид требуется подтвердить после установки 2.0.70.
