Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\Users\ASUS\Desktop\hru\pyth\DocuMind"
WshShell.Run """C:\Users\ASUS\Desktop\hru\pyth\DocuMind\venv\Scripts\streamlit.exe"" run app.py --server.headless true", 0, False
