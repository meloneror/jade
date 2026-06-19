@echo off
chcp 65001 >nul
title JADE — Установка и запуск

echo ============================================================
echo              🟣 JADE — Установка и запуск 🟣
echo ============================================================
echo.

:: ============================================
:: 1. ПРОВЕРКА PYTHON
:: ============================================
echo [1/5] Проверка Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo ❌ Python НЕ НАЙДЕН!
    echo.
    echo Скачай Python с официального сайта:
    echo https://www.python.org/downloads/
    echo.
    echo ВАЖНО! При установке поставь галочку:
    echo ✅ "Add Python to PATH"
    echo.
    echo После установки перезапусти этот файл.
    echo.
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VER=%%i
echo ✅ Python найден: %PYTHON_VER%
echo.

:: ============================================
:: 2. УСТАНОВКА БИБЛИОТЕК
:: ============================================
echo [2/5] Установка библиотек...
echo.

pip install requests beautifulsoup4 pyserial --quiet

if %errorlevel% neq 0 (
    echo ❌ Ошибка установки библиотек!
    echo Попробуй: pip install requests beautifulsoup4 pyserial
    pause
    exit /b 1
)

echo ✅ Библиотеки установлены
echo.

:: ============================================
:: 3. ПРОВЕРКА OLLAMA
:: ============================================
echo [3/5] Проверка Ollama...
ollama --version >nul 2>&1

if %errorlevel% neq 0 (
    echo ❌ Ollama не найден!
    echo.
    echo Скачиваю и устанавливаю Ollama...
    echo.

    set OLLAMA_URL=https://github.com/ollama/ollama/releases/latest/download/OllamaSetup.exe
    set OLLAMA_SETUP=OllamaSetup.exe

    echo ⏳ Загрузка Ollama...
    powershell -Command "Invoke-WebRequest -Uri '%OLLAMA_URL%' -OutFile '%OLLAMA_SETUP%'"

    if %errorlevel% neq 0 (
        echo ❌ Ошибка загрузки!
        echo Скачай вручную: %OLLAMA_URL%
        pause
        exit /b 1
    )

    echo ✅ Загрузка завершена
    echo.
    echo ⏳ Запуск установщика...
    echo Следуй инструкциям на экране.
    echo После установки нажми любую клавишу...
    pause

    start /wait %OLLAMA_SETUP%
    del %OLLAMA_SETUP% 2>nul

    echo ✅ Ollama установлен
    echo.
) else (
    echo ✅ Ollama уже установлен
    echo.
)

:: ============================================
:: 4. ЗАГРУЗКА МОДЕЛИ
:: ============================================
echo [4/5] Загрузка модели llama3.2:3b...
echo.

:: Запускаем Ollama
taskkill /f /im ollama.exe >nul 2>&1
start /b ollama serve
timeout /t 3 /nobreak >nul

:: Проверяем модель
ollama list | findstr "llama3.2:3b" >nul

if %errorlevel% neq 0 (
    echo 📥 Скачиваю модель (2 ГБ, 5-15 мин)...
    ollama pull llama3.2:3b

    if %errorlevel% neq 0 (
        echo ❌ Ошибка загрузки модели!
        echo Попробуй вручную: ollama pull llama3.2:3b
        pause
        exit /b 1
    )
    echo ✅ Модель скачана
) else (
    echo ✅ Модель уже скачана
)
echo.

:: ============================================
:: 5. ЗАПУСК
:: ============================================
echo [5/5] Запуск JADE...
echo.

:: Ищем скрипт
if exist jade.py (
    python jade.py
) else if exist *.py (
    for %%f in (*.py) do (
        echo 🟣 Запуск: %%f
        python "%%f"
        goto :end
    )
) else (
    echo ❌ Не найден файл .py!
    echo Убедись что jade.py в этой папке.
    pause
    exit /b 1
)

:end
echo.
echo ============================================================
echo              🟣 JADE завершил работу 🟣
echo ============================================================
pause
