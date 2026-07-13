# Image Based Animal Breed Classification and Livestock Management System

Beginner-friendly Windows 11 setup and recovery guide for VS Code.

Verified on 2026-06-09:

- Python: 3.11.15
- Node.js LTS: 24.16.0, includes npm
- Git for Windows: 2.54.0
- VS Code: latest stable

Official links:

- Python 3.11.15: https://www.python.org/downloads/release/python-31115/
- Node.js LTS: https://nodejs.org/en/download
- Git for Windows: https://git-scm.com/install/windows.html
- VS Code Python docs: https://code.visualstudio.com/docs/languages/python

## 1. Required Software

Install these exact major versions:

- Python 3.11.15, 64-bit Windows installer
- Node.js 24.16.0 LTS, 64-bit Windows installer
- npm, installed automatically with Node.js
- Git for Windows 2.54.0, 64-bit installer
- Visual Studio Code, latest stable

Recommended VS Code extensions:

- Python, extension ID: `ms-python.python`
- Pylance, extension ID: `ms-python.vscode-pylance`
- Python Debugger, extension ID: `ms-python.debugpy`
- Jupyter, extension ID: `ms-toolsai.jupyter`
- Prettier, extension ID: `esbenp.prettier-vscode`
- ESLint, extension ID: `dbaeumer.vscode-eslint`
- GitLens, extension ID: `eamodio.gitlens`

Do not use Python 3.15 for this project. TensorFlow and many ML packages may not provide compatible Windows wheels for it. This project now uses a TensorFlow-free fallback classifier based on `scikit-learn + OpenCV`.

## 2. Windows Installation Steps

### Install Python 3.11

1. Open https://www.python.org/downloads/release/python-31115/
2. Scroll to Files.
3. Download `Windows installer (64-bit)`.
4. Run the installer.
5. On the first screen, tick `Add python.exe to PATH`.
6. Click `Customize installation`.
7. Keep `pip`, `py launcher`, and `venv` selected.
8. Click `Next`.
9. Tick `Install for all users` if you have admin access.
10. Click `Install`.

Screenshot description:

- First Python installer screen: checkbox at the bottom says `Add python.exe to PATH`. It must be checked.
- Optional features screen: `pip`, `venv`, and `py launcher` should be checked.
- Advanced options screen: `Install for all users` is useful but not mandatory.

### Install Node.js LTS

1. Open https://nodejs.org/en/download
2. Select `v24.16.0 LTS`.
3. Download the Windows `.msi` installer.
4. Run the installer.
5. Keep `npm package manager` selected.
6. Keep `Add to PATH` selected.
7. Finish installation.
8. Close and reopen VS Code after installation.

Screenshot description:

- Node setup screen: `Node.js runtime`, `npm package manager`, and `Add to PATH` should be installed.
- Final screen: no need to install extra native build tools for this project.

### Install Git

1. Open https://git-scm.com/install/windows.html
2. Download Git for Windows x64.
3. Run the installer.
4. Keep the default editor as VS Code if offered.
5. Choose `Git from the command line and also from 3rd-party software`.
6. Choose `Use bundled OpenSSH`.
7. Choose `Checkout Windows-style, commit Unix-style line endings`.
8. Finish installation.
9. Close and reopen VS Code.

Screenshot description:

- PATH screen: choose the option that allows Git from the command line.
- Line endings screen: choose Windows checkout and Unix commit line endings.

### Install VS Code Extensions

1. Open VS Code.
2. Press `Ctrl+Shift+X`.
3. Search each extension name.
4. Click `Install`.

You can also install extensions from the VS Code terminal:

```powershell
code --install-extension ms-python.python
code --install-extension ms-python.vscode-pylance
code --install-extension ms-python.debugpy
code --install-extension ms-toolsai.jupyter
code --install-extension esbenp.prettier-vscode
code --install-extension dbaeumer.vscode-eslint
code --install-extension eamodio.gitlens
```

## 3. Verify Installations

Open a new PowerShell terminal in VS Code:

```powershell
python --version
```

Expected:

```text
Python 3.11.15
```

If `python` still shows Python 3.15, use:

```powershell
py -3.11 --version
```

Verify Node.js:

```powershell
node --version
```

Expected:

```text
v24.16.0
```

Verify npm:

```powershell
npm --version
```

Any npm version printed is fine.

Verify Git:

```powershell
git --version
```

Expected:

```text
git version 2.54.0.windows.1
```

## 4. Open the Project in VS Code

```powershell
cd "C:\Users\singa\OneDrive\Desktop\imagebasedproject"
code .
```

## 5. Backend Environment

From the project root:

```powershell
cd backend
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this once:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then activate again:

```powershell
.\venv\Scripts\Activate.ps1
```

Alternative activation command for Command Prompt:

```bat
venv\Scripts\activate.bat
```

## 6. Backend requirements.txt

This project uses this Python 3.11-compatible file:

```text
Flask==3.0.3
Flask-Cors==4.0.1
Flask-JWT-Extended==4.6.0
Flask-Migrate==4.0.7
Flask-SQLAlchemy==3.1.1
python-dotenv==1.0.1
Werkzeug==3.0.3
qrcode[pil]==7.4.2
reportlab==4.2.2
twilio==9.2.3
psycopg2-binary==2.9.9
opencv-python==4.10.0.84
numpy==1.26.4
scikit-learn==1.5.2
joblib==1.4.2
```

TensorFlow is intentionally not included.

## 7. TensorFlow-Free Breed Classifier

Dataset folder format:

```text
dataset/
  Gir/
    image1.jpg
    image2.jpg
  Murrah/
    image1.jpg
    image2.jpg
  Sahiwal/
    image1.jpg
    image2.jpg
```

Train the fallback model from the project root:

```powershell
cd "C:\Users\singa\OneDrive\Desktop\imagebasedproject"
cd backend
.\venv\Scripts\Activate.ps1
cd ..
python ml\train.py --dataset dataset --output ml\artifacts
```

This creates:

```text
ml/artifacts/breed_classifier.joblib
ml/classes.json
```

Predict from the command line:

```powershell
python ml\predict.py path\to\animal-image.jpg
```

If you have not trained yet, the backend still runs, but prediction returns `Unknown` with a message explaining that model artifacts are missing.

## 8. Minimal Flask Backend

Important files:

- `backend/app.py`
- `backend/ml_bridge.py`
- `ml/train.py`
- `ml/predict.py`
- `ml/model_loader.py`

Available endpoints:

```text
GET  http://localhost:5000/health
POST http://localhost:5000/predict
POST http://localhost:5000/api/predict
```

Test health endpoint:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python app.py
```

Open a second terminal:

```powershell
curl http://localhost:5000/health
```

Expected:

```json
{"service":"breed-classifier","status":"ok"}
```

## 9. Frontend Environment

The project already has a Vite React frontend. From the project root:

```powershell
cd frontend
npm install
npm run dev
```

Expected terminal output:

```text
Local: http://localhost:5173/
```

Open:

```text
http://localhost:5173/
```

Frontend behavior:

- Upload an animal image.
- Click `Predict breed`.
- The frontend sends the image to `http://localhost:5000/predict`.
- The prediction result and confidence scores appear on the page.

To create a brand-new React/Vite frontend in another folder, use:

```powershell
npm create vite@latest frontend -- --template react
cd frontend
npm install
npm run dev
```

Do not run that inside this existing project unless you want to replace the current frontend.

## 10. Run the Complete Project

Open two VS Code terminals.

Terminal 1, backend:

```powershell
cd "C:\Users\singa\OneDrive\Desktop\imagebasedproject"
cd backend
.\venv\Scripts\Activate.ps1
python app.py
```

Backend URL:

```text
http://localhost:5000
```

Terminal 2, frontend:

```powershell
cd "C:\Users\singa\OneDrive\Desktop\imagebasedproject"
cd frontend
npm install
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## 11. Troubleshooting

### npm not recognized

Cause: Node.js was not installed or PATH was not refreshed.

Fix:

```powershell
node --version
npm --version
```

If both fail:

1. Install Node.js LTS again.
2. Ensure `Add to PATH` is selected.
3. Close all VS Code windows.
4. Reopen VS Code.
5. Try again.

### node not recognized

Fix:

```powershell
where node
```

If nothing appears, reinstall Node.js LTS and restart VS Code. If it still fails, restart Windows.

### TensorFlow installation failure

Do not install TensorFlow for this Windows setup. Use the included fallback:

```powershell
pip install -r backend\requirements.txt
python ml\train.py --dataset dataset --output ml\artifacts
```

The fallback uses:

- OpenCV for image features
- scikit-learn RandomForest for classification
- joblib for saving the model

### PowerShell execution policy error

Error example:

```text
running scripts is disabled on this system
```

Fix:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Close the terminal, open a new one, then:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
```

### PostgreSQL connection error

The simple `/health` and `/predict` endpoints do not need PostgreSQL. The full livestock management routes do need it.

If you see a PostgreSQL error:

1. Install PostgreSQL or start your PostgreSQL service.
2. Create database:

```powershell
createdb -U postgres sih_livestock
```

3. Set the database URL:

```powershell
$env:DATABASE_URL="postgresql+psycopg2://postgres:postgres@localhost:5432/sih_livestock"
```

4. Start backend again:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python app.py
```

If you do not need database features during demo, use only:

```text
GET /health
POST /predict
```

## 12. Full Recovery Checklist

Use this when the project is broken:

```powershell
cd "C:\Users\singa\OneDrive\Desktop\imagebasedproject"
python --version
py -3.11 --version
node --version
npm --version
git --version
```

Recreate backend virtual environment:

```powershell
cd backend
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Reinstall frontend packages:

```powershell
cd "C:\Users\singa\OneDrive\Desktop\imagebasedproject"
cd frontend
npm install
npm run dev
```

Train model again:

```powershell
cd "C:\Users\singa\OneDrive\Desktop\imagebasedproject"
cd backend
.\venv\Scripts\Activate.ps1
cd ..
python ml\train.py --dataset dataset --output ml\artifacts
```

Demo order:

1. Start backend first.
2. Start frontend second.
3. Open `http://localhost:5173`.
4. Upload image.
5. Show prediction result.
