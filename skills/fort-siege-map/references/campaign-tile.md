# From a custom tile to a campaign siege map

This file covers how a custom city tile becomes a siege map of the campaign: which tile the game takes at a city, `tile_upgrades.xml`, the campaign battle terrain `main_attila_map`, tile edges, the horizon, tile attributes, the list of target cities and the author's decisions on tiles. It comes from the re-reading of the working conversation of 22 to 30 November 2026. **Nothing in it was tried in game or exported by us: it rests on a community guide, on the documentation of the Attila Toolkit and of WCE, and on file readings. Only a line tagged `[in game]` would have been seen in a battle, and there is none.** Evidence tags: `[in game]` seen by the author in a battle; `[seen in TEd]` seen by the author in an editor (TEd or WCE) or on a render; `[code]` the game's code as documented by the authors of WCE; `[WCE]` behaviour of the WCE tool itself, read in its source; `[measured]` read in files; `[doc]` read in a guide or a tool's documentation, not tried by us; `[web]` historical or web research; `[hypothesis]` deduction, not tested; `[author's decision]`; `[working rule]` a choice of the assistant that the author did not state; `[open]` not known.

## 1. The goal, and the author's decisions on tiles

- The final goal is a SIEGE MAP OF THE CAMPAIGN of MK1212, not a stand-alone battlefield, and the horizon must match the edge of the map ("je ne peux l'exporter qu'en battlefield et pas comme une siege map de la carte de campagne de mk1212"). `[author's decision]`
- No vanilla city is replaced: the cities are custom and unique ("ce sot des villes custom, uniques"). The vanilla tile files stay intact. `[author's decision]`
- Each city is a unique tile that changes with the culture of its owner: crusader (Templar flags) or Muslim (more mosques, Christian buildings destroyed) ("chacune des ces villes sera une tuile unique qui peut changer en fonction de la cultture"). `[author's decision]`
- Scope of the mod: 13th to 15th century ("on couvre le moyen age du 13eme siecle au 15eme"). `[author's decision]`
- A variant of a building (for example hoardings) is a separate piece; the choice between variants is made in the tile, by culture or by level. `[author's decision]`
- A forewall and a ditch belong to the siege map, not to the wall piece. `[working rule]`

## 2. Why the export says "battlefield"

- The Assembly Kit always exports a custom tile in the tile set `assembly_kit`, variation `battlefield`, with its own tile database `_ak_bf_tile_database`. It is the normal starting point of a campaign city too, not a mistake of the author. `[doc]`
- In campaign the game does not load a stand-alone battle: it takes the battle terrain of the campaign map (`terrain\battles\main_attila_map`), where an 8 x 8 settlement tile, the "source" tile, stands at each city. The custom tile has to take the place of that source tile. `[doc]`
- The source of these two statements is the community guide `attila-custom-battle-map-guide.pdf` in the author's folder. `[doc]`

## 3. Which tile a city gets: `tile_upgrades.xml`

- The source tile is replaced according to the owner and the level of the city. The game looks for a row for that source tile in the groups of `tile_upgrades.xml`, in this order: `level<N>_<subculture>`, `level<N>_<culture>`, `<subculture>`, `<culture>`, then escalation, encampment and farm (Attila Toolkit, skill `attila-tile-upgrades`). `[doc]`
- N = ceil(level x 0.5) for a province capital (levels 1 and 2 give 1, levels 3 and 4 give 2) and ceil(level x 0.33) for another city. The two factors are hard-coded. `[doc]`
- Vanilla naming convention: `minor` = no walls, `small` and `medium` = walled. `[doc]`
- The choice follows the culture or sub-culture of the owner, and the level. Two versions of a city are therefore possible by OWNER; a choice by faction is not in the verified rules, and a change by date would need another mechanism, not verified. `[hypothesis]`
- Sub-cultures read in MK1212 (heuristic reading of `factions_tables`, to be confirmed in RPFM): `att_sub_cult_roman_east` = Jerusalem, Antioch, Hospitallers, Latin Empire, and also Nicaea and Armenia; `roman_west` = Venice, Genoa, Sicily, Teutonic Order; `eastern_desert` = Ayyubids, Mamluks; `eastern_sassanid` = Abbasids, Ottomans, Seljuks, Zengids. `[measured]`
- Consequences: a crusader and a Muslim Jerusalem are possible, and the rows must exist in BOTH Muslim sub-cultures (`eastern_desert` and `eastern_sassanid`). Latin against Byzantine cannot be told apart: a Jerusalem taken by Nicaea would keep the Templar flags. `[hypothesis]`
- One variation is needed per level and per version: `small` and `medium` x crusader and Muslim = 4 variations. `[hypothesis]`
- That free variation names such as `crusader_medium` are accepted is a guess drawn from the variation `large` used by the mod Custom cities; to check in game. `[hypothesis]`

## 4. Giving ONE city its own tile

- Three ways are known. (A) Replace the vanilla tile file: every city that uses that layout changes. (B) Rows in `tile_upgrades.xml`: the choice is by culture, not by city. (C) Put a unique source tile at the place of the city in `main_attila_map`, through `explicit_tiles.txt` or through WCE's Terrain tool, then add the `tile_upgrades.xml` rows for the levels. The guide marks (C) "advanced" and unconfirmed. `[doc]`
- For a unique Jerusalem the source tile at its place has to change, so way (C). `[hypothesis]`
- Format of a line of `explicit_tiles.txt`: `x,y,tile path,rotation`. Vanilla uses this file for the sections of Hadrian's Wall. `[measured]`
- A city whose vanilla source tile is already unique (Baghdad, Constantinople) needs only `tile_upgrades.xml` rows that point to the custom tile: no change of the campaign terrain. The vanilla file stays intact; the first idea of replacing it was withdrawn. `[hypothesis]`
- Planned test for Jerusalem, never made in this period: in WCE's Terrain tool add `assembly_kit\jerusalem` at origin (1210, 988) of `main_attila_map`; run "refill"; check that it takes the place of `eastern_city_b\minor` at Jerusalem only; choose the rotation; then write the `tile_upgrades.xml` rows. It is not known whether an explicit tile goes before the city tile placed automatically, nor whether it then goes through `tile_upgrades`. `[open]`
- `add_custom_battlefield` (Lua) is not a shortcut. Vanilla replaces the map with it only in fully scripted battles (complete XML, fixed armies, "dumped" campaign); otherwise it only adds a script to the normal battle. It serves to script a siege, not to put a siege map in the campaign. `[measured]`

## 5. Precedents and other mods

- The Workshop mod "Custom cities beta" (3010246623) is a real precedent: it ships its own `terrain\battles\main_attila_map\tile_map.tiles` (116 MB) with its `assembly_kit\...\battlefield` tiles placed at the cities, and a `tile_upgrades.xml` that makes them evolve (`european capital with river 1` -> `london large`). `[measured]`
- The Acre submod is not a precedent: it is a stand-alone battlefield with nothing that ties it to the campaign. `[measured]`
- MK1212 ships neither `tile_upgrades.xml` nor `terrain\battles\main_attila_map`: it uses the vanilla battle terrain of the campaign. It uses the vanilla culture keys (`att_cult_*`, `att_sub_cult_*`, plus `mk_sub_cult_eastern_turcopersian`) and ships the campaign map and the startpos. `[measured]`
- The author's campaign map and Custom cities would both replace `main_attila_map\tile_map.tiles`. Only one of the two packs wins: merge them or choose. `[hypothesis]`
- Re-exporting `main_attila_map` places every tile of the campaign again, and the fill made by BOB from the kit matches the game's own file at about 72 % only (figure of the authors of WCE). `[doc]`
- So a re-export would change every campaign battle a little. `[hypothesis]`

## 6. Jerusalem in the campaign

- Region `att_reg_palaestinea_aelia_capitolina`; campaign position about (405.25 ; 172.29); cells x 1209 to 1218 and y 987 to 996 of the 2032 x 1437 grid. `[measured]`
- Method of that position: the 186 settlements of the startpos were matched one to one with the 186 `settlement_standard` rectangles of `locations.blm`, median error 3 cells. `[measured]`
- Vanilla source tile: `settlement_eastern_cities\eastern_city_b\minor`, origin (1210, 988). The author confirmed in WCE's Terrain tool that this tile is the one shown at Jerusalem. `[seen in TEd]`
- The same tile serves Viminacium, Trimontium, Melitene, Synnada and Oxyrhynchus (Oxyrhynchus is Cairo in MK1212): replacing the file would change them all. `[measured]`
- With the vanilla upgrades Jerusalem stays without walls, then becomes `small` at level 2, and never `medium`. `[measured]`

## 7. Edges of the tile and horizon

- In battle the ground is the low-frequency relief (LF) of the campaign map plus the relief of the tile. At export the heights of the tile are brought back to 0 over the last 64 metres of each land edge, so that the edge sits on the LF and two neighbouring tiles agree. Whatever relief is sculpted in that strip is lost (WCE doc `docs/re/battle_maps.md`, measured on exports by its authors). `[doc]`
- In campaign there is no horizon to build in the tile: it comes from the LF of `main_attila_map` and from the neighbouring tiles. `[doc]`
- For a stand-alone battle, an idea never tested: replace its `lf_heights.tif` by the part of the `lf_heights.tif` of `main_attila_map` that surrounds Jerusalem. `[hypothesis]`
- What the game draws where neither the tile nor its neighbours cover the ground (the outfield, the "far maps") is not known, even to the authors of WCE. `[open]`

## 8. Tile attributes and checklist of a walled campaign city

- A city tile is 8 x 8 cells. The author's Jerusalem tile is 8 x 8 (variations `medium` and `battlefield`, as of 28 November 2026). `[measured]`
- That tile was marked `random_rotatable='true'` as of 28 November 2026 (check the current files). `[measured]`
- Set `random_rotatable` to `false`: otherwise the game may turn the tile and the gates end up on the wrong side. `[hypothesis]`
- Barricades and rubble that appear during a siege go on layers exported as `Escalation 1`, `Escalation 2` and `Escalation 3`. The trigger is in `campaign_variables` (for example level 1 when the total health of the walls is under 80). `[doc]`
- Checklist of the guide for a walled campaign city: 8 x 8 tile and the `random_rotatable` choice; building keys with the right category; ONE consistent wall height, 8 m or 15 m; walls `ai_breachable` and `dockable`; ladder and siege-tower test; gates linked to capture points; a central victory point; siege-AI graph; formation zones on the ramparts; separators; deployment zones; no-go; civilians; escalation layers; export, tile database, `tile_upgrades.xml`; a test at each level, in attack and in defence. `[doc]`

## 9. WCE tools for this work (never tried by us)

- WCE 0.0.2 has a Terrain tool, on by default although its README does not say so. It opens `main_attila_map`, edits the LF, the layers of `tile_map.png` and `explicit_tiles.txt`, places the tiles again and exports `terrain_main_attila_map.pack`. The launch of that pack in game was never tested by its author. `[doc]`
- The Tile tool has "Map context", which shows the tile among its real neighbours, and can launch a battle with chosen tile upgrades and escalation levels. `[doc]`
- The Terry of Attila crashes at launch; WCE's Terrain tool replaces it. `[doc]`
- "Generate SiegeAI" creates in one click: the street graph, the wall edges, the perimeter, the deployment zones, the `EFP_LOW_WALL` zones on the ramparts and the separators. Slopes above 30 degrees become no-go by themselves, a behaviour added after a crash on a hill city. State given by its authors: done, except the in-game tests. `[doc]`

## 10. The target cities

- Cities asked for by the author: Jerusalem, Acre, Tripoli, Aleppo, Krak des Chevaliers, Antioch, Baghdad, Cairo, Constantinople (Latin AND Ottoman), Damascus, Famagusta, Kerak, Malta (Hospitaller), Masyaf, Mecca, Rhodes (Hospitaller), then Venice, playable on foot or by landing. `[author's decision]`
- "Tripoli" means Tripoli of the Holy Land, which MK1212 has not added ("tripoli de la terre sainte mais mk1212 ne l'a pas encore ajouté"). `[author's decision]`
- He would like to add Masyaf, Kerak and Krak to the campaign map if the number of regions allows it. `[author's decision]`
- Vanilla source tile already unique: Baghdad (`sassanid_city_ctesiphon`) and Constantinople (`eastern_port_constantinople`). `[measured]`
- Source tile shared, so a unique source tile is needed: Jerusalem and Cairo have the same one; so have Acre and Rhodes; so have Aleppo and Damascus; Antioch, Famagusta and Mecca share theirs too; Venice shares its tile with 10 cities. `[measured]`
- No settlement in MK1212: Krak des Chevaliers, Kerak, Masyaf, Malta, and Tripoli of Lebanon. The "Tripoli" of MK1212 is the Libyan one (`tripolitana_leptis_magna`). `[measured]`
- Ways named for a place without a settlement (Krak, Kerak, Masyaf, Malta), none tested: a stand-alone battle; the tile of a nearby settlement (Homs is the nearest to Krak and Masyaf); or real new regions, which needs `map_data.esf` and a new startpos. `[hypothesis]`
- No tool of the author's folder edits `map_data.esf`, and WCE excludes it. The startpos generation of RPFM was not enabled for Attila (about 90 % of the fields matched), as of 28 November 2026. `[doc]`
- Without a new region, a castle's tile could be put at its real place in the campaign battle terrain; battles there would be open-field battles at its foot, NOT sieges. Never tested. `[hypothesis]`
- Venice: the campaign terrain already has port zones there, so port battles are launched there. `[measured]`
- What the engine accepts for a city on water (canals, bridges, water depth, landing inside the city, unit paths) is documented nowhere in what was read. Test it early, before any modelling. `[open]`
- Settlement counts: vanilla and MK1212 have exactly 186 settlements; the startpos of The Dawnless Days has 156 regions, all with a settlement, and its map holds 50 more land regions absent from the startpos (206). So 186 is not a limit on the regions of a map; nothing read proves or excludes a limit on settlements. `[measured]`

## 11. History that decides which version of a city is right

- Jerusalem: walls refortified by Saladin (about 1191-1192) and between 1202 and 1212 with large towers (inscription of al-Mu'azzam 'Isa, 1212); dismantled from 1219, more in 1220 and 1227; a brief repair in 1243; then about 320 years without a city wall, while the citadel stays strong (strengthened in 1310, a debated point). Sources: Israel Museum, Israel Antiquities Authority, Wikipedia for 1243; several read through search extracts only. `[web]`
- So a walled Jerusalem is right for 1212-1219 only, the very start of MK1212, and `tile_upgrades.xml` cannot switch by date. `[hypothesis]`
- The visible walls of Jerusalem, with their crenels, the Jaffa Gate and the Damascus Gate, are Ottoman (16th century), so out of the period. `[web]`
- Many of the 187 reference images of `Inspi\Jerusalem` show these out-of-period walls (judgement of the assistant, not a count). `[hypothesis]`
- Malta: the Hospitallers settle there only in the 16th century, outside the period (stated without a source). Whether Malta stays in the scope was asked and not answered. `[open]`
