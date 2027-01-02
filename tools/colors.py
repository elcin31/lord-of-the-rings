"""Diagnostic palette, independent of client textures."""
D={'grass_block':'89ab49','oak_leaves':'548332','dark_oak_leaves':'325834','azalea_leaves':'527435','birch_leaves':'89ae38',
   'cherry_leaves':'eb9aab','azalea_leaves_flowered':'79934a','grass_path':'c9aa67','short_grass':'82a441',
   'water':'448eac','gravel':'b6aea4','coarse_dirt':'ab7e4f','dirt':'846041','sand':'e9d294','stone':'8f9089','andesite':'abaca0',
   'yellow_stained_glass':'ffc261','glass':'9bcede','greenwood':'226745','star_tile':'d29e4a',
   'white_terracotta':'ebd3b5','light_gray_terracotta':'b4a68f','yellow_terracotta':'c88747','calcite':'eee9df',
   'oak_log':'624226','stripped_oak_log':'c48951','stripped_dark_oak_log':'563523','stripped_spruce_log':'846045',
   'spruce_log':'493121','dark_oak_log':'34241a','stone_bricks':'9c988e','mossy_stone_bricks':'858669','mossy_cobblestone':'8a9066',
   'cobblestone':'96968c','wheat':'e7bc49','farmland':'704628','hay_block':'d4a538','brick_block':'a25439',
   'lantern':'ffbf4d','campfire':'f89b35','hearth':'f78332','bookshelf':'824e2b','bed':'b03a31','barrel':'906135',
   'oak_planks':'b8874e','spruce_planks':'946338','birch_planks':'d5b672','mangrove_planks':'913f2e','dark_oak_planks':'512d1d',
   'spruce_door':'61422c','warped_door':'277665','birch_log':'d5d9c2','cherry_log':'663529','pie_table':'d89848',
   'herbs':'699339','tea_table':'daaf84','pottery':'49818a','millstone':'7b8b92','runner':'48522d','ottoman':'9b333d','planter':'8c6935',
   'cornflower':'5080f9','dandelion':'ffcf46','allium':'bb71de','oxeye_daisy':'fff7cf','red_tulip':'e8352a','pink_tulip':'fd92c9',
   'azure_bluet':'ffffff','poppy':'e53939','anvil':'484142','smoker':'534944','blast_furnace':'656768','cake':'ffe0cf',
   'acacia_stairs':'b55a34','spruce_stairs':'885c39','dark_oak_stairs':'4a2f21','oak_stairs':'b48350','spruce_slab':'88603a'}
for k,c in dict(red='a92d32',yellow='e6a739',cyan='2b8284',green='516b2f',blue='3d528a',white='f4ead6',brown='754834',magenta='99446d').items():
    for suffix in ('_wool','_carpet'):D[k+suffix]=c
def color(key):return D.get(key,'885632')
D.update(moss_block='719337',campfire='dd9334')
D.update(dark_prismarine='305a56',oxidized_cut_copper='348c83',polished_diorite='d5d3c4',snow='f1f5ff',
    white_stained_glass='c1ded8',prismarine_bricks='5ea598',quartz_block='f6f1dc',quartz_pillar='eee6ca',
    dark_prismarine_stairs='2b5551',quartz_stairs='f5eede',oxidized_cut_copper_stairs='398d81',
    birch_door='e5c688',wisteria='ad76ca',capital='e8d6a8',flute='ece2c3',baluster='f7e4c4',
    reading_desk='b58b51',starwheel='e4b243',velvet='1b5549',pendant='edc87e',larder='996034',rosette='cc9b45')
D.update(tuff='656963',sea_lantern='c4ecdc',gold_block='e5b34d',stripped_birch_log='ceb78d',deepslate_bricks='5a565f')
D.update(mallorn='d89b2a',honey_leaf='b96818',sun_leaf='ffd057',iron_flute='524e48',iron_crown='a67c37',
    polished_deepslate='444854',khazad='76633d',star_gate='96e7ff',vein='2698bc',stripped_birch_log='d2b579',
    gem_crate='996439',dwarf_lamp='f7af3b',sconce='fdef94',harp='bc8a45',tool_rack='95776d',
    stone_brick_stairs='918f8e',birch_stairs='e3c88a',cherry_planks='c8876e',leaf_rail='dec46c',leaf_couch='85973c',
    ledger='859488',blackstone='272535')
D.update(sun_pillar='996335',horse_tile='c6b573',bower_lamp='f2c874',polished_andesite='908b8a',
    hay_block='dea334',yellow_terracotta='bc7724',dark_oak_log='472b1a',green_wool='335f35',
    stripped_spruce_log='814e27',green_carpet='426b3b',campfire='fb9634',orange_stained_glass='c74f10')
D.update(silver_bough='1d3454',beacon_lamp='f7da8d',quartz_pillar='eee6ce',white_stained_glass='c1dbeb')
D.update(obsidian='251828',magma='d3420d',lava='ff5405',netherrack='612a28',basalt='38333d',red_nether_brick='7c211d',
    tongs='af4023',coal_cage='ff8b38',lime_stained_glass='90f798',dark_oak_door='532f1a')
D.update(fen_tile='52d6a5',fen_light='84ffbf',lime_stained_glass='92e4ab',obsidian='171422')
