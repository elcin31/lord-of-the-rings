.PHONY: build check proof server render
build:
	python tools/build.py
proof:
	python tools/build.py --proof
check:
	python tests/world.py dist/MiddleEarth-0.5.0.mcworld
	python tests/west.py
	python tests/packs.py
	python tests/inherit.py dist/MiddleEarth-0.5.0.mcworld
	python tests/shadow.py dist/MiddleEarth-0.5.0.mcworld
	python tools/map.py
	python tools/eastroad.py
	python tools/phase_compare.py
	python tools/section.py
	node tests/gameplay.mjs
	npm run check
	cd dist && sha256sum --check SHA256SUMS
server:
	python tests/server.py "$(BDS)" dist/MiddleEarth-0.5.0.mcworld
	python tests/frontier.py "$(BDS)" dist/MiddleEarth-0.5.0.mcworld
render:
	for shot in bag home hall mill bree watch valley falls council library caradhras gate pillars forge bridge steps gold welcome canopy mead throne moot mark plains fort ward crystal orthanc study city anduin courtwhite thronewhite morannon udun foundry spire cone greenfire stairsdark cavern archive rim warroom quays sails; do blender -b -t 2 --python-exit-code 1 -P tools/scene.py -- $$shot >build/$$shot.log 2>&1 || exit 1; done
	blender -b -t 2 --python-exit-code 1 -P tools/export_previews.py
.PHONY: outfits
outfits:
	python tools/outfits.py
	python tools/outfits.py --east
	python tools/outfits.py --south
	python tools/outfits.py --shadow
