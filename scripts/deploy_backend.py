import json
import zipfile
from provision import ROOT,az
state=json.loads((ROOT/'docs/deployment.json').read_text())
package=ROOT/'deploy.zip'
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as z:
    for p in (ROOT/'backend').iterdir():
        if p.is_file() and p.name!='local.settings.json':z.write(p,p.name)
az('functionapp','deployment','source','config-zip','--name',state['function_app'],
   '--resource-group',state['resource_group'],'--src',str(package),'--build-remote','true')
print('Backend deployed')
