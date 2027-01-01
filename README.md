# MIDDLE-EARTH · THE THIRD AGE
**0.2.0 · Шир — Бри — Заверть — Ривенделл** / Minecraft Bedrock 26.70

Неофициальная фанатская карта для свободного исследования. В этой версии открыта часть Эриадора. Пройдите через Бэг-Энд, посмотрите на колесо мельницы со стороны реки, перейдите Брендивайн, найдите «Гарцующего пони» по красному навесу и поднимитесь к руинам Заверти. За ними дорога спускается в горную долину и по белому мосту пересекает Бруинен. Доступ ко всему маршруту открыт со старта.

| Скачать | Назначение |
|---|---|
| **[Мир MCWORLD](https://raw.githubusercontent.com/elcin31/lord-of-the-rings/f919ad72ee3b2c55287e60e25836d94541053a83/releases/0.2.0/MiddleEarth-0.2.0.mcworld)** | Для игры. Включает карту, скрипты, модели, текстуры и оба пакета |
| [Аддон MCADDON](https://raw.githubusercontent.com/elcin31/lord-of-the-rings/f919ad72ee3b2c55287e60e25836d94541053a83/releases/0.2.0/MiddleEarth-0.2.0.mcaddon) | Для использования предметов, декора и существ в другом мире |
| [Скины MCPACK](https://raw.githubusercontent.com/elcin31/lord-of-the-rings/f919ad72ee3b2c55287e60e25836d94541053a83/releases/0.2.0/MiddleEarth-0.2.0-Skins.mcpack) | 13 самостоятельных классических обликов |
| [SHA256SUMS](https://raw.githubusercontent.com/elcin31/lord-of-the-rings/f919ad72ee3b2c55287e60e25836d94541053a83/releases/0.2.0/SHA256SUMS) | Контрольные суммы трёх файлов |

### Вход в мир
1. Сохраните MCWORLD. На Android в «Файлах» выберите «Открыть с помощью Minecraft», на Windows откройте файл двойным щелчком через Minecraft for Windows. Проверьте, что браузер сохранил расширение `.mcworld`.
2. После сообщения об импорте откройте «Играть» → «Миры» → Middle-earth. Старт в Creative на `0 65 6`. Пакеты встроены. Включать экспериментальные функции или устанавливать отдельный аддон для этой карты не требуется.
3. Подождите около двух секунд. В наборе есть атлас, свет, кольцо, посох, клинок, нож и лодка. Чтобы открыть меню, выберите атлас и нажмите «Использовать» на свободном месте. Пони ждёт около `8 65 2`. Вход с зелёной дверью на `0 65 17`. Для пешего перехода вернитесь к площади и следуйте по дороге на восток, в сторону роста X.
4. Для отдельного мира импортируйте MCADDON и включите в его настройках оба пакета ME3A. Аддон сохраняет исходную географию и не расселяет в другом мире именных жителей. Для скинов импортируйте MCPACK, затем проверьте классические скины в гардеробе. На платформах с импортом PNG доступны [исходные файлы 64×64](skins) для модели Classic.

### Где найти броню и новые места

* Откройте бочку на кухне Бэг-Энда в точке `13 65 18`. Во втором ряду лежат четыре части доспехов Цитадели, накидка, косы и венец. Переносите предметы в соответствующие слоты брони. Накидка занимает место кирасы, венец и косы занимают место шлема. Чтобы снять предмет, верните его в инвентарь.
* Из Бри следуйте на восток к Заверти `702 93 -32`, затем по указателям к мосту `938 80 0`. У фонтана в Ривенделле `1008 80 0` поверните на юг к залу совета. Кузница расположена к северо-западу. Второй мост у водопада находится в точке `935 80 -38`.
* Для перехода с 0.1.0 импортируйте новый мир отдельно. Старое сохранение и персональные изменения автоматически не переносятся. UUID пакетов сохранены. Уже установленный набор Classic из 851bdfc импортировать повторно не требуется.

[Сравнение версий, примерка и ходьба](docs/COMPARISON.md) · [Результаты тестов](docs/REPORT.md) · [Предыдущие файлы](releases/0.1.0)

На Linux Bedrock Dedicated Server прошли две загрузки и дополнительная сверка после сохранения. Клиентский импорт, визуальная проверка в игре, кооператив и производительность на телефоне остаются открытыми. Сохраните отдельную копию перед редактированием мира в Creative.

[Отчёт и ограничения](docs/REPORT.md) · [Атлас](docs/WORLD_ATLAS.md) · [Все планы помещений](docs/Interiors.png) · [Реестр](docs/BUILDING_REGISTER.json) · [Изобразительные решения](docs/ART_BIBLE.md) · [Сборка](docs/BUILD.md) · [Полное ТЗ](docs/MIDDLE-EARTH-TZ-RU.md) · [Источники](ASSET_CREDITS.md)

![Проверенный путь от Шира до Ривенделла, проекция LevelDB](docs/Map.png)

### Виды из экспортированной базы
Виды получены в Blender по блокам из MCWORLD. Мельница, Бри, разрез и Заверть показаны по версии 0.1.0. Материалы и освещение упрощены, жителей в кадре нет. Клиентских скриншотов пока нет.

| Бэг-Энд | Мельница | Бри |
|---|---|---|
| ![Вход](docs/previews/bag.jpg) | ![Мельница](docs/previews/mill.jpg) | ![Таверна](docs/previews/bree.jpg) |
| ![Разрез норы](docs/previews/home.jpg) | ![Очаг](docs/previews/hall.jpg) | ![Вершина](docs/previews/watch.jpg) |

| У Бруинена | Долина |
|---|---|
| ![Мосты](docs/previews/falls.jpg) | ![Дом](docs/previews/valley.jpg) |
| ![Библиотека](docs/previews/library.jpg) | ![Совет](docs/previews/council.jpg) |

![Офлайн-проекция экипировки из RP](docs/skins/armour.png)

### English quick start
Open the **MCWORLD** download above with Minecraft Bedrock 26.70 using Files on Android or Minecraft for Windows on desktop. After import, select the new world under Play → Worlds. Creative mode, the terrain and both packs are included. Keep a backup before editing. Spawn is at `0 65 6`. Allow about two seconds for the kit. Use the atlas in the air or walk east along the road. Bag End is at `0 65 17`, Bree at `430 65 0` Weathertop at `702 93 -32` and Rivendell at `1008 80 0`. Open the kitchen barrel at `13 65 18` for the four-piece Citadel set and three accessories. Move items between your inventory and the matching armour slots to equip or remove them. Import 0.2.0 as a new world. Player edits do not migrate.

To use the content in a separate world, open the **MCADDON** and activate its resource and behavior packs. The geography, automatic cast and atlas destinations belong to the MCWORLD. To try the optional **MCPACK**, open it with Minecraft, then look in Dressing Room → Classic Skins. Where local skin import is available, choose a Classic 64×64 PNG from the skins directory. Platform restrictions may apply.

This preview covers part of Eriador. Two dedicated-server loads and static checks passed. Client import, UI, visuals, touch controls, co-op and mobile performance still need device tests. An unofficial fan project, unaffiliated with Mojang, Microsoft or the rights holders.
