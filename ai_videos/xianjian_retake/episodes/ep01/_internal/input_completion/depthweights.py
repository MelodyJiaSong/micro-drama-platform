from pathlib import Path
import requests,hashlib
lab=Path('C:/workspace/XianjianEnvironmentLab')
name='onnx-community/depth-anything-v2-small'
m=requests.get('https://huggingface.co/api/models/'+name+'?blobs=true',timeout=20).json()
for model in ('model_quantized','model_int8','model_fp16'):
 if (lab/'depth.onnx').exists():break
 try:
  file=next(f for f in m['siblings'] if f['rfilename']=='onnx/'+model+'.onnx')
  with requests.get('https://huggingface.co/'+name+'/resolve/main/'+file['rfilename']+'?download=true',stream=True,timeout=30) as r:
   r.raise_for_status()
   p=lab/'weights.part'
   with p.open('wb') as out:
    for chunk in r.iter_content(512*1024):
     out.write(chunk);print(model,out.tell(),flush=True)
   assert hashlib.sha256(p.read_bytes()).hexdigest()==file['lfs']['sha256']
   if not (lab/'depth.onnx').exists():p.rename(lab/'depth.onnx')
 except Exception as e:print(type(e).__name__,flush=True)

