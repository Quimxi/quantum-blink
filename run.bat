@echo off
py -3.13 "%~dp0QauntumBlink.py"
if errorlevel 1 (
    echo.
    echo ERROR: El joc ha fallat. Llegeix el missatge de dalt.
    pause
)
