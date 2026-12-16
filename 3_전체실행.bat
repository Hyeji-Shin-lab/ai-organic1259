@echo off
cd /d C:\Users\DS\ai-organic1259\final-project
set CUDA_VISIBLE_DEVICES=
set PYTHONIOENCODING=utf-8
set OMP_NUM_THREADS=2
set MKL_NUM_THREADS=2
set OPENBLAS_NUM_THREADS=2
set NUMEXPR_NUM_THREADS=2
set COURSE_ROOT=C:\Users\DS\ai-organic1259
set PY="C:\Users\DS\ai-organic1259\repos\aizynthfinder\.venv311\Scripts\python.exe"
set CFG="C:\Users\DS\ai-organic1259\final-project\config.yml"

echo ================================================================
echo  FULL RUN  -  everything in one go
echo  LOW priority, CPU only. Safe to run next to other work.
echo  Do not close this window. Expect roughly 10-20 minutes.
echo ================================================================
echo.

echo [1/5] Installing drfp + xgboost ...
start /low /b /wait "" %PY% -m pip install --quiet drfp xgboost scikit-learn openpyxl > run_log_all.txt 2>&1
echo       done.

echo [2/5] Checking yield model performance ...
echo ===== STEP 2 YIELD MODEL ===== >> run_log_all.txt
start /low /b /wait "" %PY% -u skill\scripts\yield_drfp.py --validate >> run_log_all.txt 2>&1
echo       done.

echo [3/5] Literature route of abemaciclib (Suzuki + Buchwald) ...
echo ===== STEP 3 LITERATURE ROUTE ===== >> run_log_all.txt
start /low /b /wait "" %PY% -u skill\scripts\pipeline.py --name abemaciclib-literature --smiles "CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1" --route-file targets\route_abemaciclib_literature.json --outdir results >> run_log_all.txt 2>&1
echo       done.

echo [4/5] AI route search for abemaciclib (longer search, slow) ...
echo ===== STEP 4 AI ROUTE ABEMACICLIB ===== >> run_log_all.txt
start /low /b /wait "" %PY% -u skill\scripts\pipeline.py --name abemaciclib --smiles "CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1" --config %CFG% --outdir results --n-routes 5 --time-limit 300 --iteration-limit 500 --max-transforms 7 >> run_log_all.txt 2>&1
echo       done.

echo [5/5] AI route search for losartan and paclitaxel (slow) ...
echo ===== STEP 5 AI ROUTE OTHERS ===== >> run_log_all.txt
start /low /b /wait "" %PY% -u skill\scripts\pipeline.py --targets targets\targets.json --config %CFG% --outdir results --n-routes 3 --time-limit 240 --iteration-limit 400 >> run_log_all.txt 2>&1
echo       done.

echo ALL_FINISHED >> run_log_all.txt
echo.
echo ===== ALL FINISHED =====
echo.
pause
