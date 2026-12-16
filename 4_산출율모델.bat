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
echo  YIELD MODELS  -  train, then re-analyse routes with conditions
echo  LOW priority, CPU only. Roughly 10-20 minutes.
echo ================================================================
echo.

echo [1/4] Training yield models (Buchwald-Hartwig + Suzuki) ...
echo ===== STEP 1 TRAIN YIELD MODELS ===== > run_log_yield.txt
start /low /b /wait "" %PY% -u skill\scripts\yield_drfp.py --validate >> run_log_yield.txt 2>&1
echo       done.

echo [2/4] Literature route of abemaciclib ...
echo ===== STEP 2 LITERATURE ROUTE ===== >> run_log_yield.txt
start /low /b /wait "" %PY% -u skill\scripts\pipeline.py --name abemaciclib-literature --smiles "CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1" --route-file targets\route_abemaciclib_literature.json --outdir results >> run_log_yield.txt 2>&1
echo       done.

echo [3/4] AI route of abemaciclib ...
echo ===== STEP 3 AI ROUTE ABEMACICLIB ===== >> run_log_yield.txt
start /low /b /wait "" %PY% -u skill\scripts\pipeline.py --name abemaciclib --smiles "CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1" --config %CFG% --outdir results --n-routes 5 --time-limit 300 --iteration-limit 500 --max-transforms 7 >> run_log_yield.txt 2>&1
echo       done.

echo [4/4] Losartan and paclitaxel ...
echo ===== STEP 4 OTHERS ===== >> run_log_yield.txt
start /low /b /wait "" %PY% -u skill\scripts\pipeline.py --targets targets\targets.json --config %CFG% --outdir results --n-routes 3 --time-limit 240 --iteration-limit 400 >> run_log_yield.txt 2>&1
echo       done.

echo ALL_FINISHED >> run_log_yield.txt
echo.
echo ===== ALL FINISHED =====
echo.
pause
