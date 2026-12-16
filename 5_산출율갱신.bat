@echo off
cd /d C:\Users\DS\ai-organic1259\final-project
set CUDA_VISIBLE_DEVICES=
set PYTHONIOENCODING=utf-8
set OMP_NUM_THREADS=2
set MKL_NUM_THREADS=2
set COURSE_ROOT=C:\Users\DS\ai-organic1259
set PY="C:\Users\DS\ai-organic1259\repos\aizynthfinder\.venv311\Scripts\python.exe"
echo ================================================================
echo  Refresh yields and conditions (no route search - fast)
echo  Expect 1-3 minutes.
echo ================================================================
echo.
start /low /b /wait "" %PY% -u skill\scripts\refresh_yields.py --results results > run_log_refresh.txt 2>&1
echo ALL_FINISHED >> run_log_refresh.txt
type run_log_refresh.txt
echo.
echo ===== DONE =====
pause
