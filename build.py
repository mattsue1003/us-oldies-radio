import subprocess,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
subprocess.run(['python3','data.py'],cwd='work',check=True)
s=open('src.html').read().replace('__DATA__',open('work/songs.json').read())
open('index.html','w').write(s)
print('ok',len(s))
