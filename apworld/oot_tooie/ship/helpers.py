"""Made by tools/ship_logic.py from Ship of Harkinian's source. Don't edit it by hand."""

from .expressions import And, Not, Or, pick, shared


class Helpers:
    @shared
    def CanUse(l, itemName):
        g, o = True, False
        g = And(g, l.HasItem(itemName))
        s1 = False
        if s1 or s1 is not None and itemName in ("RG_MAGIC_SINGLE",):
            s1 = True
            return Or(o, And(g, True))
        if s1 or s1 is not None and itemName in ("RG_DINS_FIRE", "RG_FARORES_WIND", "RG_NAYRUS_LOVE", "RG_LENS_OF_TRUTH",):
            s1 = True
            return Or(o, And(g, l.CanUse("RG_MAGIC_SINGLE")))
        if s1 or s1 is not None and itemName in ("RG_FIRE_ARROWS", "RG_ICE_ARROWS", "RG_LIGHT_ARROWS",):
            s1 = True
            return Or(o, And(g, And(l.CanUse("RG_MAGIC_SINGLE"), l.CanUse("RG_FAIRY_BOW"))))
        if s1 or s1 is not None and itemName in ("RG_FAIRY_BOW",):
            s1 = True
            return Or(o, And(g, l.IsAdult))
        if s1 or s1 is not None and itemName in ("RG_MEGATON_HAMMER",):
            s1 = True
            return Or(o, And(g, l.IsAdult))
        if s1 or s1 is not None and itemName in ("RG_IRON_BOOTS",):
            s1 = True
            return Or(o, And(g, l.IsAdult))
        if s1 or s1 is not None and itemName in ("RG_HOVER_BOOTS",):
            s1 = True
            return Or(o, And(g, l.IsAdult))
        if s1 or s1 is not None and itemName in ("RG_HOOKSHOT", "RG_LONGSHOT",):
            s1 = True
            return Or(o, And(g, l.IsAdult))
        if s1 or s1 is not None and itemName in ("RG_GORON_TUNIC",):
            s1 = True
            return Or(o, And(g, l.IsAdult))
        if s1 or s1 is not None and itemName in ("RG_ZORA_TUNIC",):
            s1 = True
            return Or(o, And(g, l.IsAdult))
        if s1 or s1 is not None and itemName in ("RG_MIRROR_SHIELD",):
            s1 = True
            return Or(o, And(g, l.IsAdult))
        if s1 or s1 is not None and itemName in ("RG_MASTER_SWORD",):
            s1 = True
            return Or(o, And(g, l.IsAdult))
        if s1 or s1 is not None and itemName in ("RG_GIANTS_KNIFE", "RG_BIGGORON_SWORD",):
            s1 = True
            return Or(o, And(g, l.IsAdult))
        if s1 or s1 is not None and itemName in ("RG_SILVER_GAUNTLETS", "RG_GOLDEN_GAUNTLETS", "RG_POCKET_EGG", "RG_COJIRO", "RG_ODD_MUSHROOM", "RG_ODD_POTION", "RG_POACHERS_SAW", "RG_BROKEN_SWORD", "RG_PRESCRIPTION", "RG_EYEBALL_FROG", "RG_EYEDROPS", "RG_CLAIM_CHECK",):
            s1 = True
            return Or(o, And(g, l.IsAdult))
        if s1 or s1 is not None and itemName in ("RG_FAIRY_SLINGSHOT",):
            s1 = True
            return Or(o, And(g, l.IsChild))
        if s1 or s1 is not None and itemName in ("RG_BOOMERANG",):
            s1 = True
            return Or(o, And(g, l.IsChild))
        if s1 or s1 is not None and itemName in ("RG_KOKIRI_SWORD",):
            s1 = True
            return Or(o, And(g, l.IsChild))
        if s1 or s1 is not None and itemName in ("RG_NUTS",):
            s1 = True
            return Or(o, And(g, l.Get("LOGIC_NUT_ACCESS")))
        if s1 or s1 is not None and itemName in ("RG_STICKS",):
            s1 = True
            return Or(o, And(g, And(l.IsChild, l.Get("LOGIC_STICK_ACCESS"))))
        if s1 or s1 is not None and itemName in ("RG_DEKU_SHIELD",):
            s1 = True
            return Or(o, And(g, l.IsChild))
        if s1 or s1 is not None and itemName in ("RG_PROGRESSIVE_BOMB_BAG", "RG_BOMB_BAG",):
            s1 = True
            return Or(o, And(g, True))
        if s1 or s1 is not None and itemName in ("RG_PROGRESSIVE_BOMBCHU_BAG", "RG_BOMBCHU_5", "RG_BOMBCHU_10", "RG_BOMBCHU_20",):
            s1 = True
            return Or(o, And(g, And(l.BombchuRefill(), l.BombchusEnabled())))
        if s1 or s1 is not None and itemName in ("RG_WEIRD_EGG", "RG_RUTOS_LETTER",):
            s1 = True
            return Or(o, And(g, l.IsChild))
        if s1 or s1 is not None and itemName in ("RG_MAGIC_BEAN",):
            s1 = True
            return Or(o, And(g, l.IsChild))
        if s1 or s1 is not None and itemName in ("RG_SKULL_MASK", "RG_MASK_OF_TRUTH",):
            s1 = True
            return Or(o, And(g, l.IsChild))
        if s1 or s1 is not None and itemName in ("RG_ZELDAS_LULLABY", "RG_EPONAS_SONG", "RG_PRELUDE_OF_LIGHT",):
            s1 = True
            return Or(o, And(g, And(l.HasItem("RG_FAIRY_OCARINA"), l.HasItem("RG_OCARINA_C_LEFT_BUTTON"), l.HasItem("RG_OCARINA_C_RIGHT_BUTTON"), l.HasItem("RG_OCARINA_C_UP_BUTTON"))))
        if s1 or s1 is not None and itemName in ("RG_SARIAS_SONG",):
            s1 = True
            return Or(o, And(g, And(l.HasItem("RG_FAIRY_OCARINA"), l.HasItem("RG_OCARINA_C_LEFT_BUTTON"), l.HasItem("RG_OCARINA_C_RIGHT_BUTTON"), l.HasItem("RG_OCARINA_C_DOWN_BUTTON"))))
        if s1 or s1 is not None and itemName in ("RG_SUNS_SONG",):
            s1 = True
            return Or(o, And(g, And(l.HasItem("RG_FAIRY_OCARINA"), l.HasItem("RG_OCARINA_C_RIGHT_BUTTON"), l.HasItem("RG_OCARINA_C_UP_BUTTON"), l.HasItem("RG_OCARINA_C_DOWN_BUTTON"))))
        if s1 or s1 is not None and itemName in ("RG_SONG_OF_TIME", "RG_BOLERO_OF_FIRE", "RG_REQUIEM_OF_SPIRIT",):
            s1 = True
            return Or(o, And(g, And(l.HasItem("RG_FAIRY_OCARINA"), l.HasItem("RG_OCARINA_A_BUTTON"), l.HasItem("RG_OCARINA_C_RIGHT_BUTTON"), l.HasItem("RG_OCARINA_C_DOWN_BUTTON"))))
        if s1 or s1 is not None and itemName in ("RG_SONG_OF_STORMS",):
            s1 = True
            return Or(o, And(g, And(l.HasItem("RG_FAIRY_OCARINA"), l.HasItem("RG_OCARINA_A_BUTTON"), l.HasItem("RG_OCARINA_C_UP_BUTTON"), l.HasItem("RG_OCARINA_C_DOWN_BUTTON"))))
        if s1 or s1 is not None and itemName in ("RG_MINUET_OF_FOREST",):
            s1 = True
            return Or(o, And(g, And(l.HasItem("RG_FAIRY_OCARINA"), l.HasItem("RG_OCARINA_A_BUTTON"), l.HasItem("RG_OCARINA_C_LEFT_BUTTON"), l.HasItem("RG_OCARINA_C_RIGHT_BUTTON"), l.HasItem("RG_OCARINA_C_UP_BUTTON"))))
        if s1 or s1 is not None and itemName in ("RG_SERENADE_OF_WATER", "RG_NOCTURNE_OF_SHADOW",):
            s1 = True
            return Or(o, And(g, And(l.HasItem("RG_FAIRY_OCARINA"), l.HasItem("RG_OCARINA_A_BUTTON"), l.HasItem("RG_OCARINA_C_LEFT_BUTTON"), l.HasItem("RG_OCARINA_C_RIGHT_BUTTON"), l.HasItem("RG_OCARINA_C_DOWN_BUTTON"))))
        if s1 or s1 is not None and itemName in ("RG_FISHING_POLE",):
            s1 = True
            return Or(o, And(g, l.HasItem("RG_CHILD_WALLET")))
        if s1 or s1 is not None and itemName in ("RG_CRAWL",):
            s1 = True
            return Or(o, And(g, l.IsChild))
        if s1 or s1 is not None and itemName in ("RG_BOTTLE_WITH_BUGS",):
            s1 = True
            return Or(o, And(g, l.Get("LOGIC_BUG_ACCESS")))
        if s1 or s1 is not None and itemName in ("RG_BOTTLE_WITH_FISH",):
            s1 = True
            return Or(o, And(g, l.Get("LOGIC_FISH_ACCESS")))
        if s1 or s1 is not None and itemName in ("RG_BOTTLE_WITH_BLUE_FIRE",):
            s1 = True
            return Or(o, And(g, l.Get("LOGIC_BLUE_FIRE_ACCESS")))
        if s1 or s1 is not None and itemName in ("RG_BOTTLE_WITH_FAIRY",):
            s1 = True
            return Or(o, And(g, l.Get("LOGIC_FAIRY_ACCESS")))
        if s1 is not None:
            s1 = True
            return Or(o, And(g, True))

    @shared
    def HasBossSoul(l, itemName):
        g, o = True, False
        o = Or(o, And(g, Not(l.opt("RSK_SHUFFLE_BOSS_SOULS"))))
        s1 = False
        if s1 or s1 is not None and itemName in ("RG_GOHMA_SOUL", "RG_KING_DODONGO_SOUL", "RG_BARINADE_SOUL", "RG_PHANTOM_GANON_SOUL", "RG_VOLVAGIA_SOUL", "RG_MORPHA_SOUL", "RG_BONGO_BONGO_SOUL", "RG_TWINROVA_SOUL",):
            s1 = True
            return Or(o, And(g, l.HasItem(itemName)))
        if s1 or s1 is not None and itemName in ("RG_GANON_SOUL",):
            s1 = True
            return Or(o, And(g, pick(l.opt("RSK_SHUFFLE_BOSS_SOULS", "RO_BOSS_SOULS_ON_PLUS_GANON"), l.HasItem("RG_GANON_SOUL"), True)))
        if s1 is not None:
            s1 = True
            return Or(o, And(g, False))

    @shared
    def CanOpenOverworldDoor(l, key):
        g, o = True, False
        o = Or(o, And(g, Not(l.opt("RSK_LOCK_OVERWORLD_DOORS"))))
        o = Or(o, And(g, l.HasItem("RG_SKELETON_KEY")))
        return Or(o, And(g, l.HasItem(key)))

    @shared
    def CanGroundJump(l, hasBombflower=False):
        return And(l.trick("RT_GROUND_JUMP"), l.CanStandingShield(), Or(l.CanUse("RG_BOMB_BAG"), And(hasBombflower, l.HasItem("RG_GORONS_BRACELET"))))

    @shared
    def CanGroundJumpslash(l, hasBombflower=False):
        return And(l.trick("RT_GROUND_JUMP_HARD"), l.CanStandingShield(), l.CanJumpslash(), Or(l.CanUse("RG_BOMB_BAG"), And(hasBombflower, l.HasItem("RG_GORONS_BRACELET"))))

    @shared
    def CanMiddairGroundJump(l, hasBombflower=False):
        return And(l.trick("RT_GROUND_JUMP_HARD"), l.CanStandingShield(), l.CanUse("RG_HOVER_BOOTS"), Or(l.CanUse("RG_BOMB_BAG"), And(hasBombflower, l.HasItem("RG_GORONS_BRACELET"))))

    @shared
    def CanOpenUnderwaterChest(l):
        return And(l.trick("RT_OPEN_UNDERWATER_CHEST"), l.CanUse("RG_IRON_BOOTS"), l.CanUse("RG_HOOKSHOT"), l.HasItem("RG_OPEN_CHEST"))

    @shared
    def CanKillEnemy(l, enemy, distance=0, wallOrFloor=True, quantity=1, timer=False, inWater=False):
        g, o = True, False
        killed = False
        s1 = False
        if s1 or s1 is not None and enemy in ("RE_GERUDO_GUARD", "RE_BREAK_ROOM_GUARD",):
            s1 = True
            return Or(o, And(g, False))
        if s1 or s1 is not None and enemy in ("RE_GOLD_SKULLTULA",):
            s1 = True
            s2 = False
            if s2 or s2 is not None and distance in (0,):
                s2 = True
                killed = l.CanUse("RG_MEGATON_HAMMER")
            if s2 or s2 is not None and distance in (1,):
                s2 = True
                killed = Or(killed, l.CanUse("RG_KOKIRI_SWORD"))
            if s2 or s2 is not None and distance in (2,):
                s2 = True
                killed = Or(killed, l.CanUse("RG_MASTER_SWORD"))
            if s2 or s2 is not None and distance in (3,):
                s2 = True
                killed = Or(killed, l.CanUse("RG_BIGGORON_SWORD"), l.CanUse("RG_STICKS"))
            if s2 or s2 is not None and distance in (4,):
                s2 = True
                killed = Or(killed, l.CanUse("RG_BOMB_BAG"))
            if s2 or s2 is not None and distance in (5,):
                s2 = True
                killed = Or(killed, l.CanUse("RG_BOOMERANG"), l.CanUse("RG_DINS_FIRE"))
            if s2 or s2 is not None and distance in (6,):
                s2 = True
                killed = Or(killed, l.CanUse("RG_HOOKSHOT"))
            if s2 or s2 is not None and distance in (7,):
                s2 = True
                killed = Or(killed, l.CanUse("RG_LONGSHOT"), And(wallOrFloor, l.CanUse("RG_BOMBCHU_5")))
            if s2 or s2 is not None and distance in (8,):
                s2 = True
                killed = Or(killed, l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_FAIRY_BOW"))
                s2 = None
            return Or(o, And(g, killed))
        if s1 or s1 is not None and enemy in ("RE_GOHMA_LARVA", "RE_MAD_SCRUB", "RE_DEKU_BABA", "RE_POE",):
            s1 = True
            return Or(o, And(g, l.CanAttack()))
        if s1 or s1 is not None and enemy in ("RE_BIG_SKULLTULA",):
            s1 = True
            s3 = False
            if s3 or s3 is not None and distance in (0,):
                s3 = True
                killed = l.CanUse("RG_MEGATON_HAMMER")
            if s3 or s3 is not None and distance in (1,):
                s3 = True
                killed = Or(killed, l.CanUse("RG_KOKIRI_SWORD"))
            if s3 or s3 is not None and distance in (2,):
                s3 = True
                killed = Or(killed, l.CanUse("RG_MASTER_SWORD"))
            if s3 or s3 is not None and distance in (3,):
                s3 = True
                killed = Or(killed, l.CanUse("RG_BIGGORON_SWORD"), l.CanUse("RG_STICKS"))
            if s3 or s3 is not None and distance in (4,):
                s3 = True
                killed = Or(killed, l.CanUse("RG_BOMB_BAG"), l.CanUse("RG_DINS_FIRE"))
            if s3 or s3 is not None and distance in (5, 6,):
                s3 = True
                killed = Or(killed, l.CanUse("RG_HOOKSHOT"), And(wallOrFloor, l.CanUse("RG_BOMBCHU_5")))
            if s3 or s3 is not None and distance in (7,):
                s3 = True
                killed = Or(killed, l.CanUse("RG_LONGSHOT"))
            if s3 or s3 is not None and distance in (8,):
                s3 = True
                killed = Or(killed, l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_FAIRY_BOW"))
                s3 = None
            return Or(o, And(g, killed))
        if s1 or s1 is not None and enemy in ("RE_DODONGO",):
            s1 = True
            return Or(o, And(g, Or(l.CanUseSword(), l.CanUse("RG_MEGATON_HAMMER"), And((quantity <= 5), l.CanUse("RG_STICKS")), l.HasExplosives(), l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_FAIRY_BOW"))))
        if s1 or s1 is not None and enemy in ("RE_LIZALFOS",):
            s1 = True
            return Or(o, And(g, Or(l.CanJumpslash(), l.HasExplosives(), l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_FAIRY_BOW"))))
        if s1 or s1 is not None and enemy in ("RE_KEESE", "RE_FIRE_KEESE", "RE_GUAY",):
            s1 = True
            s4 = False
            if s4 or s4 is not None and distance in (0, 1,):
                s4 = True
                killed = Or(l.CanUse("RG_MEGATON_HAMMER"), l.CanUse("RG_KOKIRI_SWORD"))
            if s4 or s4 is not None and distance in (2,):
                s4 = True
                killed = Or(killed, l.CanUse("RG_MASTER_SWORD"))
            if s4 or s4 is not None and distance in (3,):
                s4 = True
                killed = Or(killed, l.CanUse("RG_BIGGORON_SWORD"), l.CanUse("RG_STICKS"))
            if s4 or s4 is not None and distance in (4,):
                s4 = True
                killed = Or(killed, And(Not(inWater), l.CanUse("RG_BOMB_BAG")), And((enemy == "RE_GUAY"), l.CanUse("RG_DINS_FIRE")))
            if s4 or s4 is not None and distance in (5,):
                s4 = True
                killed = Or(killed, l.CanUse("RG_BOOMERANG"))
            if s4 or s4 is not None and distance in (6,):
                s4 = True
                killed = Or(killed, l.CanUse("RG_HOOKSHOT"), And(wallOrFloor, l.CanUse("RG_BOMBCHU_5")))
            if s4 or s4 is not None and distance in (7,):
                s4 = True
                killed = Or(killed, l.CanUse("RG_LONGSHOT"))
            if s4 or s4 is not None and distance in (8,):
                s4 = True
                killed = Or(killed, l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_FAIRY_BOW"))
                s4 = None
            return Or(o, And(g, killed))
        if s1 or s1 is not None and enemy in ("RE_BLUE_BUBBLE",):
            s1 = True
            return Or(o, And(g, Or(l.BlastOrSmash(), l.CanUse("RG_FAIRY_BOW"), And(Or(l.CanJumpslashExceptHammer(), l.CanUse("RG_FAIRY_SLINGSHOT")), Or(l.CanUse("RG_NUTS"), l.HookshotOrBoomerang(), l.CanStandingShield())))))
        if s1 or s1 is not None and enemy in ("RE_DEAD_HAND",):
            s1 = True
            return Or(o, And(g, Or(l.CanUseSword(), And(l.CanUse("RG_STICKS"), l.trick("RT_BOTW_CHILD_DEADHAND")))))
        if s1 or s1 is not None and enemy in ("RE_WITHERED_DEKU_BABA",):
            s1 = True
            return Or(o, And(g, Or(l.CanUseSword(), l.CanUse("RG_BOOMERANG"))))
        if s1 or s1 is not None and enemy in ("RE_LIKE_LIKE", "RE_FLOORMASTER",):
            s1 = True
            return Or(o, And(g, l.CanDamage()))
        if s1 or s1 is not None and enemy in ("RE_STALFOS",):
            s1 = True
            s5 = False
            if s5 or s5 is not None and distance in (0, 1,):
                s5 = True
                killed = Or(l.CanUse("RG_MEGATON_HAMMER"), l.CanUse("RG_KOKIRI_SWORD"))
            if s5 or s5 is not None and distance in (2,):
                s5 = True
                killed = Or(killed, l.CanUse("RG_MASTER_SWORD"))
            if s5 or s5 is not None and distance in (3,):
                s5 = True
                killed = Or(killed, l.CanUse("RG_BIGGORON_SWORD"), And((quantity <= 1), l.CanUse("RG_STICKS")))
            if s5 or s5 is not None and distance in (4,):
                s5 = True
                killed = Or(killed, And((quantity <= 2), Not(timer), Not(inWater), Or(l.CanUse("RG_NUTS"), l.HookshotOrBoomerang()), l.CanUse("RG_BOMB_BAG")))
            if s5 or s5 is not None and distance in (5, 6,):
                s5 = True
                killed = Or(killed, And(wallOrFloor, l.CanUse("RG_BOMBCHU_5")))
            if s5 or s5 is not None and distance in (7, 8,):
                s5 = True
                killed = Or(killed, l.CanUse("RG_FAIRY_BOW"))
                s5 = None
            return Or(o, And(g, killed))
        if s1 or s1 is not None and enemy in ("RE_IRON_KNUCKLE",):
            s1 = True
            return Or(o, And(g, Or(l.CanUseSword(), l.CanUse("RG_MEGATON_HAMMER"), l.HasExplosives())))
        if s1 or s1 is not None and enemy in ("RE_FLARE_DANCER",):
            s1 = True
            return Or(o, And(g, Or(l.CanUse("RG_MEGATON_HAMMER"), l.CanUse("RG_HOOKSHOT"), And(l.HasExplosives(), Or(l.CanJumpslashExceptHammer(), l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_BOOMERANG"))))))
        if s1 or s1 is not None and enemy in ("RE_WOLFOS", "RE_WHITE_WOLFOS", "RE_WALLMASTER",):
            s1 = True
            return Or(o, And(g, Or(l.CanJumpslash(), l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_BOMBCHU_5"), l.CanUse("RG_DINS_FIRE"), And(l.CanUse("RG_BOMB_BAG"), Or(l.CanUse("RG_NUTS"), l.CanUse("RG_HOOKSHOT"), l.CanUse("RG_BOOMERANG"))))))
        if s1 or s1 is not None and enemy in ("RE_GERUDO_WARRIOR",):
            s1 = True
            return Or(o, And(g, Or(l.CanJumpslash(), l.CanUse("RG_FAIRY_BOW"), And(l.trick("RT_GF_WARRIOR_WITH_DIFFICULT_WEAPON"), Or(l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_BOMBCHU_5"))))))
        if s1 or s1 is not None and enemy in ("RE_GIBDO", "RE_REDEAD",):
            s1 = True
            return Or(o, And(g, Or(l.CanJumpslash(), l.CanUse("RG_DINS_FIRE"))))
        if s1 or s1 is not None and enemy in ("RE_MEG",):
            s1 = True
            return Or(o, And(g, Or(l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_HOOKSHOT"), l.HasExplosives())))
        if s1 or s1 is not None and enemy in ("RE_ARMOS",):
            s1 = True
            return Or(o, And(g, Or(l.BlastOrSmash(), l.CanUse("RG_MASTER_SWORD"), l.CanUse("RG_BIGGORON_SWORD"), l.CanUse("RG_STICKS"), l.CanUse("RG_FAIRY_BOW"), And(Or(l.CanUse("RG_NUTS"), l.CanUse("RG_HOOKSHOT"), l.CanUse("RG_BOOMERANG")), Or(l.CanUse("RG_KOKIRI_SWORD"), l.CanUse("RG_FAIRY_SLINGSHOT"))))))
        if s1 or s1 is not None and enemy in ("RE_GREEN_BUBBLE",):
            s1 = True
            return Or(o, And(g, Or(l.CanJumpslash(), l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_FAIRY_SLINGSHOT"), l.HasExplosives())))
        if s1 or s1 is not None and enemy in ("RE_DINOLFOS",):
            s1 = True
            return Or(o, And(g, Or(l.CanJumpslash(), l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_FAIRY_SLINGSHOT"), And(Not(timer), l.CanUse("RG_BOMBCHU_5")))))
        if s1 or s1 is not None and enemy in ("RE_TORCH_SLUG",):
            s1 = True
            return Or(o, And(g, Or(l.CanJumpslash(), l.HasExplosives(), l.CanUse("RG_FAIRY_BOW"))))
        if s1 or s1 is not None and enemy in ("RE_FREEZARD",):
            s1 = True
            return Or(o, And(g, Or(l.CanUse("RG_MASTER_SWORD"), l.CanUse("RG_BIGGORON_SWORD"), l.CanUse("RG_MEGATON_HAMMER"), l.CanUse("RG_STICKS"), l.HasExplosives(), l.CanUse("RG_HOOKSHOT"), l.CanUse("RG_DINS_FIRE"), l.CanUse("RG_FIRE_ARROWS"))))
        if s1 or s1 is not None and enemy in ("RE_SHELL_BLADE",):
            s1 = True
            return Or(o, And(g, Or(l.CanJumpslash(), l.HasExplosives(), l.CanUse("RG_HOOKSHOT"), l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_DINS_FIRE"))))
        if s1 or s1 is not None and enemy in ("RE_SPIKE",):
            s1 = True
            return Or(o, And(g, Or(l.CanUse("RG_MASTER_SWORD"), l.CanUse("RG_BIGGORON_SWORD"), l.CanUse("RG_MEGATON_HAMMER"), l.CanUse("RG_STICKS"), l.HasExplosives(), l.CanUse("RG_HOOKSHOT"), l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_DINS_FIRE"))))
        if s1 or s1 is not None and enemy in ("RE_STINGER",):
            s1 = True
            s6 = False
            if s6 or s6 is not None and distance in (0, 1,):
                s6 = True
                killed = Or(l.CanUse("RG_MEGATON_HAMMER"), l.CanUse("RG_KOKIRI_SWORD"))
            if s6 or s6 is not None and distance in (2,):
                s6 = True
                killed = Or(killed, l.CanUse("RG_MASTER_SWORD"))
            if s6 or s6 is not None and distance in (3,):
                s6 = True
                killed = Or(killed, l.CanUse("RG_BIGGORON_SWORD"), l.CanUse("RG_STICKS"))
            if s6 or s6 is not None and distance in (4,):
                s6 = True
                killed = Or(killed, And(Not(inWater), l.CanUse("RG_BOMB_BAG")))
            if s6 or s6 is not None and distance in (5, 6,):
                s6 = True
                killed = Or(killed, l.CanUse("RG_HOOKSHOT"), And(wallOrFloor, l.CanUse("RG_BOMBCHU_5")))
            if s6 or s6 is not None and distance in (7,):
                s6 = True
                killed = Or(killed, l.CanUse("RG_LONGSHOT"))
            if s6 or s6 is not None and distance in (8,):
                s6 = True
                killed = Or(killed, l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_FAIRY_BOW"))
                s6 = None
            return Or(o, And(g, killed))
        if s1 or s1 is not None and enemy in ("RE_BIG_OCTO",):
            s1 = True
            return Or(o, And(g, Or(l.CanUse("RG_KOKIRI_SWORD"), l.CanUse("RG_STICKS"), l.CanUse("RG_MASTER_SWORD"))))
        if s1 or s1 is not None and enemy in ("RE_GOHMA",):
            s1 = True
            return Or(o, And(g, And(l.HasBossSoul("RG_GOHMA_SOUL"), l.CanJumpslash(), Or(l.CanUse("RG_NUTS"), l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_FAIRY_BOW"), l.HookshotOrBoomerang()))))
        if s1 or s1 is not None and enemy in ("RE_KING_DODONGO",):
            s1 = True
            return Or(o, And(g, And(l.HasBossSoul("RG_KING_DODONGO_SOUL"), l.CanJumpslash(), Or(l.CanUse("RG_BOMB_BAG"), l.HasItem("RG_GORONS_BRACELET"), And(l.trick("RT_DC_DODONGO_CHU"), l.IsAdult, l.CanUse("RG_BOMBCHU_5"))))))
        if s1 or s1 is not None and enemy in ("RE_BARINADE",):
            s1 = True
            return Or(o, And(g, And(l.HasBossSoul("RG_BARINADE_SOUL"), l.CanUse("RG_BOOMERANG"), Or(l.CanJumpslashExceptHammer(), And(l.trick("RT_JABU_BARINADE_POTS"), l.HasItem("RG_POWER_BRACELET"))))))
        if s1 or s1 is not None and enemy in ("RE_PHANTOM_GANON",):
            s1 = True
            return Or(o, And(g, And(l.HasBossSoul("RG_PHANTOM_GANON_SOUL"), l.CanUseSword(), Or(l.CanUse("RG_HOOKSHOT"), l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_FAIRY_SLINGSHOT")))))
        if s1 or s1 is not None and enemy in ("RE_VOLVAGIA",):
            s1 = True
            return Or(o, And(g, And(l.HasBossSoul("RG_VOLVAGIA_SOUL"), l.CanUse("RG_MEGATON_HAMMER"))))
        if s1 or s1 is not None and enemy in ("RE_MORPHA",):
            s1 = True
            return Or(o, And(g, And(l.HasBossSoul("RG_MORPHA_SOUL"), Or(l.CanUse("RG_HOOKSHOT"), And(l.trick("RT_WATER_MORPHA_WITHOUT_HOOKSHOT"), l.HasItem("RG_BRONZE_SCALE"))), Or(l.CanUseSword(), l.CanUse("RG_MEGATON_HAMMER")))))
        if s1 or s1 is not None and enemy in ("RE_BONGO_BONGO",):
            s1 = True
            return Or(o, And(g, And(l.HasBossSoul("RG_BONGO_BONGO_SOUL"), Or(l.CanUse("RG_LENS_OF_TRUTH"), l.trick("RT_LENS_BONGO")), l.CanUseSword(), Or(l.CanUse("RG_HOOKSHOT"), l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_FAIRY_SLINGSHOT"), l.trick("RT_SHADOW_BONGO")))))
        if s1 or s1 is not None and enemy in ("RE_TWINROVA",):
            s1 = True
            return Or(o, And(g, And(l.HasBossSoul("RG_TWINROVA_SOUL"), l.CanUse("RG_MIRROR_SHIELD"), Or(l.CanUseSword(), l.CanUse("RG_MEGATON_HAMMER")))))
        if s1 or s1 is not None and enemy in ("RE_GANONDORF",):
            s1 = True
            return Or(o, And(g, And(l.HasBossSoul("RG_GANON_SOUL"), l.CanUse("RG_LIGHT_ARROWS"), l.CanUseSword())))
        if s1 or s1 is not None and enemy in ("RE_GANON",):
            s1 = True
            return Or(o, And(g, And(l.HasBossSoul("RG_GANON_SOUL"), l.CanUse("RG_MASTER_SWORD"))))
        if s1 or s1 is not None and enemy in ("RE_DARK_LINK",):
            s1 = True
            return Or(o, And(g, Or(l.CanUseSword(), And(l.CanUse("RG_BOOMERANG"), Or(l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_STICKS"), l.CanUse("RG_MEGATON_HAMMER"), l.HasExplosives())), And(l.CanUse("RG_NUTS"), Or(l.CanUse("RG_STICKS"), l.CanUse("RG_MEGATON_HAMMER"))))))
        if s1 or s1 is not None and enemy in ("RE_ANUBIS",):
            s1 = True
            return Or(o, And(g, l.HasFireSource()))
        if s1 or s1 is not None and enemy in ("RE_BEAMOS",):
            s1 = True
            return Or(o, And(g, l.HasExplosives()))
        if s1 or s1 is not None and enemy in ("RE_PURPLE_LEEVER",):
            s1 = True
            return Or(o, And(g, Or(l.CanUse("RG_MASTER_SWORD"), l.CanUse("RG_BIGGORON_SWORD"))))
        if s1 or s1 is not None and enemy in ("RE_TENTACLE",):
            s1 = True
            return Or(o, And(g, l.CanUse("RG_BOOMERANG")))
        if s1 or s1 is not None and enemy in ("RE_BARI",):
            s1 = True
            return Or(o, And(g, Or(l.HookshotOrBoomerang(), l.CanUse("RG_FAIRY_BOW"), l.HasExplosives(), l.CanUse("RG_MEGATON_HAMMER"), l.CanUse("RG_STICKS"), l.CanUse("RG_DINS_FIRE"), And(l.TakeDamage(), l.CanUseSword()))))
        if s1 or s1 is not None and enemy in ("RE_SHABOM",):
            s1 = True
            return Or(o, And(g, Or(l.CanUse("RG_BOOMERANG"), l.CanUse("RG_NUTS"), l.CanJumpslash(), l.CanUse("RG_DINS_FIRE"), l.CanUse("RG_ICE_ARROWS"), ((l.EffectiveHealth() * 2) > quantity))))
        if s1 or s1 is not None and enemy in ("RE_OCTOROK",):
            s1 = True
            return Or(o, And(g, Or(l.CanReflectNuts(), l.HookshotOrBoomerang(), l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_BOMB_BAG"), And(wallOrFloor, l.CanUse("RG_BOMBCHU_5")))))
        if s1 or s1 is not None and enemy in ("RE_WALLTULA",):
            s1 = True
            s7 = False
            if s7 or s7 is not None and distance in (0, 1,):
                s7 = True
                killed = l.CanUse("RG_KOKIRI_SWORD")
            if s7 or s7 is not None and distance in (2,):
                s7 = True
                killed = Or(killed, l.CanUse("RG_MASTER_SWORD"))
            if s7 or s7 is not None and distance in (3,):
                s7 = True
                killed = Or(killed, l.CanUse("RG_BIGGORON_SWORD"), l.CanUse("RG_STICKS"))
            if s7 or s7 is not None and distance in (4,):
                s7 = True
                killed = Or(killed, And(Not(inWater), l.CanUse("RG_BOMB_BAG")), l.CanUse("RG_DINS_FIRE"))
            if s7 or s7 is not None and distance in (5,):
                s7 = True
                killed = Or(killed, l.CanUse("RG_BOOMERANG"))
            if s7 or s7 is not None and distance in (6,):
                s7 = True
                killed = Or(killed, l.CanUse("RG_HOOKSHOT"), l.CanUse("RG_BOMBCHU_5"), l.CanUse("RG_MEGATON_HAMMER"))
            if s7 or s7 is not None and distance in (7,):
                s7 = True
                killed = Or(killed, l.CanUse("RG_LONGSHOT"))
            if s7 or s7 is not None and distance in (8,):
                s7 = True
                killed = Or(killed, l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_FAIRY_BOW"))
                s7 = None
            return Or(o, And(g, killed))
        if s1 is not None:
            s1 = True
            return Or(o, And(g, False))

    @shared
    def CanPassEnemy(l, enemy, distance=0, wallOrFloor=True):
        g, o = True, False
        o = Or(o, And(g, l.CanKillEnemy(enemy, distance, wallOrFloor)))
        s1 = False
        if s1 or s1 is not None and enemy in ("RE_GOLD_SKULLTULA", "RE_GOHMA_LARVA", "RE_LIZALFOS", "RE_DODONGO", "RE_MAD_SCRUB", "RE_KEESE", "RE_FIRE_KEESE", "RE_BLUE_BUBBLE", "RE_DEAD_HAND", "RE_DEKU_BABA", "RE_WITHERED_DEKU_BABA", "RE_STALFOS", "RE_FLARE_DANCER", "RE_WOLFOS", "RE_WHITE_WOLFOS", "RE_FLOORMASTER", "RE_MEG", "RE_ARMOS", "RE_FREEZARD", "RE_SPIKE", "RE_DARK_LINK", "RE_ANUBIS", "RE_WALLMASTER", "RE_PURPLE_LEEVER", "RE_OCTOROK",):
            s1 = True
            return Or(o, And(g, True))
        if s1 or s1 is not None and enemy in ("RE_GERUDO_GUARD",):
            s1 = True
            return Or(o, And(g, Or(l.trick("RT_PASS_GUARDS_WITH_NOTHING"), l.HasItem("RG_GERUDO_MEMBERSHIP_CARD"), l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_HOOKSHOT"))))
        if s1 or s1 is not None and enemy in ("RE_BREAK_ROOM_GUARD",):
            s1 = True
            return Or(o, And(g, Or(l.HasItem("RG_GERUDO_MEMBERSHIP_CARD"), l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_HOOKSHOT"))))
        if s1 or s1 is not None and enemy in ("RE_BIG_SKULLTULA",):
            s1 = True
            return Or(o, And(g, Or(l.CanUse("RG_NUTS"), l.CanUse("RG_BOOMERANG"), And(l.trick("RT_BIG_SKULLTULA_PAUSE_LIFT"), wallOrFloor, (distance == 0)))))
        if s1 or s1 is not None and enemy in ("RE_LIKE_LIKE",):
            s1 = True
            return Or(o, And(g, Or(l.CanUse("RG_HOOKSHOT"), l.CanUse("RG_BOOMERANG"))))
        if s1 or s1 is not None and enemy in ("RE_GIBDO", "RE_REDEAD",):
            s1 = True
            return Or(o, And(g, True))
        if s1 or s1 is not None and enemy in ("RE_IRON_KNUCKLE", "RE_BIG_OCTO", "RE_WALLTULA",):
            s1 = True
            return Or(o, And(g, False))
        if s1 or s1 is not None and enemy in ("RE_GREEN_BUBBLE",):
            s1 = True
            return Or(o, And(g, Or(l.TakeDamage(), l.CanUse("RG_NUTS"), l.CanUse("RG_BOOMERANG"), l.CanUse("RG_HOOKSHOT"))))
        if s1 is not None:
            s1 = True
            return Or(o, And(g, False))

    @shared
    def CanAvoidEnemy(l, enemy, grounded=False, quantity=1):
        g, o = True, False
        o = Or(o, And(g, l.CanKillEnemy(enemy, 0, True, quantity)))
        s1 = False
        if s1 or s1 is not None and enemy in ("RE_GOLD_SKULLTULA", "RE_GOHMA_LARVA", "RE_LIZALFOS", "RE_DODONGO", "RE_BIG_SKULLTULA", "RE_DEAD_HAND", "RE_DEKU_BABA", "RE_WITHERED_DEKU_BABA", "RE_LIKE_LIKE", "RE_STALFOS", "RE_IRON_KNUCKLE", "RE_FLARE_DANCER", "RE_WOLFOS", "RE_WHITE_WOLFOS", "RE_FLOORMASTER", "RE_REDEAD", "RE_MEG", "RE_ARMOS", "RE_GREEN_BUBBLE", "RE_FREEZARD", "RE_SHELL_BLADE", "RE_SPIKE", "RE_BIG_OCTO", "RE_GIBDO", "RE_DARK_LINK", "RE_WALLMASTER", "RE_ANUBIS", "RE_PURPLE_LEEVER", "RE_WALLTULA",):
            s1 = True
            return Or(o, And(g, True))
        if s1 or s1 is not None and enemy in ("RE_BEAMOS",):
            s1 = True
            return Or(o, And(g, Or(Not(grounded), l.CanUse("RG_NUTS"), l.CanUse("RG_DINS_FIRE"), And((quantity == 1), Or(l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_FAIRY_SLINGSHOT"))))))
        if s1 or s1 is not None and enemy in ("RE_MAD_SCRUB",):
            s1 = True
            return Or(o, And(g, Or(Not(grounded), l.CanUse("RG_NUTS"))))
        if s1 or s1 is not None and enemy in ("RE_KEESE", "RE_FIRE_KEESE", "RE_GUAY",):
            s1 = True
            return Or(o, And(g, Or(l.CanUse("RG_NUTS"), l.CanUse("RG_SKULL_MASK"))))
        if s1 or s1 is not None and enemy in ("RE_BLUE_BUBBLE",):
            s1 = True
            return Or(o, And(g, Or(Not(grounded), l.CanUse("RG_NUTS"), l.HookshotOrBoomerang(), l.CanStandingShield())))
        if s1 or s1 is not None and enemy in ("RE_TORCH_SLUG",):
            s1 = True
            return Or(o, And(g, Or(Not(grounded), l.CanUse("RG_NUTS"), l.CanUse("RG_HOOKSHOT"), l.CanUse("RG_DINS_FIRE"))))
        if s1 is not None:
            s1 = True
            return Or(o, And(g, False))

    @shared
    def CanGetEnemyDrop(l, enemy, distance=0, aboveLink=False):
        g, o = True, False
        g = And(g, l.CanKillEnemy(enemy, distance))
        o = Or(o, And(g, (distance <= 2)))
        drop = False
        s1 = False
        if s1 or s1 is not None and enemy in ("RE_GOLD_SKULLTULA",):
            s1 = True
            s2 = False
            if s2 or s2 is not None and distance in (0, 1, 2, 3, 4, 5,):
                s2 = True
                drop = Or(drop, l.CanUse("RG_BOOMERANG"))
            if s2 or s2 is not None and distance in (6,):
                s2 = True
                drop = Or(drop, l.CanUse("RG_HOOKSHOT"))
            if s2 or s2 is not None and distance in (7,):
                s2 = True
                drop = Or(drop, l.CanUse("RG_LONGSHOT"))
            if s2 or s2 is not None and distance in (8,):
                s2 = True
                s2 = None
            return Or(o, And(g, drop))
            s1 = None
        if s1 or s1 is not None and enemy in ("RE_KEESE", "RE_FIRE_KEESE", "RE_GUAY",):
            s1 = True
            return Or(o, And(g, True))
        if s1 is not None:
            s1 = True
            return Or(o, And(g, Or(aboveLink, And((distance <= 5), l.CanUse("RG_BOOMERANG")))))

    @shared
    def CanBreakMudWalls(l):
        return Or(l.BlastOrSmash(), And(l.trick("RT_BLUE_FIRE_MUD_WALLS"), l.BlueFire()))

    @shared
    def CanGetDekuBabaSticks(l):
        return Or(l.CanUseSword(), l.CanUse("RG_BOOMERANG"))

    @shared
    def CanGetDekuBabaNuts(l):
        return Or(l.CanJumpslash(), l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_FAIRY_BOW"), l.HasExplosives(), l.CanUse("RG_DINS_FIRE"))

    @shared
    def CanHitEyeTargets(l):
        return Or(l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_FAIRY_SLINGSHOT"))

    @shared
    def CanDetonateBombFlowers(l):
        return Or(l.CanUse("RG_FAIRY_BOW"), l.HasExplosives(), l.CanUse("RG_DINS_FIRE"))

    @shared
    def CanDetonateUprightBombFlower(l):
        return Or(l.CanDetonateBombFlowers(), l.HasItem("RG_GORONS_BRACELET"), And(l.trick("RT_BLUE_FIRE_MUD_WALLS"), l.CanUse("RG_BOTTLE_WITH_BLUE_FIRE"), Or((l.EffectiveHealth() != 1), l.CanUse("RG_NAYRUS_LOVE"))))

    @shared
    def CanHammerRecoilHover(l, needShield=False):
        return And(l.CanUse("RG_HOVER_BOOTS"), l.trick("RT_HOVER_BOOST_SIMPLE"), l.CanUse("RG_MEGATON_HAMMER"), Or(Not(needShield), l.CanStandingShield()))

    @shared
    def Water3FCentralToHighEmblem(l):
        return Or(And(l.IsAdult, Or(l.CanUse("RG_HOVER_BOOTS"), And(l.trick("RT_DAMAGE_BOOST_SIMPLE"), l.CanUse("RG_BOMB_BAG"), l.TakeDamage()))), l.CanMiddairGroundJump(), And(l.Get("LOGIC_WATER_SCARECROW"), l.CanUse("RG_HOOKSHOT")))

    @shared
    def WaterRisingTargetTo3FCentral(l):
        return Or(l.CanUse("RG_LONGSHOT"), And(l.trick("RT_HOVER_BOOST_SIMPLE"), l.trick("RT_DAMAGE_BOOST_SIMPLE"), l.HasExplosives(), l.CanUse("RG_HOVER_BOOTS")))

    @shared
    def WaterLevel(l, level):
        g, o = True, False
        s1 = False
        if s1 or s1 is not None and level in ("WL_LOW",):
            s1 = True
            return Or(o, And(g, Or(l.Get("LOGIC_WATER_LOW"), And(l.Get("LOGIC_WATER_COULD_LOW_FROM_HIGH"), Or(l.Get("LOGIC_WATER_COULD_HIGH_FROM_MID"), l.Get("LOGIC_WATER_HIGH")), l.CanUse("RG_ZELDAS_LULLABY")))))
        if s1 or s1 is not None and level in ("WL_LOW_OR_MID",):
            s1 = True
            return Or(o, And(g, Or(l.Get("LOGIC_WATER_LOW"), l.Get("LOGIC_WATER_MIDDLE"), And(Or(l.Get("LOGIC_WATER_COULD_LOW_FROM_HIGH"), l.Get("LOGIC_WATER_LOW")), l.CanUse("RG_ZELDAS_LULLABY")))))
        if s1 or s1 is not None and level in ("WL_MID",):
            s1 = True
            return Or(o, And(g, Or(l.Get("LOGIC_WATER_MIDDLE"), And(l.Get("LOGIC_WATER_LOW"), l.Get("LOGIC_WATER_COULD_MIDDLE")), And(Or(l.Get("LOGIC_WATER_COULD_LOW_FROM_HIGH"), l.Get("LOGIC_WATER_COULD_LOW")), l.Get("LOGIC_WATER_COULD_MIDDLE"), l.CanUse("RG_ZELDAS_LULLABY")))))
        if s1 or s1 is not None and level in ("WL_HIGH",):
            s1 = True
            return Or(o, And(g, Or(l.Get("LOGIC_WATER_HIGH"), And(l.Get("LOGIC_WATER_COULD_HIGH_FROM_MID"), l.Get("LOGIC_WATER_COULD_MIDDLE")))))
        if s1 or s1 is not None and level in ("WL_HIGH_OR_MID",):
            s1 = True
            return Or(o, And(g, Or(l.Get("LOGIC_WATER_MIDDLE"), l.Get("LOGIC_WATER_HIGH"), l.Get("LOGIC_WATER_COULD_MIDDLE"))))
        return Or(o, And(g, False))

    @shared
    def CanUseSword(l):
        return Or(l.CanUse("RG_KOKIRI_SWORD"), l.CanUse("RG_MASTER_SWORD"), l.CanUse("RG_BIGGORON_SWORD"))

    @shared
    def CanJumpslashExceptHammer(l):
        return Or(l.CanUse("RG_STICKS"), l.CanUseSword())

    @shared
    def CanJumpslash(l):
        return Or(l.CanJumpslashExceptHammer(), l.CanUse("RG_MEGATON_HAMMER"))

    @shared
    def CanClearStalagmite(l):
        return Or(l.CanJumpslash(), l.HasExplosives(), l.CanUse("RG_GIANTS_KNIFE"), And(l.trick("RT_ICE_STALAGMITE_HOOKSHOT"), l.CanUse("RG_HOOKSHOT")))

    @shared
    def CanHitSwitch(l, distance=0, inWater=False):
        g, o = True, False
        hit = False
        s1 = False
        if s1 or s1 is not None and distance in (0, 1,):
            s1 = True
            hit = Or(l.CanUse("RG_KOKIRI_SWORD"), l.CanUse("RG_MEGATON_HAMMER"), l.CanUse("RG_GIANTS_KNIFE"))
        if s1 or s1 is not None and distance in (2,):
            s1 = True
            hit = Or(hit, l.CanUse("RG_MASTER_SWORD"))
        if s1 or s1 is not None and distance in (3,):
            s1 = True
            hit = Or(hit, l.CanUse("RG_BIGGORON_SWORD"), l.CanUse("RG_STICKS"))
        if s1 or s1 is not None and distance in (4,):
            s1 = True
            hit = Or(hit, And(Not(inWater), l.CanUse("RG_BOMB_BAG")))
        if s1 or s1 is not None and distance in (5,):
            s1 = True
            hit = Or(hit, l.CanUse("RG_BOOMERANG"))
        if s1 or s1 is not None and distance in (6,):
            s1 = True
            hit = Or(hit, l.CanUse("RG_HOOKSHOT"), l.CanUse("RG_BOMBCHU_5"))
        if s1 or s1 is not None and distance in (7,):
            s1 = True
            hit = Or(hit, l.CanUse("RG_LONGSHOT"))
        if s1 or s1 is not None and distance in (8,):
            s1 = True
            hit = Or(hit, l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_FAIRY_BOW"))
            s1 = None
        return Or(o, And(g, hit))

    @shared
    def CanDamage(l):
        return Or(l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanJumpslash(), l.HasExplosives(), l.CanUse("RG_DINS_FIRE"), l.CanUse("RG_FAIRY_BOW"))

    @shared
    def CanAttack(l):
        return Or(l.CanDamage(), l.CanUse("RG_BOOMERANG"), l.CanUse("RG_HOOKSHOT"))

    @shared
    def BombchuRefill(l):
        return Or(l.Get("LOGIC_BUY_BOMBCHUS"), l.Get("LOGIC_COULD_PLAY_BOWLING"), l.Get("LOGIC_CARPET_MERCHANT"), l.opt("RSK_ENABLE_BOMBCHU_DROPS", "RO_AMMO_DROPS_ON"))

    @shared
    def HookshotOrBoomerang(l):
        return Or(l.CanUse("RG_HOOKSHOT"), l.CanUse("RG_BOOMERANG"))

    @shared
    def ScarecrowsSong(l):
        return Or(And(l.opt("RSK_SKIP_SCARECROWS_SONG"), l.HasItem("RG_FAIRY_OCARINA"), (l.OcarinaButtons() >= 2)), And(l.Get("LOGIC_CHILD_SCARECROW"), l.Get("LOGIC_ADULT_SCARECROW")))

    @shared
    def BlueFire(l):
        return Or(l.CanUse("RG_BOTTLE_WITH_BLUE_FIRE"), And(l.opt("RSK_BLUE_FIRE_ARROWS"), l.CanUse("RG_ICE_ARROWS")))

    @shared
    def CanBreakPots(l, distance=0, wallOrFloor=True, inWater=False):
        g, o = True, False
        hit = False
        s1 = False
        if s1 or s1 is not None and distance in (0,):
            s1 = True
            hit = l.HasItem("RG_POWER_BRACELET")
        if s1 or s1 is not None and distance in (1,):
            s1 = True
            hit = Or(hit, l.CanUse("RG_KOKIRI_SWORD"), l.CanUse("RG_MEGATON_HAMMER"), l.CanUse("RG_GIANTS_KNIFE"))
        if s1 or s1 is not None and distance in (2,):
            s1 = True
            hit = Or(hit, l.CanUse("RG_MASTER_SWORD"))
        if s1 or s1 is not None and distance in (3,):
            s1 = True
            hit = Or(hit, l.CanUse("RG_BIGGORON_SWORD"), l.CanUse("RG_STICKS"))
        if s1 or s1 is not None and distance in (4,):
            s1 = True
            hit = Or(hit, And(Not(inWater), l.CanUse("RG_BOMB_BAG")))
        if s1 or s1 is not None and distance in (5,):
            s1 = True
            hit = Or(hit, l.CanUse("RG_BOOMERANG"))
        if s1 or s1 is not None and distance in (6,):
            s1 = True
            hit = Or(hit, l.CanUse("RG_HOOKSHOT"))
        if s1 or s1 is not None and distance in (7,):
            s1 = True
            hit = Or(hit, l.CanUse("RG_LONGSHOT"))
        if s1 or s1 is not None and distance in (8,):
            s1 = True
            hit = Or(hit, l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_FAIRY_BOW"))
            s1 = None
        return Or(o, And(g, Or(hit, And(wallOrFloor, l.CanUse("RG_BOMBCHU_5")))))

    @shared
    def CanBreakCrates(l):
        return True

    @shared
    def CanBreakSmallCrates(l):
        return Or(l.CanJumpslash(), l.HasExplosives(), l.HasItem("RG_POWER_BRACELET"))

    @shared
    def CanBonkTrees(l):
        return True

    @shared
    def HasExplosives(l):
        return Or(l.CanUse("RG_BOMB_BAG"), l.CanUse("RG_BOMBCHU_5"))

    @shared
    def BlastOrSmash(l):
        return Or(l.HasExplosives(), l.CanUse("RG_MEGATON_HAMMER"))

    @shared
    def CanSpawnSoilSkull(l, bean):
        return And(l.IsChild, l.CanUse("RG_BOTTLE_WITH_BUGS"), l.HasItem(bean))

    @shared
    def CanReflectNuts(l):
        return Or(l.CanUse("RG_DEKU_SHIELD"), And(l.IsAdult, l.HasItem("RG_HYLIAN_SHIELD")))

    @shared
    def CanCutShrubs(l):
        return Or(l.CanUse("RG_KOKIRI_SWORD"), l.CanUse("RG_BOOMERANG"), l.HasExplosives(), l.CanUse("RG_MASTER_SWORD"), l.CanUse("RG_MEGATON_HAMMER"), l.CanUse("RG_BIGGORON_SWORD"), l.CanUse("RG_GIANTS_KNIFE"), l.HasItem("RG_GORONS_BRACELET"))

    @shared
    def CanStunDeku(l):
        return Or(l.CanAttack(), l.CanUse("RG_NUTS"), l.CanReflectNuts())

    @shared
    def CallGossipFairyExceptSuns(l):
        return Or(l.CanUse("RG_ZELDAS_LULLABY"), l.CanUse("RG_EPONAS_SONG"), l.CanUse("RG_SONG_OF_TIME"))

    @shared
    def CallGossipFairy(l):
        return Or(l.CallGossipFairyExceptSuns(), l.CanUse("RG_SUNS_SONG"))

    @shared
    def TakeDamage(l):
        return Or(l.CanUse("RG_BOTTLE_WITH_FAIRY"), (l.EffectiveHealth() != 1), l.CanUse("RG_NAYRUS_LOVE"))

    @shared
    def CanOpenBombGrotto(l):
        return And(l.BlastOrSmash(), Or(l.HasItem("RG_STONE_OF_AGONY"), l.trick("RT_GROTTOS_WITHOUT_AGONY")))

    @shared
    def CanOpenStormsGrotto(l):
        return And(l.CanUse("RG_SONG_OF_STORMS"), Or(l.HasItem("RG_STONE_OF_AGONY"), l.trick("RT_GROTTOS_WITHOUT_AGONY")))

    @shared
    def CanGetNightTimeGS(l):
        return And(l.AtNight, Or(l.CanUse("RG_SUNS_SONG"), Not(l.opt("RSK_SKULLS_SUNS_SONG"))))

    @shared
    def CanBreakUpperBeehives(l):
        return Or(l.HookshotOrBoomerang(), And(l.trick("RT_BOMBCHU_BEEHIVES"), l.CanUse("RG_BOMBCHU_5")), And(l.opt("RSK_SLINGBOW_BREAK_BEEHIVES"), Or(l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_FAIRY_SLINGSHOT"))))

    @shared
    def CanBreakLowerBeehives(l):
        return Or(l.CanBreakUpperBeehives(), l.CanUse("RG_BOMB_BAG"))

    @shared
    def HasFireSource(l):
        return Or(l.CanUse("RG_DINS_FIRE"), l.CanUse("RG_FIRE_ARROWS"))

    @shared
    def HasFireSourceWithTorch(l):
        return Or(l.HasFireSource(), l.CanUse("RG_STICKS"))

    @shared
    def SunlightArrows(l):
        return And(l.opt("RSK_SUNLIGHT_ARROWS"), l.CanUse("RG_LIGHT_ARROWS"))

    @shared
    def TradeQuestStep(l, rg):
        g, o = True, False
        g = And(g, Not(l.opt("RSK_SHUFFLE_ADULT_TRADE")))
        hasState = False
        s1 = False
        if s1 or s1 is not None and rg in ("RG_POCKET_EGG",):
            s1 = True
            hasState = Or(hasState, l.HasItem("RG_POCKET_EGG"))
        if s1 or s1 is not None and rg in ("RG_COJIRO",):
            s1 = True
            hasState = Or(hasState, l.HasItem("RG_COJIRO"))
        if s1 or s1 is not None and rg in ("RG_ODD_MUSHROOM",):
            s1 = True
            hasState = Or(hasState, l.HasItem("RG_ODD_MUSHROOM"))
        if s1 or s1 is not None and rg in ("RG_ODD_POTION",):
            s1 = True
            hasState = Or(hasState, l.HasItem("RG_ODD_POTION"))
        if s1 or s1 is not None and rg in ("RG_POACHERS_SAW",):
            s1 = True
            hasState = Or(hasState, l.HasItem("RG_POACHERS_SAW"))
        if s1 or s1 is not None and rg in ("RG_BROKEN_SWORD",):
            s1 = True
            hasState = Or(hasState, l.HasItem("RG_BROKEN_SWORD"))
        if s1 or s1 is not None and rg in ("RG_PRESCRIPTION",):
            s1 = True
            hasState = Or(hasState, l.HasItem("RG_PRESCRIPTION"))
        if s1 or s1 is not None and rg in ("RG_EYEDROPS",):
            s1 = True
            hasState = Or(hasState, l.HasItem("RG_EYEDROPS"))
        if s1 or s1 is not None and rg in ("RG_CLAIM_CHECK",):
            s1 = True
            hasState = Or(hasState, l.HasItem("RG_CLAIM_CHECK"))
            s1 = None
        if s1 is not None:
            s1 = True
            return Or(o, And(g, False))
        return Or(o, And(g, hasState))

    @shared
    def CanStandingShield(l):
        return Or(l.CanUse("RG_MIRROR_SHIELD"), And(l.IsAdult, l.HasItem("RG_HYLIAN_SHIELD")), l.CanUse("RG_DEKU_SHIELD"))

    @shared
    def CanShield(l):
        return Or(l.CanUse("RG_MIRROR_SHIELD"), l.HasItem("RG_HYLIAN_SHIELD"), l.CanUse("RG_DEKU_SHIELD"))

    @shared
    def CanUseProjectile(l):
        return Or(l.HasExplosives(), l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_HOOKSHOT"), l.CanUse("RG_FAIRY_SLINGSHOT"), l.CanUse("RG_BOOMERANG"))

    @shared
    def IsFireLoopLocked(l):
        return Or(l.opt("RSK_KEYSANITY", "RO_DUNGEON_ITEM_LOC_ANYWHERE"), l.opt("RSK_KEYSANITY", "RO_DUNGEON_ITEM_LOC_OVERWORLD"), l.opt("RSK_KEYSANITY", "RO_DUNGEON_ITEM_LOC_ANY_DUNGEON"))

    @shared
    def ReachScarecrow(l):
        return And(l.ScarecrowsSong(), l.CanUse("RG_HOOKSHOT"))

    @shared
    def ReachDistantScarecrow(l):
        return And(l.ScarecrowsSong(), l.CanUse("RG_LONGSHOT"))

    @shared
    def CanClimbLadder(l):
        return Or(l.HasItem("RG_CLIMB"), And(l.trick("RT_HOOKSHOT_LADDERS"), l.CanUse("RG_HOOKSHOT")))

    @shared
    def CanClimbHighLadder(l):
        return Or(l.HasItem("RG_CLIMB"), And(l.trick("RT_HOOKSHOT_LADDERS"), l.CanUse("RG_LONGSHOT")))

    @shared
    def SummonEpona(l):
        return And(l.IsAdult, l.Get("LOGIC_FREED_EPONA"), l.CanUse("RG_EPONAS_SONG"))

    @shared
    def IsReverseAccessPossible(l):
        return And(Not(l.opt("RSK_SHUFFLE_BOSS_ENTRANCES", "RO_BOSS_ROOM_ENTRANCE_SHUFFLE_OFF")), Or(And(l.opt("RSK_DECOUPLED_ENTRANCES"), l.opt("RSK_SHUFFLE_BOSS_ENTRANCES", "RO_BOSS_ROOM_ENTRANCE_SHUFFLE_FULL")), And(l.opt("RSK_MIX_BOSS_ENTRANCES"), Or(l.opt("RSK_MIX_OVERWORLD_ENTRANCES"), l.opt("RSK_MIX_INTERIOR_ENTRANCES")))))

    @shared
    def DMCUpperToPots(l):
        return Or(l.CanUse("RG_HOVER_BOOTS"), And(l.IsAdult, Or(l.Get("LOGIC_DMC_BOULDER"), l.trick("RT_DMC_BOULDER_SKIP"))))

    @shared
    def DMCPotsToPad(l):
        return Or(l.CanUse("RG_HOVER_BOOTS"), l.CanUse("RG_HOOKSHOT"), And(l.IsAdult, l.CanShield(), l.trick("RT_DMC_BOLERO_JUMP"), l.CanUse("RG_POWER_BRACELET")))

    @shared
    def DMCPadToPots(l):
        return Or(And(l.CanUse("RG_HOVER_BOOTS"), Or(l.IsAdult, l.HasItem("RG_CLIMB"))), l.CanUse("RG_HOOKSHOT"))

    @shared
    def SpiritExplosiveKeyLogic(l):
        return l.SmallKeys("SCENE_SPIRIT_TEMPLE", pick(l.HasExplosives(), 1, 2))

    @shared
    def SpiritWestToSkull(l):
        return Or(And(l.IsAdult, l.trick("RT_SPIRIT_STATUE_JUMP")), l.CanUse("RG_HOVER_BOOTS"), l.ReachScarecrow())

    @shared
    def SpiritSunBlockSouthLedge(l):
        return Or(l.HasItem("RG_POWER_BRACELET"), l.IsAdult, l.CanKillEnemy("RE_BEAMOS"), And(l.CanUse("RG_HOOKSHOT"), Or(l.HasFireSource(), And(l.Get("LOGIC_SPIRIT_SUN_BLOCK_TORCH"), Or(l.CanUse("RG_STICKS"), And(l.trick("RT_SPIRIT_SUN_CHEST"), l.CanUse("RG_FAIRY_BOW")))))))

    @shared
    def SpiritEastToSwitch(l):
        return Or(And(l.IsAdult, l.trick("RT_SPIRIT_STATUE_JUMP")), l.CanUse("RG_HOVER_BOOTS"), And(l.CanUse("RG_ZELDAS_LULLABY"), l.CanUse("RG_HOOKSHOT")))

    @shared
    def MQSpiritWestToPots(l):
        return Or(And(l.IsAdult, l.trick("RT_SPIRIT_STATUE_JUMP")), l.CanUse("RG_HOVER_BOOTS"), l.CanUse("RG_SONG_OF_TIME"))

    @shared
    def MQSpiritStatueToSunBlock(l):
        return And(Or(l.IsAdult, l.trick("RT_SPIRIT_MQ_SUN_BLOCK_SOT"), l.CanUse("RG_SONG_OF_TIME")), l.HasItem("RG_POWER_BRACELET"))

    @shared
    def MQSpiritStatueSouthDoor(l):
        return Or(l.HasFireSource(), And(l.trick("RT_SPIRIT_MQ_FROZEN_EYE"), l.CanUse("RG_FAIRY_BOW"), l.CanUse("RG_SONG_OF_TIME"), Or(l.HasItem("RG_CLIMB"), l.CanUse("RG_HOOKSHOT"))))

    @shared
    def MQSpirit4KeyColossus(l):
        return And(l.CanAvoidEnemy("RE_BEAMOS", True, 4), l.CanUse("RG_SONG_OF_TIME"), l.CanJumpslash(), Or(l.HasItem("RG_POWER_BRACELET"), l.SunlightArrows()), Or(l.trick("RT_LENS_SPIRIT_MQ"), l.CanUse("RG_LENS_OF_TRUTH")), l.CanKillEnemy("RE_IRON_KNUCKLE"), l.CanUse("RG_HOOKSHOT"))

    @shared
    def MQSpirit4KeyWestHand(l):
        return And(l.CanUse("RG_LONGSHOT"), l.MQSpirit4KeyColossus())

    @shared
    def CouldMQSpirit4KeyWestHand(l):
        return And(l.CanAvoidEnemy("RE_BEAMOS", True, 4), l.CanUse("RG_SONG_OF_TIME"), Or(l.HasItem("RG_MASTER_SWORD"), l.HasItem("RG_BIGGORON_SWORD"), l.HasItem("RG_MEGATON_HAMMER")), Or(l.HasItem("RG_POWER_BRACELET"), l.SunlightArrows()), Or(l.trick("RT_LENS_SPIRIT_MQ"), l.CanUse("RG_LENS_OF_TRUTH")), l.HasItem("RG_LONGSHOT"))

    @shared
    def OuterWestHandLogic(l):
        return And(l.HasExplosives(), Or(l.HasItem("RG_CLIMB"), l.CanUse("RG_LONGSHOT")), l.HasItem("RG_POWER_BRACELET"), l.SmallKeys("SCENE_SPIRIT_TEMPLE", pick(l.HasItem("RG_LONGSHOT"), 3, 5)))

    @shared
    def OuterWestHandMQLogic(l):
        return And(l.MQSpiritStatueToSunBlock(), l.SmallKeys("SCENE_SPIRIT_TEMPLE", pick(l.CouldMQSpirit4KeyWestHand(), 4, 7)))

    @shared
    def StatueRoomMQKeyLogic(l):
        return l.SmallKeys("SCENE_SPIRIT_TEMPLE", pick(And(l.IsChild, l.Get("LOGIC_REVERSE_SPIRIT_CHILD"), l.CanHitSwitch(), Or(l.HasItem("RG_CLIMB"), l.CanUse("RG_LONGSHOT"))), 6, 7))
