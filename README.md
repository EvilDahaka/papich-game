# Legends of the Fallen Kingdom — Windows build

This package is configured to build a Windows `.exe` automatically using GitHub Actions.
The game uses pygame-ce only, so it avoids Panda3D/Ursina/glcontext dependency issues.

## Run locally (optional)
```powershell
python -m pip install -r requirements.txt
python main.py
```

## Build the EXE
1. Create a new GitHub repository.
2. Upload/push all files in this folder to the repository.
3. Open the repository's **Actions** tab.
4. Run **Build Windows EXE** (or push to `main`).
5. Open the completed workflow run and download the `LegendsOfTheFallenKingdom-Windows` artifact.
6. Extract the ZIP and run `LegendsOfTheFallenKingdom.exe`.

The EXE is built on a Windows GitHub runner, not on this Linux environment.
