def games(A, TAP):
    P = dict(size="720x1200")
    slots = "It is a slot machine that plays for points only, not for money."
    return [
    A("Aquatic Critters Slots", "aquatic-critters-slots", "Aquatic Critters Slots", 2013, "AquaticCrittersSlots", "aquacritters", "1.7", "A slot machine under the sea", "*Aquatic Critters Slots* (2013) by Scott Cawthon is one of his Android games. " + slots),
    A("Chubby Hurdles", "chubby-hurdles", "Chubby Hurdles", 2014, "ChubbyHurdles", "chubbyhurdles", "1.6", "Run and jump as far as you can", "*Chubby Hurdles* (2014) by Scott Cawthon is an endless runner for Android: jump over what comes, as long as you can."),
    A("Cropple FREE", "cropple-free", "Cropple FREE", 2014, "CroppleFree", "croppletrial", "1.0", "A puzzle game, free version", "*Cropple* (2014) by Scott Cawthon is a puzzle game for Android. This is its free version."),
    A("Fart Hotel", "fart-hotel", "Fart Hotel", 2014, "FartHotel", "farthotel", "1.5", "A guessing game in a hotel", "*Fart Hotel* (2014) by Scott Cawthon is a guessing game for Android.", **P),
    A("FIghter Mage Bard", "fighter-mage-bard", "Fighter Mage Bard", 2014, "FighterMageBard", "fightermagebardv2", "1.0", "A small role-playing game", "*Fighter Mage Bard* (2014) by Scott Cawthon is a role-playing game for Android.", size="960x720"),
    A("Five Nights at Freddy's 3 Demo", "five-nights-at-freddys-3-demo", "Five Nights at Freddy's 3 Demo", 2015, "FiveNightsAtFreddys3Demo", "fnaf3demo", "1.07", "The demo of the third night watch", "*Five Nights at Freddy's 3* (2015) by Scott Cawthon is a horror game about a night watch in a haunted house. Its demo only exists for Android."),
    A("Forever Quester Unlimited", "forever-quester-unlimited", "Forever Quester Unlimited", 2014, "ForeverQuesterUnlimited", "foreverquester3", "1.1", "A role-playing game that plays itself", "*Forever Quester* (2014) by Scott Cawthon is a role-playing game for Android that goes on by itself. This is its *Unlimited* version.", **P),
    A("Gemsa", "gemsa", "Gemsa", 2014, "Gemsa", "gemsa", "1.0", "A puzzle with gems", "*Gemsa* (2014) by Scott Cawthon is a puzzle game for Android.", **P),
    A("Kitty in the Crowd", "kitty-in-the-crowd", "Kitty in the Crowd", 2014, "KittyInTheCrowd", "kittycrowd", "1.0", "Find the kitty", "*Kitty in the Crowd* (2014) by Scott Cawthon is a hidden object game for Android."),
    A("Mafia Slot Machine", "mafia-slot-machine", "Mafia Slot Machine", 2013, "MafiaSlotMachine", "mafiaslots", "1.0", "A slot machine with gangsters", "*Mafia Slot Machine* (2013) by Scott Cawthon is one of his Android games. " + slots),
    A("Platinum Slots Collection", "platinum-slots-collection", "Platinum Slots Collection", 2013, "PlatinumSlotsCollection", "platinumslotstrial", "1.1", "Several slot machines in one", "*Platinum Slots Collection* (2013) by Scott Cawthon has several of his slot machines for Android in one app. They play for points only, not for money."),
    A("Pogoduck", "pogoduck", "Pogoduck", 2014, "Pogoduck", "pogoduck", "1.0", "A duck on a pogo stick", "*Pogoduck* (2014) by Scott Cawthon is an endless runner for Android."),
    A("Rage Quit", "rage-quit", "Rage Quit", 2014, "RageQuit", "ragequitv2", "2", "A platform game that wants you to give up", "*Rage Quit* (2014) by Scott Cawthon is a platform game for Android, made to be hard."),
    A("Shell Shatter", "shell-shatter", "Shell Shatter", 2014, "ShellShatter", "shellshatter", "1.1", "A puzzle with shells", "*Shell Shatter* (2014) by Scott Cawthon is a puzzle game for Android.", **P),
    A("Sit 'N Survive", "sit-n-survive", "Sit 'N Survive", 2014, "SitNSurvive", "sitsurvive", "1.2", "Defend your place", "*Sit 'N Survive* (2014) by Scott Cawthon is a tower defense game for Android."),
    A("Slumberfish FREE", "slumberfish-free", "Slumberfish FREE", 2014, "SlumberfishFree", "slumberfishtrial", "1.0", "Don't wake the fish, free version", "*Slumberfish* (2011) by Scott Cawthon is a puzzle game; this is the free version for Android."),
    A("There Is No Pause Button", "there-is-no-pause-button", "There Is No Pause Button!", 2014, "ThereIsNoPauseButton", "tinpbv2", "1.0", "A platform game without a break", "*There Is No Pause Button!* (2014) by Scott Cawthon is a platform game for Android."),
    A("Use Holy Water", "use-holy-water", "Use Holy Water!", 2014, "UseHolyWater", "useholywaterv2", "1.0", "Shoot holy water", "*Use Holy Water!* (2014) by Scott Cawthon is a shooting game for Android."),
    A("Vegas Wild Slots", "vegas-wild-slots", "Vegas Wild Slots", 2013, "VegasWildSlots", "vegaswildlimited", "2.2", "A slot machine from Las Vegas", "*Vegas Wild Slots* (2013) by Scott Cawthon is one of his Android games. " + slots),
    ]

def iphone(A, TAP):
    """The games that only exist for the iPhone: made into Android apps by ipa2apk.py"""
    C, F = "Chipper and Sons Lumber Co.", "Forever Quester Unlimited"
    slots = "It plays for points only, not for money."
    chipper = "chipperandsonsv2"
    return [
    A("Jumbo Slots Collection", "jumbo-slots-collection", "Jumbo Slots Collection", 2014, "JumboSlotsCollection", chipper, "", "A whole hall of slot machines", "*Jumbo Slots Collection* by Scott Cawthon has many of his slot machines for the iPhone in one app. " + slots, engines=[C, "VIP Woodland Casino", "Aquatic Critters Slots", "FIghter Mage Bard", "Platinum Slots Collection", "Slumberfish"]),
    A("Magnum Slots Collection", "magnum-slots-collection", "Magnum Slots Collection", 2014, "MagnumSlotsCollection", chipper, "", "Even more slot machines", "*Magnum Slots Collection* by Scott Cawthon has many of his slot machines for the iPhone in one app. " + slots, engines=[C, "VIP Woodland Casino", "Aquatic Critters Slots", "FIghter Mage Bard", "Platinum Slots Collection", "Slumberfish"]),
    A("Hawaiian Jackpots", "hawaiian-jackpots", "Hawaiian Jackpots", 2014, "HawaiianJackpots", chipper, "", "Slot machines on the beach", "*Hawaiian Jackpots* (2014) by Scott Cawthon is a slot machine for the iPhone. " + slots, engines=[C, "VIP Woodland Casino"]),
    A("Scott's Fantasy Slots", "scotts-fantasy-slots", "Scott's Fantasy Slots", 2014, "ScottsFantasySlots", chipper, "", "Slot machines with the characters of his games", "*Scott's Fantasy Slots* by Scott Cawthon is a slot machine for the iPhone. " + slots, engines=[C, "Aquatic Critters Slots", "Platinum Slots Collection"]),
    A("Spooky Scan", "spooky-scan", "Spooky Scan", 2014, "SpookyScan", chipper, "", "Look for ghosts around you", "*Spooky Scan* (2014) by Scott Cawthon is a small app for the iPhone that pretends to find ghosts.", size="720x1200", engines=[C, "FIghter Mage Bard", "Five Nights at Freddy's Pizzeria Simulator"], leftout=" (three actions for sounds, which the other Android games don't have, are added to the engine)"),
    A("20 Useless Apps", "twenty-useless-apps", "20 Useless Apps", 2014, "TwentyUselessApps", "foreverquester3", "", "Twenty apps that nobody needs", "*20 Useless Apps* (2014) by Scott Cawthon is a collection of small jokes for the iPhone.", size="720x1200", engines=[F, "VIP Woodland Casino", "Golden Galaxy", "Platinum Slots Collection", "Slumberfish", "Five Nights at Freddy's Pizzeria Simulator"]),
    A("Pimp My Dungeon", "pimp-my-dungeon", "Pimp My Dungeon", 2013, "PimpMyDungeon", chipper, "", "Build a dungeon and keep the heroes out", "*Pimp My Dungeon* (2013) by Scott Cawthon is a strategy game for iPhone and Windows Phone: you furnish a dungeon with monsters against the heroes.", engines=[C, "Golden Galaxy", "Use Holy Water", "FNaF World", "Five Nights at Freddy's Pizzeria Simulator"]),
    ]
