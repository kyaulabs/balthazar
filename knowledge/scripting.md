# MajorMUD Scripting & Hot Spots

## Level-by-Level by Class Group

### Witchunter / Warrior / Paladin / Cleric / Ranger / Warlock
- 15-19: Slime Beast, Dark Caverns, Kobolds, Orc Mansion, Ancient Crypt, Rhudaur, Shadowfist, Cave Worm, Gnoll Encampment
- 20-25: Wooden Passages, Crater, Small Pyramid, Orc Barracks
- 26-30: Frozen Caverns, ShadowFist Temple, Quaggoths, Lava Fields
- 31-35: Dark Elf City, Black Fortress, Stone Elementals, Sandbar, Salamanders
- 36-40: Stone Elementals, Old Dragons, Dark Elf Soldiers, Redstone Tunnels
- 41-45: Stone Elementals, Sandbar, Mithril Mines, Dark Elf Soldiers, Red Dragons
- 45-55: Any Dragons, Mithril Mines, Duergars, Royal Guards, Crimson Fortress, Oasis
- 55+: Barren Hills, Stone Giants, Ancient Galleon, Storm Giants, Dragons, Storm Mountain, White Forest, Volcano, New Worms, Webbed Lair

### Priest / Missionary
- 12-17: Slums, Cave Worm, Slime Beast, Dark Caverns, Graveyard
- 18-25: Ancient Crypt, Marble Tomb
- 26-30: Gnoll Encampment, Wooden Passages, Small Pyramid
- 31-35: Icy Tunnel, Quaggoths, Stone Elementals, Nanatis
- 36-40: Mithril Mines, Wyverns, Dark-Elf Royals (minus 6 regen)
- 41-46: Duergars, Red Dragons, Sandbar, Wererats
- 50-55: Galleon, Green Dragons, Duergars, Taslois
- 56+: Galleon, Barren Hills, Stone Giants, Storm Giants
Note: Priests are hard to script solo.

### Ninja / Thief / Bard / Gypsy / Mystic
- 12-15: Cave Worms, Slums, Slimy Sewers, Graveyard
- 16-19: Kobolds, Dark Caverns, Orc Mansion, Ancient Crypt, Slime Beast
- 20-30: Gnoll Encampment, Frozen Caverns, Minos, Small Pyramid, Orc Barracks
- 31-35: ShadowFist Temple, Quaggoths, Dark-Elf City
- 36-40: Salamanders, Stone Elementals
- 41-50: Mithril Mines, Royal Guards, Red Dragons, Duergars
- 51-55: Green Dragons, Sandbar, Ancient Galleon
- 55+: Any Dragons, Barren Hills, Stone Giants, Storm Giants, White Forest

### Mage / Druid
- 12-16: Cave Worms, Dark Caverns, Orc Mansion
- 17-20: Orc Mansion, Kobolds, Dark Caverns
- 21-25: Gnoll Encampment, Orc Mansion, Dark Cavern, Wooden Passages, Elder Grove
- 26-30: Labyrinth, Small Pyramid, Orc Barracks
- 31-40: Quaggoths, Frozen Caverns, Shadow Fist Temple, Sandbar, Salamanders
- 41-45: Mithril Mines, Oasis, Limestone Tunnels, Royal Guards, Dragons, Saracens
- 45+: Royals, Saracens, Massive Web

## Hot Spots (Optimal Areas)

### New Haven (Level 1-5)
Requirements: None. Use healer for "buy healing" rather than resting. Stack to level 4-5.

### Cave Worm - Instant Regen (Level 6-15)
Requirements: Light source if no night vision. 100 exp/kill, max 72k/hr. Located in Silvermere Sewers. Roam west and east only, rest east.

### Slime Beast - Instant Regen (Level 15-25)
Requirements: Gate toll (5 gold). 250 exp/kill, max 216k/hr. Located in Darkwood Forest near Thrag. Roam NW/SE only, rest SE.

### Rhudaur (Mid levels, Evil aligned)
Requirements: Evil alignment, black serpent key. Non-hostile dark monks. Good for cash.

### Shadowfist Temple (Mid levels, Evil aligned)
Requirements: Evil alignment, black serpent key, skeleton key. Attack order: dark apprentice (high) > dark monk (normal) > dark mystic (low).

### Salamanders
Requirements: magma amulet or phoenix feather. ~300k/hr without efreeti, ~450k/hr with efreeti.

### Small Pyramid
Requirements: waterskin or sunstone wristband, be "Blooded". Ask Nekojin Elder for access, bring Saracen head to guard sergeant. Stronghold guards are non-hostile to all.

### Mithril Mines
Requirements: Magic-2+ weapon, mine pass. Watch for Winged Demon stuns and Brain Eaters. Set dwarf warriors to low attack priority.

### Duergars (Mid 30s to late 40s, Evil aligned)
Requirements: Evil alignment (180+), poison protection, gold signet ring (3rd evil quest). Up to 800k/hr. Correct attack order: Captain=Friend, Warrior=high/first. Do NOT attack Duergar Lord until confident.

### Dragons
- Red Dragons: Level 40+, need magma amulet or phoenix feather. No fire weapons/spells.
- Blue Dragons: Level 55+, south of Scorching Desert. 1mil+/hr.
- Green Dragons: Need torch or poison resistance. 1mil+/hr.
- Black Dragons: Level 40+, need swamp boots. Located in Misty Swamp.
- White Dragons: Level 30+ Druid/Ranger, need glass key. ~700k/hr.

### Stone Giants (Evil aligned)
Requirements: Evil alignment, rope and grapple. Setup: Commander=FRIEND, Giants=HIGH, Shamans=NORMAL, War Dogs=LOW.

### Storm Giants (Neutral+)
Requirements: Neutral or higher, rope and grapple. Avoid King and Commander. Not recommended on 1.11K+.

## Room Scripting (Mages/Druids)
For level 30+: Use room spells (spir/quak/atem/esto/hsto) to clear rooms. High mana regen needed. Use mana flux (mages) or nature tap (druids) for regen. Nuke if >3 enemies, combat spell for remainder.
- 20+: Rhudaur, Orc Barracks
- 30+: Saracens, Small Pyramid, Magma Men
- 40+: Royal Guards, Saracens with Leaders
- 50+: War dog Pen, Royals, Zealots, Massive Web
- 55+: Rakshashas

## Area Max Experience (per character, per hour)
- Storm Fortress (no bosses): 4,100k
- Stone Encampment (no chieftain): 3,400k
- Rakshasha: 2,700k
- Cracked Tunnels (worms, no black worms): 2,100k
- Crimson Fortress: 2,000k
- Storm Mountain (top third): 2,000k
- Hill Giant Fort with chief: 1,800k
- White Forest: 1,700k
- Tasloi (including bosses): 1,500k
- Green Dragons (inner loop): 1,400k (3 chars)
- Barren Hills (no hill giant fort): 1,300k
- Blue Dragons: 1,200k (2 chars)
- Ancient Galleon (with boss): 1,200k
- Black Dragons: 1,100k
- White Dragons (no boss): 1,100k
- Red Dragons: 1,000k
- Duergars (with Lord): 975k
- Volcano: 840k
- Saracens (entrance hall): 605k
- Sandbar with King Crab: 520k
- Mithril Mines: 500k
- Salamanders (with efreeti): 400k
- White Corridor (black diamonds): 400k
- Shadowfist: 185k
- Slime Beast Regen: 180k
- Rhudaur (money changer loop): 128k
- Cave Worm Regen: 75k
- Graveyard: 25k

## Tips
- Resting does NOT boost mana regen without Meditate ability
- If auto-sneaking interrupts resting, set "Rest if below" mana to 0
- Be minimalist on mana usage at lower levels
