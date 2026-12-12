import os,re,sys
t=open(sys.argv[1]).read()
vers=dict(re.findall(r'^([\w.-]+)\s*=\s*"([^"]+)"',t.split('[libraries]')[0],re.M))
libs=t.split('[libraries]')[1].split('[bundles]')[0]
out=[]
for m in re.finditer(r'^([\w.-]+)\s*=\s*\{([^}]*)\}',libs,re.M):
    b=m.group(2)
    mod=re.search(r'module\s*=\s*"([^"]+)"',b)
    v=re.search(r'version\.ref\s*=\s*"([^"]+)"',b); v2=re.search(r'version\s*=\s*"([^"]+)"',b)
    if not mod: continue
    ver=vers.get(v.group(1)) if v else (v2.group(1) if v2 else None)
    if ver: out.append(mod.group(1)+":"+ver)
print("repositories { maven { url = '"+os.environ.get("MAVEN_PUBLIC_URL", "https://repo.maven.apache.org/maven2")+"' } }")
print("configurations { x }")
print("dependencies {")
for o in out: print("  x '%s'"%o)
print("}")
print("""task printCp { doLast { def files = configurations.x.incoming.artifactView { v -> v.lenient = true }.files.files; new File(System.getenv('OUTCP')).text = files.collect{it.absolutePath}.join('\\n') } }""")
