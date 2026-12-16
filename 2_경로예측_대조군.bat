@echo off
cd /d C:\Users\DS\ai-organic1259\final-project
set CUDA_VISIBLE_DEVICES=
set PYTHONIOENCODING=utf-8
set OMP_NUM_THREADS=2
set MKL_NUM_THREADS=2
set OPENBLAS_NUM_THREADS=2
set NUMEXPR_NUM_THREADS=2
echo ================================================
echo  Route prediction - losartan + paclitaxel
echo ================================================
echo.
start /low /b /wait "" "C:\Users\DS\ai-organic1259\repos\aizynthfinder\.venv311\Scripts\python.exe" -u skill\scripts\pipeline.py --targets targets\targets.json --config "C:\Users\DS\ai-organic1259\final-project\config.yml" --outdir results --n-routes 3 > run_log_rest.txt 2>&1
echo PIPELINE_FINISHED >> run_log_rest.txt
echo.
echo ===== FINISHED =====
type run_log_rest.txt
echo.
pause
