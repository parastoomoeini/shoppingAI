@echo off
echo ========================================
echo AI Shopping Assistant - Example Queries
echo ========================================
echo.
echo Choose a query to run:
echo.
echo [1] Find wireless headphones under $200
echo [2] Compare prices of iPhone 15
echo [3] Which is better: AirPods Pro or Sony WF-1000XM5?
echo [4] What do reviews say about Sony WH-1000XM5?
echo [5] Recommend running shoes for long distance
echo [6] Custom query
echo.
set /p choice="Enter your choice (1-6): "

if "%choice%"=="1" (
    call run.bat "Find wireless headphones under $200"
) else if "%choice%"=="2" (
    call run.bat "Compare prices of iPhone 15"
) else if "%choice%"=="3" (
    call run.bat "Which is better: AirPods Pro or Sony WF-1000XM5?"
) else if "%choice%"=="4" (
    call run.bat "What do reviews say about Sony WH-1000XM5 headphones?"
) else if "%choice%"=="5" (
    call run.bat "I need running shoes for long distance running"
) else if "%choice%"=="6" (
    set /p query="Enter your query: "
    call run.bat "%query%"
) else (
    echo Invalid choice!
)

pause
