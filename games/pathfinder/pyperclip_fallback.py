import subprocess
def copy(text):
    try:
        subprocess.run(['xclip', '-selection', 'clipboard'],
                       input=text.encode(), capture_output=True, timeout=2)
        return
    except Exception:
        pass
    try:
        subprocess.run(['xsel', '--clipboard', '--input'],
                       input=text.encode(), capture_output=True, timeout=2)
    except Exception:
        pass
