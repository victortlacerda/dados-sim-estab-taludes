@echo off
cd /d "%~dp0"
title Exemplos de Griffiths e Lane (1999)
echo.
echo  Este roteiro calcula 8 casos no PLAXIS 2D e no Slide.
echo.
echo  ATENCAO: o PLAXIS 2D sera FECHADO e reaberto com o servidor.
echo  Salve antes qualquer projeto que esteja aberto nele.
echo.
echo  Para desistir, feche esta janela.
pause
if exist roteiro.txt (
  echo.
  echo  Ja existe um roteiro em andamento. Nada foi alterado.
  pause
  exit /b 1
)
copy /Y "roteiro_griffiths_lane.txt" "roteiro.txt" >nul
echo.
echo  Pronto. Se o painel estiver aberto, comeca em alguns segundos.
echo  Se estiver fechado, abra o CONTROLE.bat.
echo  O andamento fica em roteiro_log.txt
pause
