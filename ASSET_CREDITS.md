# Источники и инструменты

Неофициальный фанатский проект. Названия мира и мест отсылают к литературной вселенной Дж. Р. Р. Толкина. Права на исходные произведения и товарные знаки остаются у правообладателей. Официальное одобрение и коммерческая лицензия не заявляются.

* Четыре предоставленных пользователем концепт-листа с регионами, интерьерами, персонажами, предметами и многослойной одеждой использованы как художественные ориентиры. Изображения не распространяются в составе пакетов.
* Код, координатная схема, рельеф, жилые планы, модели блоков и персонажей, спрайты, реплики и скины созданы для проекта. Источник геометрии и PNG — программы в art/source. Рендеры и планы рассчитаны из экспортированных блоков. Музыка, фильмовые ассеты, чужие готовые миры и текстуры не включены.
* Ванильные блоки, игровые звуки и частицы вызываются по ID средствами Minecraft Bedrock. Файлы игры и каталог сервера в сборку не входят.

## Справочные данные

Microsoft и Mojang, [bedrock-samples](https://github.com/Mojang/bedrock-samples), выпуск с min_engine_version 1.26.70, [условия Minecraft EULA](https://github.com/Mojang/bedrock-samples/blob/main/LICENSE.md). Из mojang-blocks.json извлечены имена и допустимые типы свойств используемых блоков. Значения для растений, посевов и контейнеров настроены в tools/states.py. Схема езды сверена с публичным описанием компонентов лошади. Файлы ресурсов примера не включены. В качестве проверки формата использовались собственные тестовые чанки официального Bedrock Dedicated Server 1.26.70.3.

[Manifest](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/addonsreference/packmanifest?view=minecraft-bedrock-stable) · [Server](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/minecraft-server?view=minecraft-bedrock-stable) · [Server UI](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server-ui/minecraft-server-ui?view=minecraft-bedrock-stable) · [ActionFormData](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server-ui/actionformdata?view=minecraft-bedrock-stable) · [Entities](https://learn.microsoft.com/en-us/minecraft/creator/documents/introductiontoaddentity?view=minecraft-bedrock-stable) · [Render controllers](https://learn.microsoft.com/en-us/minecraft/creator/documents/behaviorrendercontrollers?view=minecraft-bedrock-stable) · [Biomes](https://learn.microsoft.com/en-us/minecraft/creator/documents/biomes/custombiometutorial?view=minecraft-bedrock-stable) · [Jigsaw](https://learn.microsoft.com/en-us/minecraft/creator/documents/structures/jigsawtutorial?view=minecraft-bedrock-stable) · [Workflow](https://learn.microsoft.com/en-us/minecraft/creator/documents/addondevelopmentworkflow?view=minecraft-bedrock-stable)

## Только для разработки

Исходники библиотек не модифицировались. Библиотеки сборки не включены в MCWORLD, MCADDON или MCPACK. Версии Python-пакетов зафиксированы в requirements.txt, пакетов Node в package-lock.json.

| Инструмент | Источник и условия |
|---|---|
| amulet-leveldb 1.0.7 | [Amulet Team](https://github.com/Amulet-Team/Amulet-LevelDB), James Clare, Amulet Team License 1.0.0 |
| nbtlib 2.0.4 | [vberlier](https://github.com/vberlier/nbtlib), MIT |
| NumPy 2.3.5 и SciPy 1.17.0 | [NumPy](https://numpy.org), [SciPy](https://scipy.org), BSD |
| Pillow 13.0.0 | [Pillow contributors](https://python-pillow.org), MIT-CMU |
| DejaVu Sans | [DejaVu Fonts](https://dejavu-fonts.github.io/License.html), лицензия DejaVu и Bitstream Vera, только надписи на схемах |
| Blender 4.3.2 | [Blender Foundation](https://www.blender.org/about/license/), GPL, визуализация проверочных видов |
| TypeScript 5.9.3 | [Microsoft](https://github.com/microsoft/TypeScript), Apache-2.0 |
| @minecraft/server 2.12.0 и @minecraft/server-ui 2.4.0 | [Microsoft](https://www.npmjs.com/package/@minecraft/server), MIT, определения API |

Справочники Microsoft Learn для [Classic skins](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/skinpacksreference/skinpackjsonreference?view=minecraft-bedrock-stable) и [attachables](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/attachablereference/examples/attachabledefinitions/attachable?view=minecraft-bedrock-stable). Формат, имена костей, штатные материалы и контроллер брони использованы как интерфейсы движка. Формы и расцветки моделей определены в art/source/relief.py. Четвёртый лист служит примером силуэтов, он не раскладывался на UV.

### Выпуск 0.4.0

У энта Кряжа, стража равнин и пряхи свои модели и текстуры проекта. Гребень всадника, светильник, конская эмблема и резной столб созданы в исходниках проекта. Для лошадей использованы встроенные события и слоты Bedrock. Названия сверялись с [официальным описанием ванильной лошади в bedrock-samples](https://github.com/Mojang/bedrock-samples/blob/main/behavior_pack/entities/horse.json). Файл образца не включён в распространяемые материалы.

### Гондор и Мордор

Авторская расстановка блоков, шлемы, знаки на камне, светильники и модели стража, переписчицы, плавильщика, болотного стража и Опаловой пряхи созданы генераторами в `src/worldgen` и `art/source`. Референсы заказчика служили ориентиром для пропорций и палитры. Киноассеты, сторонние карты и музыка не добавлялись. Рендеры для сравнения и проекции уровней построены из данных проекта. Для воспроизведения см. [сборку](docs/BUILD.md).
