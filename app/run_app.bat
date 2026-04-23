@echo off
cd /d "B:\AI R&D\Projects\entity-resolution-agent\app"
call streamlit.exe run main_simple.py --server.port=8588 --server.address=0.0.0.0