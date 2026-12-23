@echo off
setlocal EnableDelayedExpansion
title Number Dungeon v1 - Batch Edition

:init
set /a hp=30
set /a maxhp=30
set /a gold=0
set /a floor=1
set /a maxfloor=5
set /a potions=2

:floor_loop
if !floor! gtr !maxfloor! goto victory
cls
echo ========================================
echo        NUMBER DUNGEON  -  Floor !floor!/!maxfloor!
echo ========================================
echo HP: !hp!/!maxhp!   Potions: !potions!   Gold: !gold!
echo.
echo Choose a door to open:
echo   [1] Left Door   (Whispering draft)
echo   [2] Center Door (Iron-bound oak)
echo   [3] Right Door  (Faint torchlight)
echo   [P] Drink Potion (+15 HP)
echo   [Q] Quit
echo.
set "choice="
set /p "choice=Action: "
set "choice=!choice: =!"
set "choice=!choice:"=!"

if /i "!choice!"=="Q" goto quit
if /i "!choice!"=="P" goto drink_potion
if "!choice!"=="1" goto encounter
if "!choice!"=="2" goto encounter
if "!choice!"=="3" goto encounter

echo.
echo Invalid choice. Type 1, 2, 3, P, or Q.
pause
goto floor_loop

:drink_potion
if !potions! leq 0 goto no_potions
set /a potions-=1
set /a hp+=15
if !hp! gtr !maxhp! set /a hp=!maxhp!
echo.
echo You drink a potion. HP is now !hp!/!maxhp!.
pause
goto floor_loop

:no_potions
echo.
echo You have no potions left.
pause
goto floor_loop

:encounter
set /a roll=!random! %% 100
if !roll! lss 45 goto combat
if !roll! lss 70 goto treasure
if !roll! lss 88 goto shrine
goto trap

:combat
set /a enemy_hp=10 + (!floor! * 4)
set /a enemy_atk=3 + (!floor! * 2)
set "enemy_name=Goblin Scout"
if !floor! geq 3 set "enemy_name=Crypt Brute"
if !floor! geq 5 set "enemy_name=Ash Warden"
set /a guard=0
set "msg=A !enemy_name! blocks the room."

:combat_turn
if !hp! leq 0 goto gameover
cls
echo ========================================
echo   Enemy: !enemy_name!   HP: !enemy_hp!   ATK: !enemy_atk!
echo   You:   HP: !hp!/!maxhp!   Potions: !potions!
echo ========================================
echo.
if defined msg echo !msg!
echo.
echo   [A] Strike     [G] Guard (halve next hit)     [P] Potion
set "cmd="
set /p "cmd=Move: "
set "cmd=!cmd: =!"
set "cmd=!cmd:"=!"
set /a guard=0
set "msg="

if /i "!cmd!"=="A" goto player_strike
if /i "!cmd!"=="G" goto player_guard
if /i "!cmd!"=="P" goto player_potion
set "msg=Unknown move. Type A, G, or P."
goto combat_turn

:player_strike
set /a dmg=6 + (!random! %% 6)
set /a enemy_hp-=dmg
set "msg=You hit the !enemy_name! for !dmg! damage."
if !enemy_hp! leq 0 goto enemy_defeated
goto enemy_turn

:player_guard
set /a guard=1
set "msg=You brace your shield."
goto enemy_turn

:player_potion
if !potions! leq 0 goto combat_no_potion
set /a potions-=1
set /a hp+=15
if !hp! gtr !maxhp! set /a hp=!maxhp!
set "msg=You drink a potion. HP is now !hp!/!maxhp!."
goto enemy_turn

:combat_no_potion
set "msg=No potions left. You lose your turn."
goto enemy_turn

:enemy_turn
set /a edmg=!enemy_atk! + (!random! %% 3) - 1
if !edmg! lss 1 set /a edmg=1
if !guard! equ 1 set /a edmg=edmg / 2
if !edmg! lss 1 set /a edmg=1
set /a hp-=edmg
set "msg=!msg! !enemy_name! hits you for !edmg! damage."
if !hp! leq 0 goto dead_hit
goto combat_turn

:dead_hit
cls
echo !msg!
echo.
pause
goto gameover

:enemy_defeated
set /a loot=10 + (!random! %% 15) + (!floor! * 5)
set /a gold+=loot
echo.
echo You defeated the !enemy_name! and found !loot! gold.
set /a chance=!random! %% 100
if !chance! geq 35 goto no_drop
set /a potions+=1
echo It also dropped a healing potion.
:no_drop
set /a floor+=1
pause
goto floor_loop

:treasure
set /a loot=15 + (!random! %% 20) + (!floor! * 6)
set /a gold+=loot
cls
echo.
echo You found a dusty chest containing !loot! gold.
set /a floor+=1
pause
goto floor_loop

:shrine
set /a hp+=12
if !hp! gtr !maxhp! set /a hp=!maxhp!
set /a potions+=1
cls
echo.
echo A warm shrine restores 12 HP and grants one extra potion.
set /a floor+=1
pause
goto floor_loop

:trap
set /a dmg=4 + (!floor! * 2)
set /a hp-=dmg
cls
echo.
echo Click. A dart trap hits you for !dmg! damage.
pause
if !hp! leq 0 goto gameover
set /a floor+=1
goto floor_loop

:gameover
cls
echo ========================================
echo               YOU FELL
echo ========================================
echo Reached floor !floor! with !gold! gold.
echo.
set "again="
set /p "again=Play again? (Y/N): "
set "again=!again: =!"
if /i "!again!"=="Y" goto init
goto quit

:victory
set /a score=gold + (hp * 3) + (potions * 10)
cls
echo ========================================
echo            DUNGEON CLEARED
echo ========================================
echo Final HP: !hp!/!maxhp!   Potions: !potions!   Gold: !gold!
echo Final Score: !score!
echo.
set "again="
set /p "again=Play again? (Y/N): "
set "again=!again: =!"
if /i "!again!"=="Y" goto init
goto quit

:quit
echo.
echo Thanks for playing Number Dungeon.
endlocal
exit /b 0
