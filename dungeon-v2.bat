@echo off
setlocal EnableDelayedExpansion
title Number Dungeon v2 - ASCII Edition

rem Build a real ESC character so colours work where the console supports them.
set "ESC="
for /f "delims=" %%A in ('powershell -NoProfile -Command "[char]27" 2^>nul') do set "ESC=%%A"
if defined ESC goto colors_on
set "RST="
set "RED="
set "GRN="
set "YEL="
set "MAG="
set "CYN="
set "WHT="
set "DIM="
goto colors_done

:colors_on
set "RST=!ESC![0m"
set "RED=!ESC![91m"
set "GRN=!ESC![92m"
set "YEL=!ESC![93m"
set "MAG=!ESC![95m"
set "CYN=!ESC![96m"
set "WHT=!ESC![97m"
set "DIM=!ESC![90m"

:colors_done
set "SCORE_FILE=%~dp0dungeon_scores.txt"
if not exist "%SCORE_FILE%" > "%SCORE_FILE%" echo 000000  Floor 0  Newcomer

:title_screen
cls
echo(!CYN!==============================================================!RST!
echo(!CYN!            N  U  M  B  E  R      D  U  N  G  E  O  N!RST!
echo(!CYN!==============================================================!RST!
echo.
set "TOP_LINE="
for /f "delims=" %%S in ('sort /r "%SCORE_FILE%" 2^>nul') do if not defined TOP_LINE set "TOP_LINE=%%S"
if defined TOP_LINE echo(  !YEL!Top record:!RST!  !GRN!!TOP_LINE!!RST!
echo.
echo(  !WHT![1]!RST! Enter the Dungeon    !WHT![2]!RST! How to Play    !WHT![3]!RST! Quit
echo.
set "menu="
set /p "menu=Select: "
set "menu=!menu: =!"
set "menu=!menu:"=!"
if "!menu!"=="1" goto init
if "!menu!"=="2" goto rules
if "!menu!"=="3" goto quit
goto title_screen

:rules
cls
echo(!CYN!==============================================================!RST!
echo(                             HOW TO PLAY
echo(!CYN!==============================================================!RST!
echo(  - Clear all 6 floors by opening doors 1, 2, or 3.
echo(  - Rooms hold monsters, treasure chests, shrines, or traps.
echo(  - Even floors open the Quartermaster shop before the next room.
echo(  - Combat moves:
echo(      [A] Strike       reliable damage plus your ATK bonus.
echo(      [G] Guard        halves the next hit, minus your Guard bonus.
echo(      [R] Risky Crit   55%% chance for a heavy burst of damage.
echo(      [P] Potion       restores 16 HP, capped at your max HP.
echo.
echo  Press any key to return...
pause >nul
goto title_screen

:init
set /a hp=36
set /a maxhp=36
set /a atk_bonus=0
set /a guard_bonus=0
set /a gold=10
set /a floor=1
set /a maxfloor=6
set /a potions=2
set /a kills=0
set "last_msg=You step into the cold stone corridor."
set "last_col=!DIM!"

:floor_loop
if !floor! gtr !maxfloor! goto victory
cls
call :draw_hud
call :draw_doors
echo.
echo(  !DIM!Log:!RST! !last_col!!last_msg!!RST!
echo.
echo(  Choose a door !WHT![1-3]!RST!    !GRN![P]!RST! Potion    !YEL![S]!RST! Stats    !RED![Q]!RST! Quit
set "choice="
set /p "choice=Action: "
set "choice=!choice: =!"
set "choice=!choice:"=!"

if /i "!choice!"=="Q" goto quit
if /i "!choice!"=="S" goto stats_view
if /i "!choice!"=="P" goto drink_potion_room
if "!choice!"=="1" goto pick_door
if "!choice!"=="2" goto pick_door
if "!choice!"=="3" goto pick_door

set "last_msg=Invalid input. Pick 1, 2, 3, P, S, or Q."
set "last_col=!YEL!"
goto floor_loop

:stats_view
cls
echo(!CYN!==============================================================!RST!
echo(                           ADVENTURER DOSSIER
echo(!CYN!==============================================================!RST!
echo(  HP: !hp!/!maxhp!
echo(  Weapon bonus: +!atk_bonus! ATK
echo(  Armor bonus:  +!guard_bonus! guard reduction
echo(  Potions: !potions!     Gold: !gold!     Enemies slain: !kills!
echo.
echo  Press any key to return...
pause >nul
goto floor_loop

:drink_potion_room
if !potions! leq 0 goto no_potions_room
if !hp! geq !maxhp! goto full_health_room
set /a potions-=1
set /a hp+=16
if !hp! gtr !maxhp! set /a hp=!maxhp!
set "last_msg=You drink a crimson potion (+16 HP)."
set "last_col=!GRN!"
goto floor_loop

:no_potions_room
set "last_msg=No potions left in your pack."
set "last_col=!RED!"
goto floor_loop

:full_health_room
set "last_msg=You are already at full health."
set "last_col=!YEL!"
goto floor_loop

:pick_door
set /a roll=!random! %% 100
if "!choice!"=="1" set /a roll+=5
if "!choice!"=="3" set /a roll-=5
if !roll! lss 0 set /a roll=0
if !roll! gtr 99 set /a roll=99
cls
if !roll! lss 46 goto combat_start
if !roll! lss 68 goto treasure
if !roll! lss 85 goto shrine
goto trap

:combat_start
set /a enemy_hp=12 + (!floor! * 5)
set /a enemy_atk=4 + (!floor! * 2)
set "enemy_type=goblin"
set "enemy_name=Goblin Skirmisher"
if !floor! geq 3 set "enemy_type=brute"
if !floor! geq 3 set "enemy_name=Ironbound Brute"
if !floor! geq 5 set "enemy_type=warden"
if !floor! geq 5 set "enemy_name=Ash Warden"
set "turn_log=A !enemy_name! lunges out of the shadows."
set "turn_col=!YEL!"
set "enemy_log="

:combat_turn
if !enemy_hp! leq 0 goto enemy_defeated
if !hp! leq 0 goto gameover
cls
call :draw_hud
echo(  !RED!ENCOUNTER:!RST! !WHT!!enemy_name!!RST!   HP !RED!!enemy_hp!!RST!   ATK !YEL!!enemy_atk!!RST!
call :draw_enemy
echo.
echo(  !turn_col!!turn_log!!RST!
echo(  !RED!!enemy_log!!RST!
echo.
echo(  !WHT![A]!RST! Strike    !CYN![G]!RST! Guard    !GRN![P]!RST! Potion    !YEL![R]!RST! Risky crit
set "cmd="
set /p "cmd=Move: "
set "cmd=!cmd: =!"
set "cmd=!cmd:"=!"
set /a guard_active=0
set "enemy_log="

if /i "!cmd!"=="P" goto combat_potion
if /i "!cmd!"=="G" goto combat_guard
if /i "!cmd!"=="R" goto combat_crit
if /i "!cmd!"=="A" goto combat_strike
set "turn_log=Pick A, G, P, or R."
set "turn_col=!YEL!"
goto combat_turn

:combat_potion
if !potions! leq 0 goto combat_no_potion
set /a potions-=1
set /a hp+=16
if !hp! gtr !maxhp! set /a hp=!maxhp!
set "turn_log=You sip a potion and recover 16 HP."
set "turn_col=!GRN!"
goto enemy_turn

:combat_no_potion
set "turn_log=Empty flask. You lose your turn."
set "turn_col=!RED!"
goto enemy_turn

:combat_guard
set /a guard_active=1
set "turn_log=You raise your shield and brace for the hit."
set "turn_col=!CYN!"
goto enemy_turn

:combat_crit
set /a hit_roll=!random! %% 100
if !hit_roll! geq 55 goto crit_miss
set /a dmg=15 + (!random! %% 8) + atk_bonus
set /a enemy_hp-=dmg
set "turn_log=CRITICAL HIT. You cleave the !enemy_name! for !dmg! damage."
set "turn_col=!YEL!"
goto enemy_turn

:crit_miss
set "turn_log=Your wild swing misses completely."
set "turn_col=!RED!"
goto enemy_turn

:combat_strike
set /a dmg=7 + (!random! %% 6) + atk_bonus
set /a enemy_hp-=dmg
set "turn_log=You strike the !enemy_name! for !dmg! damage."
set "turn_col=!WHT!"
goto enemy_turn

:enemy_turn
if !enemy_hp! leq 0 goto enemy_defeated
set /a edmg=!enemy_atk! + (!random! %% 3) - 1
if !edmg! lss 1 set /a edmg=1
if !guard_active! equ 1 set /a edmg=edmg / 2 - guard_bonus
if !edmg! lss 0 set /a edmg=0
set /a hp-=edmg
set "enemy_log=!enemy_name! hits you for !edmg! damage."
goto combat_turn

:enemy_defeated
set /a kills+=1
set /a loot=12 + (!random! %% 16) + (!floor! * 6)
set /a gold+=loot
set "drop_msg="
set /a drop_roll=!random! %% 100
if !drop_roll! geq 40 goto no_drop
set /a potions+=1
set "drop_msg= It also dropped a potion."
:no_drop
cls
echo(!GRN!==============================================================!RST!
echo(                               VICTORY
echo(!GRN!==============================================================!RST!
echo.
echo(  The !enemy_name! is vanquished. You gain !loot! gold.!drop_msg!
echo.
echo(  !DIM!Press any key to continue...!RST!
pause >nul
set /a floor+=1
set "last_msg=Defeated the !enemy_name! and claimed !loot! gold."
set "last_col=!GRN!"
goto merchant_check

:treasure
set /a loot=18 + (!random! %% 22) + (!floor! * 7)
set /a gold+=loot
cls
echo(!YEL!         _______________________________
echo(        /  _   _   _   _   _   _  \
echo(       +-------------------------------+
echo(       ^|        T R E A S U R E         ^|
echo(       +-------------------------------+
echo(       ^|    [o]    LOCKED    [o]        ^|
echo(       +-------------------------------+!RST!
echo.
echo(  You pry open an ancient coffer and claim !YEL!!loot! gold!RST!.
echo.
echo(  !DIM!Press any key to continue...!RST!
pause >nul
set /a floor+=1
set "last_msg=Claimed !loot! gold from a treasure chest."
set "last_col=!YEL!"
goto merchant_check

:shrine
set /a heal=14
set /a hp+=heal
if !hp! gtr !maxhp! set /a hp=!maxhp!
set /a potions+=1
cls
echo(!CYN!
echo(            .   *   .
echo(         *    .:::.    *
echo(            .::' '::.
echo(           :::   ^|   :::
echo(            '::. .::'
echo(         ____'::: '____
echo(        +---------------+
echo(        ^| SHRINE OF DAWN ^|
echo(        +---------------+!RST!
echo.
echo(  Warm light mends !GRN!!heal! HP!RST! and blesses you with !GRN!one extra potion!RST!.
echo.
echo(  !DIM!Press any key to continue...!RST!
pause >nul
set /a floor+=1
set "last_msg=Restored !heal! HP and gained a potion at a shrine."
set "last_col=!CYN!"
goto merchant_check

:trap
set /a dmg=5 + (!floor! * 2)
set /a hp-=dmg
cls
echo(!RED!
echo(       \  ^|  /     \  ^|  /
echo(    -----(*)-------(*)-----
echo(       /  ^|  \     /  ^|  \
echo(    ===  DART VOLLEY TRAP  ===!RST!
echo.
echo(  Poisoned bolts clip you for !RED!!dmg! damage!RST!.
echo.
echo(  !DIM!Press any key to continue...!RST!
pause >nul
if !hp! leq 0 goto gameover
set /a floor+=1
set "last_msg=Took !dmg! damage from a dart trap."
set "last_col=!RED!"
goto merchant_check

:merchant_check
if !floor! gtr !maxfloor! goto victory
set /a shop_roll=!floor! %% 2
if !shop_roll! equ 0 goto shop_loop
goto floor_loop

:shop_loop
cls
call :draw_hud
echo(!MAG!  +-------------------------------------------+
echo(  ^|            WANDERING QUARTERMASTER            ^|
echo(  ^|  Coin buys steel; steel buys another morning. ^|
echo(  +-------------------------------------------+!RST!
echo.
echo(  !WHT![1]!RST! Crimson Potion (+16 HP)          18 gold
echo(  !WHT![2]!RST! Whetstone (+2 ATK)               32 gold
echo(  !WHT![3]!RST! Plate Padding (+1 guard)         28 gold
echo(  !WHT![4]!RST! Vitality Draught (+8 max HP)     30 gold
echo(  !WHT![L]!RST! Leave the shop
echo.
echo(  You have !YEL!!gold! gold!RST!.
set "buy="
set /p "buy=Buy: "
set "buy=!buy: =!"
set "buy=!buy:"=!"

if /i "!buy!"=="L" goto shop_leave
if "!buy!"=="1" goto buy_1
if "!buy!"=="2" goto buy_2
if "!buy!"=="3" goto buy_3
if "!buy!"=="4" goto buy_4
goto shop_loop

:shop_leave
set "last_msg=You leave the quartermaster and descend deeper."
set "last_col=!DIM!"
goto floor_loop

:buy_1
if !gold! lss 18 goto no_gold
set /a gold-=18
set /a potions+=1
echo(  Bought a Crimson Potion.
pause >nul
goto shop_loop

:buy_2
if !gold! lss 32 goto no_gold
set /a gold-=32
set /a atk_bonus+=2
echo(  Whetstone sharpened. +2 ATK.
pause >nul
goto shop_loop

:buy_3
if !gold! lss 28 goto no_gold
set /a gold-=28
set /a guard_bonus+=1
echo(  Plate padding fitted. +1 guard.
pause >nul
goto shop_loop

:buy_4
if !gold! lss 30 goto no_gold
set /a gold-=30
set /a maxhp+=8
set /a hp+=8
echo(  Vitality draught drunk. +8 max HP.
pause >nul
goto shop_loop

:no_gold
echo(  Not enough gold.
pause >nul
goto shop_loop

:gameover
cls
echo(!RED!==============================================================
echo(                                YOU FELL
echo(==============================================================!RST!
echo.
set /a score=gold + (kills * 15) + ((floor - 1) * 20)
echo(  Floor reached: !floor!/!maxfloor!    Enemies slain: !kills!    Score: !score!
call :save_score !score! !floor!
echo.
set "again="
set /p "again=Play again? (Y/N): "
set "again=!again: =!"
if /i "!again!"=="Y" goto init
goto title_screen

:victory
set /a score=gold + (hp * 4) + (potions * 12) + (kills * 25) + (atk_bonus * 10) + (guard_bonus * 10)
cls
echo(!GRN!==============================================================
echo(                           DUNGEON CONQUERED
echo(==============================================================!RST!
echo.
echo(  Final HP: !hp!/!maxhp!    Potions: !potions!    Gold: !gold!    Score: !score!
call :save_score !score! !maxfloor!
echo.
set "again="
set /p "again=Play again? (Y/N): "
set "again=!again: =!"
if /i "!again!"=="Y" goto init
goto title_screen

:quit
echo.
echo Thanks for playing Number Dungeon.
endlocal
exit /b 0

rem ------------------------------------------------------------
rem Subroutines. Each ends with exit /b so it returns to its caller.
rem ------------------------------------------------------------

:draw_hud
echo(!CYN!==============================================================!RST!
echo(  FLOOR !WHT!!floor!/!maxfloor!!RST!    HP !GRN!!hp!/!maxhp!!RST!    POTIONS !CYN!!potions!!RST!    GOLD !YEL!!gold!!RST!
echo(  ATK +!atk_bonus!    GUARD +!guard_bonus!
echo(!CYN!==============================================================!RST!
exit /b 0

:draw_doors
echo.
echo(   +--------------+     +--------------+     +--------------+
echo(   ^|  [1] LEFT    ^|     ^| [2] CENTER   ^|     ^|  [3] RIGHT   ^|
echo(   ^|   .------.   ^|     ^|   .------.   ^|     ^|   .------.   ^|
echo(   ^|   ^|  ()  ^|   ^|     ^|   ^| [==] ^|   ^|     ^|   ^|  /\  ^|   ^|
echo(   ^|   ^|      ^|   ^|     ^|   ^|  ()  ^|   ^|     ^|   ^| (  ) ^|   ^|
echo(   ^|   '------'   ^|     ^|   '------'   ^|     ^|   '------'   ^|
echo(   +--------------+     +--------------+     +--------------+
exit /b 0

:draw_enemy
if /i "!enemy_type!"=="goblin" goto art_goblin
if /i "!enemy_type!"=="brute" goto art_brute
goto art_warden

:art_goblin
echo(!GRN!         ,      ,
echo(        /(.-""-.)\
echo(        \/  \/ \/  \/
echo(         ( o   o )
echo(          \   ^^   /
echo(           '-...-'!RST!
exit /b 0

:art_brute
echo(!YEL!        .---.  .---.
echo(       /     \/     \
echo(      ^|  [X]    [X]  ^|
echo(      ^|   .------.   ^|
echo(      ^|   ^|######^|   ^|
echo(       \  '------'  /
echo(        '---.  .---'!RST!
exit /b 0

:art_warden
echo(!RED!          .---.
echo(         /  ^|  \
echo(        ^| (o) (o) ^|
echo(        ^|   /_\   ^|
echo(       /  .-----.  \
echo(      ^|  ^| / \ ^|  ^|
echo(       \  '---'  /!RST!
exit /b 0

:save_score
set "raw_score=%~1"
set "pad_score=000000!raw_score!"
set "pad_score=!pad_score:~-6!"
>> "%SCORE_FILE%" echo(!pad_score!  Floor %~2  %date% %time:~0,5%
exit /b 0
