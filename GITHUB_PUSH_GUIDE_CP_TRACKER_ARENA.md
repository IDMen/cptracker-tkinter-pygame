# Clean GitHub Push Guide — CP Tracker Arena

This guide assumes your final project folder is named:

```text
cp-tracker-arena
```

## 1. Open the project in VS Code

Open the full project folder, not only one file.

```text
File → Open Folder → cp-tracker-arena
```

## 2. Check that useless files are ignored

Run:

```powershell
git status
```

You should not see:

```text
venv/
__pycache__/
*.pyc
*.db
```

## 3. Initialize Git

```powershell
git init
git add .
git commit -m "Initial commit"
```

## 4. Create the GitHub repository

Create a new public repository named:

```text
cp-tracker-arena
```

Description:

```text
Python desktop app for tracking Codeforces progress with CustomTkinter, plus Pygame algorithm games for Tower of Hanoi and shortest path visualization.
```

Do not select:

```text
Add README
Add .gitignore
Choose license
```

because the project already contains these files.

## 5. Connect and push

Replace `IDMen` only if your GitHub username is different.

```powershell
git branch -M main
git remote add origin https://github.com/IDMen/cp-tracker-arena.git
git push -u origin main
```

If `origin already exists`, use:

```powershell
git remote set-url origin https://github.com/IDMen/cp-tracker-arena.git
git push -u origin main
```

## 6. Add GitHub topics

Add these topics in the repository About section:

```text
python
customtkinter
pygame
codeforces
competitive-programming
algorithm-visualizer
pathfinding
breadth-first-search
tower-of-hanoi
matplotlib
mysql
```

## 7. Add screenshots

Create screenshots and put them in:

```text
docs/screenshots/
```

Recommended screenshot names:

```text
login.png
dashboard.png
profile.png
contests.png
cp-arena.png
hanoi.png
pathfinder.png
```

Then commit again:

```powershell
git add .
git commit -m "Add project screenshots"
git push
```

## 8. Important asset note

If the music file is copyrighted, do not publish it in a public GitHub repository. Replace it with royalty-free audio or remove it before pushing.
