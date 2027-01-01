# Воспроизведение сборки / Build from source

Для игры достаточно MCWORLD. Следующие команды предназначены для разработки. Проверено на Linux x86-64 с Python 3.12, GCC/G++, Node.js, npm, GNU Make и DejaVu Sans. На системах без готового wheel для amulet-leveldb понадобятся заголовки Python и средства сборки C++. Зависимости устанавливаются в окружение проекта.

```sh
python3 -m venv .venv
. .venv/bin/activate
CC=gcc CXX=g++ python -m pip install -r requirements.txt
npm ci --ignore-scripts
make build
make check
```

`make build` создаёт новую базу во временной папке под build, читает зафиксированные Classic PNG, пересобирает модели и изображения RP, JSON, маршрут и пакеты, обновляет реестры и три файла в dist. Никакое сохранение Minecraft не открывается. Фиксированный seed 30180912 задаёт рельеф, посадки и мебель. Внутренние таблицы LevelDB могут отличаться при повторном сжатии. Для контроля опубликованных файлов запускайте `sha256sum -c SHA256SUMS` в releases/0.4.0. Для проверки новой сборки используйте её собственные суммы и декодирование чанков.

* `src/worldgen/bedrock.py` кодирует little-endian NBT, StorageVersion 10, запись чанка 42, секции 9 с палитрами и 24 слоями 3D-биомов. Часть о назначении мира содержится в level.dat. Реальные блоки, высоты, биомы и блок-сущности записываются в db.
* `layout.py`, `houses.py`, `land.py`, `outdoors.py`, `weather.py`, `valley.py`, `halls.py`, `range.py`, `chambers.py`, `lorien.py` определяют участки, архитектуру, местность, улицы и восточное расширение. `tools/states.py` обновляет справочник состояний из локального mojang-blocks.json. В сборке уже есть нужный небольшой справочник.
* `art/source` содержит рецепты геометрии, фактур и скинов. Модули fauna, relief и keepers задают обитателей и носимую геометрию, workshop добавляет каменный и лесной декор. Внешние модели не загружаются. Версия и UUID в src/content.py и src/worldgen/bedrock.py. При обновлении сохраняйте UUID, увеличивайте версии согласованно, не переиспользуйте индексы жителей для других лиц. Перенос правок игрока между отдельными выпусками мира пока не реализован.
* `make check` читает упакованный мир независимо от генератора. Затем сравнивает содержимое MCADDON с двумя встроенными пакетами, проверяет MCPACK, строит срезы и карту, выполняет тесты сценариев с имитацией API и статическую проверку JS по официальным типам.
* `make render` после проверки использует Blender 4.3.2 в фоновом режиме. Сцены строятся из build/decoded.npz. Для индивидуального вида используйте `blender -b -t 2 -P tools/scene.py -- home`.

Для испытаний нужен отдельный, чистый каталог [официального Linux BDS](https://www.minecraft.net/bedrockdedicatedserver/bin-linux/bedrock-server-1.26.70.3.zip), распакованного по его условиям. В репозитории сервер не распространяется. Подставьте путь к каталогу вместо /path/to/bds.

```sh
make proof
python tests/server.py /path/to/bds build/proof/*.mcworld
make server BDS=/path/to/bds
```

Тест создаёт изолированную копию, использует порты 28752 и 28753, выключает обнаружение по LAN и оставляет список допущенных игроков пустым. Для загрузки точек в этой копии временно создаются ticking areas, а для проверки предметов изменяется бочка в кухне. В выдаваемом архиве этих тестовых изменений нет. Два запуска используют одно сохранение без изменения кода пакетов. Третий запуск добавляет в одноразовую копию tests/probe.js и координаты из build/decoded.npz и build/route.json. Запускайте make check перед make server. Журналы находятся в docs/checks/bds-0.4.0-*.txt. В диагностическом режиме зафиксировано перемещение NPC, сравниваются ID блоков над и под точками пути, целевые позиции комнат, остановки, записи о жителях и бочка. Проверяются также направления ступеней, все восемь мостов в кронах, обход, освещённость и поведение панцирника при появлении метки на тестовой цели. Тест использует сообщения console.warn с префиксом PROBE. Тестовые сущности отсутствуют в опубликованном мире.

Для проверки конкретного выпуска скопируйте содержимое releases/0.4.0 в пустую dist, затем выполните `make check` и `make server BDS=/path/to/bds`. Сохраните соседний каталог releases/0.3.0 для сравнения реестров, UUID, ресурсов и чанков. Программы tests/world.py и tests/west.py читают реальные данные из архивов. tools/section.py строит разрез и планы из декодированной базы, tools/map.py выводит обзор и срезы комнат.

`make outfits` строит старые проекции из опубликованного 0.2.0 и восточных жителей из 0.3.0 и южных из dist. Для одной новой таблицы используйте `python tools/outfits.py --south`. Инструменты tests/skins.py и tools/portraits.py оставлены для воспроизведения сравнения 0.1.0 с 0.2.0. В 0.4.0 обновлена версия manifest скинов, совпадение остальных файлов проверяет tests/packs.py. Скрипт art/source/tailor.py хранит исходник рисунков.

**English.** Use the shell commands above from the project root. `make build` writes fresh packages to dist. `make check` validates the archive, runs the route and script tests, and draws the map. The optional official server and Blender are separate development tools. Never point the server test at a live server installation. The public 0.4.0 binaries are pinned under releases/0.4.0. World upgrades create separate imports and do not migrate player edits.

## Юг в 0.4.0

В `src/worldgen/south.py` указаны границы участков, схема лесных троп и переправ. `riddermark.py` строит посад и террасы. `towers.py` добавляет Вестфолд, пещеры, кольцевую стену и башни. При записи генератор пропускает чанки вне четырёх контуров. Старые импорты хранятся отдельно. Для воспроизведения промежуточного этапа есть [точная ревизия 0.3.1](https://github.com/elcin31/lord-of-the-rings/tree/9cba3caacdad697a96fb555c7d9ac5738d2154b1).

После `tests/world.py` остаются декодированные блоки, все маршруты и состояния ступеней. `tools/westfold.py` строит Map.png и Towers.png. Вторая часть `make server` использует порты 28764 и 28765. Она открывает чистую инструментированную копию для дальних переходов и отдельную неизменённую для заселения. Затем перезапускает вторую с проверочным скриптом, по очереди загружая районы. Результаты записываются в docs/checks/south-0.4.0-*.txt. Прогоны не изменяют распространяемые файлы. Контроль уже скачанных архивов без пересборки из корня проекта доступен командами

```sh
DIR=releases/0.4.0
WORLD="$DIR/MiddleEarth-0.4.0.mcworld"
mkdir -p build
(cd "$DIR" && sha256sum -c SHA256SUMS)
python tests/packs.py "$DIR"
python tests/world.py "$WORLD"
python tests/west.py "$WORLD"
node tests/gameplay.mjs
npm run check
python tests/server.py /path/to/bds "$WORLD"
python tests/frontier.py /path/to/bds "$WORLD"
```

Для попарного сравнения стыка выполните `python tools/seam.py` после декодирования 0.4.0. Программа дополнительно прочитает прежний MCWORLD из releases/0.3.0.
