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

`make build` создаёт новую базу во временной папке под build, пересобирает изображения, JSON, маршрут и пакеты, обновляет реестры и три файла в dist. Никакое сохранение Minecraft не открывается. Фиксированный seed 30180912 задаёт рельеф, посадки и мебель. Внутренние таблицы LevelDB могут отличаться при повторном сжатии. Для контроля опубликованных файлов запускайте `sha256sum -c SHA256SUMS` в releases/0.1.0. Для проверки новой сборки используйте её собственные суммы и декодирование чанков.

* `src/worldgen/bedrock.py` кодирует little-endian NBT, StorageVersion 10, запись чанка 42, секции 9 с палитрами и 24 слоями 3D-биомов. Часть о назначении мира содержится в level.dat. Реальные блоки, высоты, биомы и блок-сущности записываются в db.
* `layout.py`, `houses.py`, `land.py`, `outdoors.py`, `weather.py` определяют участки, архитектуру, местность, улицы и восточное расширение. `tools/states.py` обновляет справочник состояний из локального mojang-blocks.json. В сборке уже есть нужный небольшой справочник.
* `art/source` содержит рецепты геометрии, фактур и скинов. fauna импортирует residents и строит обе группы. Внешние модели не загружаются. Версия и UUID в src/content.py и src/worldgen/bedrock.py. При обновлении сохраняйте UUID, увеличивайте версии согласованно, не переиспользуйте индексы жителей для других лиц. Перенос правок игрока между отдельными выпусками мира пока не реализован.
* `make check` читает упакованный мир независимо от генератора. Затем сравнивает содержимое MCADDON с двумя встроенными пакетами, проверяет MCPACK, строит срезы и карту, выполняет тесты сценариев с имитацией API и статическую проверку JS по официальным типам.
* `make render` после проверки использует Blender 4.3.2 в фоновом режиме. Сцены строятся из build/decoded.npz. Для индивидуального вида используйте `blender -b -t 2 -P tools/scene.py -- home`.

Для испытаний нужен отдельный, чистый каталог [официального Linux BDS](https://www.minecraft.net/bedrockdedicatedserver/bin-linux/bedrock-server-1.26.70.3.zip), распакованного по его условиям. В репозитории сервер не распространяется. Подставьте путь к каталогу вместо /path/to/bds.

```sh
make proof
python tests/server.py /path/to/bds build/proof/*.mcworld
make server BDS=/path/to/bds
```

Тест создаёт изолированную копию, использует порты 28752 и 28753, выключает обнаружение по LAN и оставляет список допущенных игроков пустым. Для загрузки точек в этой копии временно создаются ticking areas, а для проверки предметов изменяется бочка в кухне. В выдаваемом архиве этих тестовых изменений нет. Два запуска используют одно сохранение. Выдержки журнала сохраняются в docs/checks/bds-0.txt и bds-1.txt.

**English.** Use the shell commands above from the project root. `make build` writes fresh packages to dist. `make check` validates the archive, runs the route and script tests, and draws the map. The optional official server and Blender are separate development tools. Never point the server test at a live server installation. The public 0.1.0 binaries are pinned under releases/0.1.0. World upgrades create separate imports and do not migrate player edits.
