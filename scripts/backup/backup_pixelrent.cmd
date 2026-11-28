@echo off
REM ==========================================================================
REM  PIXEL RENT - BACKUP AUTOMATICO DO BANCO (Windows)
REM
REM  O que faz, a cada execucao:
REM   1. Gera o backup do banco em formato custom (pg_dump -F c, ja compactado).
REM   2. Gera o backup dos papeis do servidor (grupos e usuarios), sem senhas.
REM   3. Confere o backup lendo o indice dele (pg_restore -l).
REM   4. Apaga os backups com mais de RETENCAO_DIAS dias (politica de retencao).
REM   5. Registra tudo em backup.log, na pasta de destino.
REM
REM  Senha: o pg_dump le a senha do arquivo %APPDATA%\postgresql\pgpass.conf
REM  (formato do proprio PostgreSQL: host:porta:banco:usuario:senha).
REM  A senha nunca fica neste script. Ver docs/backup-restore.md, secao 4.
REM
REM  Agendamento diario (executar uma vez, no cmd):
REM   schtasks /Create /TN "PixelRent Backup" /SC DAILY /ST 23:00 /TR "\"%CD%\scripts\backup\backup_pixelrent.cmd\""
REM ==========================================================================

setlocal

REM ---- Configuracao (ajuste se necessario) ---------------------------------
set "PG_BIN=C:\Program Files\PostgreSQL\18\bin"
set "PGHOST=localhost"
set "PGPORT=5432"
set "PGUSER=postgres"
set "BANCO=pixelrent"
set "DESTINO=%USERPROFILE%\Backups\PixelRent"
set "RETENCAO_DIAS=7"
REM ---------------------------------------------------------------------------

if not exist "%DESTINO%" mkdir "%DESTINO%"
set "LOG=%DESTINO%\backup.log"

REM Data e hora no formato AAAA-MM-DD_HHMM (independe do idioma do Windows)
for /f %%d in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd_HHmm"') do set "AGORA=%%d"

set "ARQ_BANCO=%DESTINO%\%BANCO%_%AGORA%.backup"
set "ARQ_PAPEIS=%DESTINO%\papeis_%AGORA%.sql"

echo [%AGORA%] Inicio do backup de %BANCO% >> "%LOG%"

REM 1. Banco
"%PG_BIN%\pg_dump.exe" -w -F c -f "%ARQ_BANCO%" "%BANCO%"
if errorlevel 1 goto falha

REM 2. Papeis, sem os hashes de senha
"%PG_BIN%\pg_dumpall.exe" -w --roles-only --no-role-passwords -f "%ARQ_PAPEIS%"
if errorlevel 1 goto falha

REM 3. Conferencia: o backup precisa ter indice legivel
"%PG_BIN%\pg_restore.exe" -l "%ARQ_BANCO%" > nul
if errorlevel 1 goto falha

REM 4. Retencao: apaga arquivos mais antigos que RETENCAO_DIAS
forfiles /p "%DESTINO%" /m "%BANCO%_*.backup" /d -%RETENCAO_DIAS% /c "cmd /c del @path" 2> nul
forfiles /p "%DESTINO%" /m "papeis_*.sql" /d -%RETENCAO_DIAS% /c "cmd /c del @path" 2> nul

echo [%AGORA%] OK: %ARQ_BANCO% >> "%LOG%"
echo Backup concluido: %ARQ_BANCO%
endlocal
exit /b 0

:falha
echo [%AGORA%] FALHA no backup. Confira o pgpass.conf, o servico do PostgreSQL e o caminho PG_BIN. >> "%LOG%"
echo FALHA no backup. Detalhes em "%LOG%".
endlocal
exit /b 1
