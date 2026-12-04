"""Configure blob event subscription without printing webhook access keys."""
import json
from provision import ROOT, az

state=json.loads((ROOT/'docs/deployment.json').read_text())
group=state['resource_group']; name=state['function_app']; store=state['storage_account']
az('provider','register','--namespace','Microsoft.EventGrid','--wait')
keys=az('functionapp','keys','list','--name',name,'--resource-group',group)
key=keys.get('systemKeys',{}).get('blobs_extension')
if not key:raise RuntimeError('Blob extension key not available; wait for Function startup')
source=az('storage','account','show','--name',store,'--resource-group',group)['id']
endpoint=state['function_url']+'/runtime/webhooks/blobs?functionName=Host.Functions.dataset_changed&code='+key
result=az('eventgrid','event-subscription','create','--name','diet-dataset-updated',
    '--source-resource-id',source,'--endpoint-type','webhook','--endpoint',endpoint,
    '--included-event-types','Microsoft.Storage.BlobCreated',
    '--subject-begins-with','/blobServices/default/containers/datasets/blobs/All_Diets.csv',
    '--subject-ends-with','All_Diets.csv')
print(json.dumps({'event_subscription':result['name'],'state':result['provisioningState']}))
