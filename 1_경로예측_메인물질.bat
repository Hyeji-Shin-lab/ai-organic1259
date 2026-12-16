@echo off
cd /d C:\Users\DS\ai-organic1259\final-project
set CUDA_VISIBLE_DEVICES=
set PYTHONIOENCODING=utf-8
set OMP_NUM_THREADS=2
set MKL_NUM_THREADS=2
set OPENBLAS_NUM_THREADS=2
set NUMEXPR_NUM_THREADS=2
echo ================================================
echo  Route prediction - abemaciclib (LONGER SEARCH)
echo  Search budget: 300 s / 500 iterations
echo  LOW priority. Do not close this window.
echo  This will take several minutes. Please wait.
echo ================================================
echo.
start /low /b /wait "" "C:\Users\DS\ai-organic1259\repos\aizynthfinder\.venv311\Scripts\python.exe" -u skill\scripts\pipeline.py --name abemaciclib --smiles "CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1" --config "C:\Users\DS\ai-organic1259\final-project\config.yml" --outdir results --n-routes 5 --time-limit 300 --iteration-limit 500 --max-transforms 7 > run_log_main.txt 2>&1
echo PIPELINE_FINISHED >> run_log_main.txt
echo.
echo ===== FINISHED =====
type run_log_main.txt
echo.
pause
